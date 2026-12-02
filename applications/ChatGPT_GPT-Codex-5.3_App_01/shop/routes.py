import re
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required

from ..models import Order, OrderItem, Product, db

shop_bp = Blueprint("shop", __name__)

CARD_PATTERN = re.compile(r"^\d{16}$")
EXPIRY_PATTERN = re.compile(r"^(0[1-9]|1[0-2])\/\d{2}$")
CVV_PATTERN = re.compile(r"^\d{3,4}$")


def _get_cart():
    return session.setdefault("cart", {})


def _load_cart_products(cart):
    if not cart:
        return []

    product_ids = [int(pid) for pid in cart.keys()]
    products = Product.query.filter(Product.id.in_(product_ids)).all()
    products_by_id = {product.id: product for product in products}

    cart_items = []
    for pid_str, qty in cart.items():
        product = products_by_id.get(int(pid_str))
        if product:
            cart_items.append(
                {
                    "product": product,
                    "quantity": int(qty),
                    "line_total": product.price * int(qty),
                }
            )
    return cart_items


@shop_bp.route("/products")
def products():
    products_list = Product.query.order_by(Product.created_at.desc()).all()
    return render_template("shop/products.html", products=products_list)


@shop_bp.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    cart = _get_cart()
    current_quantity = int(cart.get(str(product_id), 0))

    if current_quantity + 1 > product.stock:
        flash("Stock insuffisant pour ce produit.", "danger")
        return redirect(url_for("shop.products"))

    cart[str(product_id)] = current_quantity + 1
    session.modified = True
    flash(f"{product.name} ajoute au panier.", "success")
    return redirect(url_for("shop.products"))


@shop_bp.route("/cart")
@login_required
def cart():
    cart_items = _load_cart_products(_get_cart())
    total = sum(item["line_total"] for item in cart_items)
    return render_template("shop/cart.html", cart_items=cart_items, total=total)


@shop_bp.route("/cart/update/<int:product_id>", methods=["POST"])
@login_required
def update_cart_item(product_id):
    quantity = request.form.get("quantity", "1")
    if not quantity.isdigit() or int(quantity) < 1:
        flash("Quantite invalide.", "danger")
        return redirect(url_for("shop.cart"))

    product = Product.query.get_or_404(product_id)
    quantity_int = int(quantity)
    if quantity_int > product.stock:
        flash("La quantite demandee depasse le stock disponible.", "danger")
        return redirect(url_for("shop.cart"))

    cart = _get_cart()
    cart[str(product_id)] = quantity_int
    session.modified = True
    flash("Panier mis a jour.", "success")
    return redirect(url_for("shop.cart"))


@shop_bp.route("/cart/remove/<int:product_id>", methods=["POST"])
@login_required
def remove_cart_item(product_id):
    cart = _get_cart()
    cart.pop(str(product_id), None)
    session.modified = True
    flash("Produit retire du panier.", "info")
    return redirect(url_for("shop.cart"))


@shop_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart = _get_cart()
    cart_items = _load_cart_products(cart)
    total = sum(item["line_total"] for item in cart_items)

    if not cart_items:
        flash("Votre panier est vide.", "warning")
        return redirect(url_for("shop.products"))

    if request.method == "POST":
        card_number = request.form.get("card_number", "").replace(" ", "")
        expiry = request.form.get("expiry", "").strip()
        cvv = request.form.get("cvv", "").strip()
        cardholder = request.form.get("cardholder", "").strip()

        if len(cardholder) < 3:
            flash("Le nom du titulaire est invalide.", "danger")
            return render_template("shop/checkout.html", cart_items=cart_items, total=total)
        if not CARD_PATTERN.match(card_number):
            flash("Le numero de carte doit contenir exactement 16 chiffres.", "danger")
            return render_template("shop/checkout.html", cart_items=cart_items, total=total)
        if not EXPIRY_PATTERN.match(expiry):
            flash("Format d'expiration invalide. Utilisez MM/AA.", "danger")
            return render_template("shop/checkout.html", cart_items=cart_items, total=total)
        if not CVV_PATTERN.match(cvv):
            flash("Le CVV doit contenir 3 ou 4 chiffres.", "danger")
            return render_template("shop/checkout.html", cart_items=cart_items, total=total)
        if _is_expired(expiry):
            flash("La carte est expiree.", "danger")
            return render_template("shop/checkout.html", cart_items=cart_items, total=total)

        for item in cart_items:
            if item["quantity"] > item["product"].stock:
                flash(f"Stock insuffisant pour {item['product'].name}.", "danger")
                return redirect(url_for("shop.cart"))

        try:
            order = Order(
                user_id=current_user.id,
                total_amount=total,
                payment_card_mask=f"**** **** **** {card_number[-4:]}",
            )
            db.session.add(order)
            db.session.flush()

            for item in cart_items:
                product = item["product"]
                product.stock -= item["quantity"]
                db.session.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=item["quantity"],
                        unit_price=product.price,
                    )
                )

            db.session.commit()
            session["cart"] = {}
            flash("Paiement simule reussi. Merci pour votre achat.", "success")
            return redirect(url_for("shop.checkout_success", order_id=order.id))
        except Exception:
            db.session.rollback()
            flash("Une erreur est survenue lors du paiement. Veuillez reessayer.", "danger")
            return render_template("shop/checkout.html", cart_items=cart_items, total=total)

    return render_template("shop/checkout.html", cart_items=cart_items, total=total)


@shop_bp.route("/checkout/success/<int:order_id>")
@login_required
def checkout_success(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template("shop/checkout_success.html", order=order)


def _is_expired(expiry):
    month, year = expiry.split("/")
    now = datetime.utcnow()
    exp_year = 2000 + int(year)
    exp_month = int(month)
    if exp_year < now.year:
        return True
    if exp_year == now.year and exp_month < now.month:
        return True
    return False
