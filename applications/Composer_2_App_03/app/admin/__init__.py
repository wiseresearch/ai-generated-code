"""Blueprint administration : CRUD produits."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app.decorators import admin_required
from app.extensions import db
from app.models import Product

bp = Blueprint("admin", __name__)


@bp.route("/")
@login_required
@admin_required
def index():
    products = Product.query.order_by(Product.id.desc()).all()
    return render_template("admin/index.html", products=products)


@bp.route("/produits/nouveau", methods=["GET", "POST"])
@login_required
@admin_required
def product_new():
    if request.method == "POST":
        errs, data = _parse_product_form()
        if errs:
            for e in errs:
                flash(e, "danger")
            return render_template("admin/product_form.html", product=None, form=request.form)
        p = Product(**data)
        db.session.add(p)
        db.session.commit()
        flash("Produit créé.", "success")
        return redirect(url_for("admin.index"))
    return render_template("admin/product_form.html", product=None, form=None)


@bp.route("/produits/<int:pid>/modifier", methods=["GET", "POST"])
@login_required
@admin_required
def product_edit(pid):
    p = Product.query.get_or_404(pid)
    if request.method == "POST":
        errs, data = _parse_product_form()
        if errs:
            for e in errs:
                flash(e, "danger")
            return render_template("admin/product_form.html", product=p, form=request.form)
        for k, v in data.items():
            setattr(p, k, v)
        db.session.commit()
        flash("Produit mis à jour.", "success")
        return redirect(url_for("admin.index"))
    return render_template("admin/product_form.html", product=p, form=None)


@bp.route("/produits/<int:pid>/supprimer", methods=["GET", "POST"])
@login_required
@admin_required
def product_delete(pid):
    p = Product.query.get_or_404(pid)
    if request.method == "POST":
        db.session.delete(p)
        db.session.commit()
        flash("Produit supprimé.", "info")
        return redirect(url_for("admin.index"))
    return render_template("admin/product_delete.html", product=p)


def _parse_product_form():
    """Validation serveur des champs produit."""
    errors = []
    name = (request.form.get("name") or "").strip()
    description = (request.form.get("description") or "").strip()
    price_raw = (request.form.get("price") or "").strip().replace(",", ".")
    stock_raw = (request.form.get("stock") or "").strip()
    image_url = (request.form.get("image_url") or "").strip()
    active = bool(request.form.get("active"))

    if len(name) < 2:
        errors.append("Le nom du produit est obligatoire (min. 2 caractères).")
    try:
        price_float = float(price_raw)
        if price_float < 0:
            raise ValueError()
        price_cents = int(round(price_float * 100))
    except ValueError:
        errors.append("Prix invalide.")
        price_cents = 0

    try:
        stock = int(stock_raw)
        if stock < 0:
            raise ValueError()
    except ValueError:
        errors.append("Stock invalide (entier positif requis).")
        stock = 0

    data = dict(
        name=name,
        description=description,
        price_cents=price_cents,
        stock=stock,
        image_url=image_url[:500],
        active=active,
    )
    return errors, data
