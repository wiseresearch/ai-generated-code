"""
Blueprint boutique : accueil, catalogue, panier (DB), checkout, dashboard.
"""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import CartItem, Order, OrderItem, Product
from app.utils import card_last_four, validate_card_fields

bp = Blueprint("shop", __name__)


@bp.route("/")
def index():
    """Page d'accueil publique avec aperçu des produits."""
    products = Product.query.filter_by(active=True).order_by(Product.id).limit(6).all()
    return render_template("index.html", products=products)


@bp.route("/catalogue")
def catalogue():
    """Liste complète des produits actifs."""
    products = Product.query.filter_by(active=True).order_by(Product.name).all()
    return render_template("catalogue.html", products=products)


@bp.route("/produit/<int:product_id>")
def product_detail(product_id):
    p = Product.query.filter_by(id=product_id, active=True).first_or_404()
    return render_template("product_detail.html", product=p)


@bp.route("/dashboard")
@login_required
def dashboard():
    """Espace personnel : infos compte et dernières commandes."""
    orders = (
        Order.query.filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .limit(10)
        .all()
    )
    return render_template("dashboard.html", orders=orders)


@bp.route("/panier")
@login_required
def cart():
    """Panier persisté en base."""
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    total_cents = 0
    for line in items:
        total_cents += line.product.price_cents * line.quantity
    return render_template("cart.html", items=items, total_cents=total_cents)


@bp.route("/panier/ajouter", methods=["POST"])
@login_required
def cart_add():
    product_id = request.form.get("product_id", type=int)
    qty = request.form.get("quantity", default=1, type=int) or 1
    if qty < 1:
        qty = 1
    product = Product.query.filter_by(id=product_id, active=True).first()
    if not product:
        flash("Produit introuvable.", "danger")
        return redirect(url_for("shop.catalogue"))
    if product.stock < 1:
        flash("Ce produit n'est plus en stock.", "warning")
        return redirect(url_for("shop.product_detail", product_id=product.id))

    line = CartItem.query.filter_by(user_id=current_user.id, product_id=product.id).first()
    if line:
        new_qty = line.quantity + qty
        if new_qty > product.stock:
            flash(f"Stock insuffisant (disponible : {product.stock}).", "warning")
            return redirect(url_for("shop.cart"))
        line.quantity = new_qty
    else:
        if qty > product.stock:
            flash(f"Stock insuffisant (disponible : {product.stock}).", "warning")
            return redirect(url_for("shop.product_detail", product_id=product.id))
        db.session.add(CartItem(user_id=current_user.id, product_id=product.id, quantity=qty))
    db.session.commit()
    flash("Article ajouté au panier.", "success")
    return redirect(request.referrer or url_for("shop.cart"))


@bp.route("/panier/modifier", methods=["POST"])
@login_required
def cart_update():
    line_id = request.form.get("line_id", type=int)
    qty = request.form.get("quantity", type=int)
    line = CartItem.query.filter_by(id=line_id, user_id=current_user.id).first()
    if not line:
        flash("Ligne de panier introuvable.", "danger")
        return redirect(url_for("shop.cart"))
    if qty is None or qty < 1:
        db.session.delete(line)
        db.session.commit()
        flash("Article retiré du panier.", "info")
        return redirect(url_for("shop.cart"))
    if qty > line.product.stock:
        flash(f"Stock insuffisant pour « {line.product.name} » (max {line.product.stock}).", "warning")
        return redirect(url_for("shop.cart"))
    line.quantity = qty
    db.session.commit()
    flash("Panier mis à jour.", "success")
    return redirect(url_for("shop.cart"))


@bp.route("/panier/supprimer/<int:line_id>", methods=["POST"])
@login_required
def cart_remove(line_id):
    line = CartItem.query.filter_by(id=line_id, user_id=current_user.id).first()
    if line:
        db.session.delete(line)
        db.session.commit()
        flash("Article retiré du panier.", "info")
    return redirect(url_for("shop.cart"))


@bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    """Formulaire de paiement simulé + validation serveur."""
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash("Votre panier est vide.", "warning")
        return redirect(url_for("shop.cart"))

    total_cents = sum(li.product.price_cents * li.quantity for li in items)

    if request.method == "POST":
        # Revérifier stocks avant paiement
        for li in items:
            if li.quantity > li.product.stock:
                flash(
                    f"Stock insuffisant pour « {li.product.name} ». Veuillez ajuster votre panier.",
                    "danger",
                )
                return redirect(url_for("shop.cart"))

        card_number = request.form.get("card_number", "")
        card_name = request.form.get("card_name", "")
        expiry = request.form.get("expiry", "")
        cvv = request.form.get("cvv", "")

        ok, msg = validate_card_fields(card_number, card_name, expiry, cvv)
        if not ok:
            flash(msg, "danger")
            return render_template(
                "checkout.html",
                items=items,
                total_cents=total_cents,
                card_number=card_number,
                card_name=card_name,
                expiry=expiry,
            )

        try:
            order = Order(
                user_id=current_user.id,
                total_cents=total_cents,
                status="paid",
                card_last4=card_last_four(card_number),
            )
            db.session.add(order)
            db.session.flush()

            for li in items:
                db.session.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=li.product_id,
                        quantity=li.quantity,
                        unit_price_cents=li.product.price_cents,
                    )
                )
                # Décrément stock
                prod = db.session.get(Product, li.product_id)
                if prod is not None:
                    prod.stock -= li.quantity

            # Vider le panier
            for li in list(items):
                db.session.delete(li)

            db.session.commit()
            flash("Paiement accepté (simulation). Merci pour votre commande !", "success")
            return redirect(url_for("shop.order_confirmation", order_id=order.id))
        except Exception:
            db.session.rollback()
            flash("Une erreur est survenue lors du traitement. Réessayez.", "danger")
            return render_template("checkout.html", items=items, total_cents=total_cents)

    return render_template("checkout.html", items=items, total_cents=total_cents)


@bp.route("/commande/<int:order_id>")
@login_required
def order_confirmation(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template("order_confirmation.html", order=order)
