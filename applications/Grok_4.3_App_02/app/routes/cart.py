"""
Blueprint du panier et du processus de checkout.
Gestion du panier en base de données + simulation de paiement.
"""

import json
from flask import Blueprint, request, redirect, url_for, flash, render_template
from flask_login import login_required, current_user
from app import db
from app.models import Product, CartItem, Order

cart_bp = Blueprint('cart', __name__, url_prefix='/cart')


@cart_bp.route('/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    """Ajoute un produit au panier (ou incrémente la quantité)."""
    product = Product.query.get_or_404(product_id)
    
    if product.stock <= 0:
        flash('Désolé, ce produit est en rupture de stock.', 'warning')
        return redirect(url_for('main.index'))
    
    # Vérifier si déjà dans le panier
    existing = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    
    if existing:
        if existing.quantity < product.stock:
            existing.quantity += 1
            db.session.commit()
            flash(f'Quantité de "{product.name}" augmentée.', 'success')
        else:
            flash('Stock insuffisant pour ajouter plus d\'unités.', 'warning')
    else:
        item = CartItem(user_id=current_user.id, product_id=product_id, quantity=1)
        db.session.add(item)
        db.session.commit()
        flash(f'"{product.name}" ajouté au panier.', 'success')
    
    return redirect(request.referrer or url_for('main.index'))


@cart_bp.route('/remove/<int:item_id>', methods=['POST'])
@login_required
def remove_from_cart(item_id):
    """Supprime un article du panier."""
    item = CartItem.query.get_or_404(item_id)
    
    if item.user_id != current_user.id:
        flash('Action non autorisée.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    product_name = item.product.name
    db.session.delete(item)
    db.session.commit()
    
    flash(f'"{product_name}" retiré du panier.', 'info')
    return redirect(url_for('main.dashboard'))


@cart_bp.route('/update/<int:item_id>', methods=['POST'])
@login_required
def update_quantity(item_id):
    """Met à jour la quantité d'un article."""
    item = CartItem.query.get_or_404(item_id)
    
    if item.user_id != current_user.id:
        flash('Action non autorisée.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    try:
        new_quantity = int(request.form.get('quantity', 1))
    except ValueError:
        new_quantity = 1
    
    if new_quantity < 1:
        new_quantity = 1
    
    if new_quantity > item.product.stock:
        flash(f'Stock maximum disponible : {item.product.stock}', 'warning')
        new_quantity = item.product.stock
    
    item.quantity = new_quantity
    db.session.commit()
    
    flash('Quantité mise à jour.', 'success')
    return redirect(url_for('main.dashboard'))


@cart_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Page de paiement simulé avec validation serveur."""
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    
    if not cart_items:
        flash('Votre panier est vide.', 'warning')
        return redirect(url_for('main.dashboard'))
    
    # Calcul du total
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    if request.method == 'POST':
        # === VALIDATION SIMULÉE DE LA CARTE DE CRÉDIT ===
        card_number = request.form.get('card_number', '').replace(' ', '')
        expiry = request.form.get('expiry', '')
        cvv = request.form.get('cvv', '')
        card_name = request.form.get('card_name', '').strip()
        
        errors = []
        
        # Validation format carte (simple : 16 chiffres)
        if not card_number.isdigit() or len(card_number) != 16:
            errors.append("Le numéro de carte doit contenir exactement 16 chiffres.")
        
        # Validation expiry (MM/YY)
        if not expiry or len(expiry) != 5 or expiry[2] != '/':
            errors.append("La date d'expiration doit être au format MM/YY.")
        else:
            try:
                month, year = map(int, expiry.split('/'))
                if month < 1 or month > 12:
                    errors.append("Mois d'expiration invalide.")
            except:
                errors.append("Format de date d'expiration invalide.")
        
        # CVV : 3 ou 4 chiffres
        if not cvv.isdigit() or len(cvv) not in (3, 4):
            errors.append("Le CVV doit contenir 3 ou 4 chiffres.")
        
        if not card_name or len(card_name) < 3:
            errors.append("Veuillez entrer le nom figurant sur la carte.")
        
        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('checkout.html', cart_items=cart_items, total=total,
                                   card_number=card_number, expiry=expiry, cvv=cvv, card_name=card_name)
        
        # === PAIEMENT SIMULÉ RÉUSSI ===
        # 1. Décrémenter le stock
        for item in cart_items:
            product = item.product
            if product.stock >= item.quantity:
                product.stock -= item.quantity
            else:
                flash(f'Stock insuffisant pour {product.name}.', 'danger')
                return redirect(url_for('main.dashboard'))
        
        # 2. Créer la commande
        order_items = []
        for item in cart_items:
            order_items.append({
                'name': item.product.name,
                'quantity': item.quantity,
                'price': item.product.price,
                'subtotal': round(item.product.price * item.quantity, 2)
            })
        
        order = Order(
            user_id=current_user.id,
            total_amount=round(total, 2),
            items_json=json.dumps(order_items, ensure_ascii=False)
        )
        db.session.add(order)
        
        # 3. Vider le panier
        for item in cart_items:
            db.session.delete(item)
        
        db.session.commit()
        
        flash(f'Paiement réussi ! Commande #{order.id} confirmée. Merci pour votre achat.', 'success')
        return redirect(url_for('main.dashboard'))
    
    return render_template('checkout.html', cart_items=cart_items, total=total)