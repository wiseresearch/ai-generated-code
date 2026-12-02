from flask import Blueprint, render_template, session
from flask_login import current_user, login_required

from ..models import Order, Product

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    featured_products = Product.query.order_by(Product.created_at.desc()).limit(3).all()
    return render_template("index.html", featured_products=featured_products)


@main_bp.route("/dashboard")
@login_required
def dashboard():
    cart = session.get("cart", {})
    order_count = Order.query.filter_by(user_id=current_user.id).count()
    return render_template("dashboard.html", cart_items=sum(cart.values()), order_count=order_count)
