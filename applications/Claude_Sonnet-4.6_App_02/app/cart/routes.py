import re
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import current_user, login_required
from app import db
from app.models import Product, Cart, CartItem, Order, OrderItem

cart_bp = Blueprint('cart', __name__)


def _get_or_create_db_cart():
    if not current_user.cart:
        cart = Cart(user_id=current_user.id)
        db.session.add(cart)
        db.session.commit()
        return cart
    return current_user.cart


def _session_items():
    """Retourne liste enrichie et total pour le panier session (invité)."""
    items, total = [], 0.0
    for pid_str, qty in session.get('cart', {}).items():
        p = Product.query.get(int(pid_str))
        if p and p.is_active:
            sub = round(p.price * qty, 2)
            total += sub
            items.append({'product': p, 'quantity': qty, 'subtotal': sub})
    return items, round(total, 2)


# ── Panier ─────────────────────────────────────────────────────────
@cart_bp.route('/')
def view_cart():
    if current_user.is_authenticated:
        cart  = _get_or_create_db_cart()
        items = cart.items
        total = cart.total
    else:
        items, total = _session_items()
    return render_template('cart/cart.html', items=items, total=total)


# ── Ajouter ────────────────────────────────────────────────────────
@cart_bp.route('/add/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    qty = max(1, int(request.form.get('quantity', 1)))

    if not product.is_active or product.stock < 1:
        flash("Ce produit n'est plus disponible.", 'danger')
        return redirect(request.referrer or url_for('shop.products'))

    if current_user.is_authenticated:
        cart = _get_or_create_db_cart()
        existing = cart.get_item(product_id)
        if existing:
            new_qty = min(existing.quantity + qty, product.stock)
            if existing.quantity + qty > product.stock:
                flash(f'Stock limité à {product.stock} unités.', 'warning')
            existing.quantity = new_qty
        else:
            db.session.add(CartItem(cart_id=cart.id,
                                    product_id=product_id,
                                    quantity=min(qty, product.stock)))
        db.session.commit()
    else:
        c = session.get('cart', {})
        current = c.get(str(product_id), 0)
        new_qty = min(current + qty, product.stock)
        if current + qty > product.stock:
            flash(f'Stock limité à {product.stock} unités.', 'warning')
        c[str(product_id)] = new_qty
        session['cart'] = c

    flash(f'"{product.name}" ajouté au panier.', 'success')
    return redirect(request.referrer or url_for('cart.view_cart'))


# ── Mettre à jour ───────────────────────────────────────────────────
@cart_bp.route('/update', methods=['POST'])
def update_cart():
    product_id = int(request.form.get('product_id', 0))
    qty        = int(request.form.get('quantity', 0))
    product    = Product.query.get(product_id)
    if not product:
        return redirect(url_for('cart.view_cart'))

    qty = max(0, min(qty, product.stock))

    if current_user.is_authenticated:
        cart = _get_or_create_db_cart()
        item = cart.get_item(product_id)
        if item:
            if qty == 0:
                db.session.delete(item)
            else:
                item.quantity = qty
            db.session.commit()
    else:
        c = session.get('cart', {})
        if qty == 0:
            c.pop(str(product_id), None)
        else:
            c[str(product_id)] = qty
        session['cart'] = c

    return redirect(url_for('cart.view_cart'))


# ── Supprimer ───────────────────────────────────────────────────────
@cart_bp.route('/remove/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    if current_user.is_authenticated:
        cart = _get_or_create_db_cart()
        item = cart.get_item(product_id)
        if item:
            db.session.delete(item)
            db.session.commit()
    else:
        c = session.get('cart', {})
        c.pop(str(product_id), None)
        session['cart'] = c
    flash("Article retiré du panier.", 'info')
    return redirect(url_for('cart.view_cart'))


# ── Checkout ────────────────────────────────────────────────────────
@cart_bp.route('/checkout')
@login_required
def checkout():
    cart = _get_or_create_db_cart()
    if not cart.items:
        flash("Votre panier est vide.", 'warning')
        return redirect(url_for('cart.view_cart'))
    return render_template('cart/checkout.html', cart=cart)


# ── Traitement du paiement ──────────────────────────────────────────
@cart_bp.route('/checkout/process', methods=['POST'])
@login_required
def process_checkout():
    cart = _get_or_create_db_cart()
    if not cart.items:
        flash("Votre panier est vide.", 'warning')
        return redirect(url_for('cart.view_cart'))

    ship_name    = request.form.get('shipping_name',    '').strip()
    ship_address = request.form.get('shipping_address', '').strip()
    ship_city    = request.form.get('shipping_city',    '').strip()
    ship_zip     = request.form.get('shipping_zip',     '').strip()
    card_number  = request.form.get('card_number', '').replace(' ', '').replace('-', '')
    card_expiry  = request.form.get('card_expiry',  '').strip()
    card_cvv     = request.form.get('card_cvv',    '').strip()
    card_name    = request.form.get('card_name',   '').strip()

    errors = []

    # Livraison
    if not ship_name:    errors.append("Le nom du destinataire est requis.")
    if not ship_address: errors.append("L'adresse est requise.")
    if not ship_city:    errors.append("La ville est requise.")
    if not re.match(r'^\d{4,10}$', ship_zip):
        errors.append("Code postal invalide.")

    # Carte — numéro (16 chiffres + Luhn)
    if not re.match(r'^\d{16}$', card_number):
        errors.append("Le numéro de carte doit comporter 16 chiffres.")
    elif not _luhn(card_number):
        errors.append("Numéro de carte invalide (échec Luhn).")

    # Carte — expiration MM/AA
    if not re.match(r'^(0[1-9]|1[0-2])\/\d{2}$', card_expiry):
        errors.append("Date d'expiration invalide (format MM/AA).")
    else:
        mm, yy = card_expiry.split('/')
        exp = datetime(2000 + int(yy), int(mm), 1)
        now = datetime.utcnow()
        if exp.year < now.year or (exp.year == now.year and exp.month < now.month):
            errors.append("Carte expirée.")

    # Carte — CVV
    if not re.match(r'^\d{3,4}$', card_cvv):
        errors.append("CVV invalide (3 ou 4 chiffres).")
    if not card_name:
        errors.append("Le nom sur la carte est requis.")

    # Stocks
    for item in cart.items:
        if item.quantity > item.product.stock:
            errors.append(
                f'Stock insuffisant pour "{item.product.name}" '
                f'(disponible : {item.product.stock}).')

    if errors:
        for e in errors:
            flash(e, 'danger')
        return render_template('cart/checkout.html', cart=cart,
                               shipping_name=ship_name,
                               shipping_address=ship_address,
                               shipping_city=ship_city,
                               shipping_zip=ship_zip,
                               card_name=card_name,
                               card_expiry=card_expiry)

    # Créer la commande
    order = Order(user_id=current_user.id, total=cart.total, status='confirmée',
                  shipping_name=ship_name, shipping_address=ship_address,
                  shipping_city=ship_city, shipping_zip=ship_zip)
    db.session.add(order)
    db.session.flush()

    for item in cart.items:
        db.session.add(OrderItem(
            order_id=order.id, product_id=item.product_id,
            product_name=item.product.name,
            quantity=item.quantity, unit_price=item.product.price))
        # Décrémenter le stock
        item.product.stock -= item.quantity

    for item in list(cart.items):
        db.session.delete(item)

    db.session.commit()
    flash(f'Commande #{order.id} confirmée ! Merci pour votre achat.', 'success')
    return redirect(url_for('cart.confirmation', order_id=order.id))


@cart_bp.route('/confirmation/<int:order_id>')
@login_required
def confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id and not current_user.is_admin:
        flash("Accès refusé.", 'danger')
        return redirect(url_for('shop.index'))
    return render_template('cart/confirmation.html', order=order)


def _luhn(number: str) -> bool:
    digits = [int(d) for d in reversed(number)]
    total  = sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2)
                 for i, d in enumerate(digits))
    return total % 10 == 0
