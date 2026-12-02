"""
Blueprint principal : page d'accueil, dashboard utilisateur.
"""

from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Product, Order

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Page d'accueil publique avec liste des produits."""
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('index.html', products=products)


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Espace personnel de l'utilisateur authentifié."""
    # Commandes de l'utilisateur
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    
    # Panier actuel
    from app.models import CartItem
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    cart_total = sum(item.product.price * item.quantity for item in cart_items)
    
    return render_template('dashboard.html', orders=orders, cart_items=cart_items, cart_total=cart_total)