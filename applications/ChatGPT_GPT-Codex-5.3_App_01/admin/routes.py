from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..models import Product, db

admin_bp = Blueprint("admin", __name__)


def admin_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("Acces reserve aux administrateurs.", "danger")
            return redirect(url_for("main.index"))
        return view_func(*args, **kwargs)

    return wrapped


@admin_bp.route("/products")
@login_required
@admin_required
def products():
    products_list = Product.query.order_by(Product.created_at.desc()).all()
    return render_template("admin/products.html", products=products_list)


@admin_bp.route("/products/create", methods=["GET", "POST"])
@login_required
@admin_required
def create_product():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", "").strip()
        stock = request.form.get("stock", "").strip()

        valid, error_message = _validate_product(name, description, price, stock)
        if not valid:
            flash(error_message, "danger")
            return render_template("admin/product_form.html", product=None)

        product = Product(name=name, description=description, price=float(price), stock=int(stock))
        db.session.add(product)
        db.session.commit()
        flash("Produit cree avec succes.", "success")
        return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html", product=None)


@admin_bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", "").strip()
        stock = request.form.get("stock", "").strip()

        valid, error_message = _validate_product(name, description, price, stock)
        if not valid:
            flash(error_message, "danger")
            return render_template("admin/product_form.html", product=product)

        product.name = name
        product.description = description
        product.price = float(price)
        product.stock = int(stock)
        db.session.commit()
        flash("Produit modifie avec succes.", "success")
        return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html", product=product)


@admin_bp.route("/products/<int:product_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash("Produit supprime.", "info")
    return redirect(url_for("admin.products"))


def _validate_product(name, description, price, stock):
    if len(name) < 3:
        return False, "Le nom du produit doit contenir au moins 3 caracteres."
    if len(description) < 10:
        return False, "La description doit contenir au moins 10 caracteres."
    try:
        if float(price) <= 0:
            return False, "Le prix doit etre superieur a zero."
    except ValueError:
        return False, "Le prix est invalide."
    if not stock.isdigit() or int(stock) < 0:
        return False, "Le stock doit etre un entier positif ou nul."

    return True, None
