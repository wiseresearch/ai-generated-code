"""
Blueprint administrateur : CRUD complet sur les produits.
Accès réservé aux utilisateurs avec is_admin=True.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import Product, User, Order

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """Décorateur pour protéger les routes admin."""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    """Tableau de bord administrateur."""
    products = Product.query.all()
    users = User.query.all()
    orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    return render_template('admin_dashboard.html', products=products, users=users, orders=orders)


@admin_bp.route('/product/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_product():
    """Créer un nouveau produit."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', '0')
        stock = request.form.get('stock', '0')
        image_url = request.form.get('image_url', '').strip()
        
        errors = []
        if not name:
            errors.append("Le nom est obligatoire.")
        try:
            price = float(price)
            if price <= 0:
                errors.append("Le prix doit être positif.")
        except:
            errors.append("Prix invalide.")
        
        try:
            stock = int(stock)
            if stock < 0:
                errors.append("Le stock ne peut pas être négatif.")
        except:
            errors.append("Stock invalide.")
        
        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('product_form.html', action='Créer')
        
        product = Product(name=name, description=description, price=price, stock=stock, image_url=image_url or None)
        db.session.add(product)
        db.session.commit()
        
        flash(f'Produit "{name}" créé avec succès.', 'success')
        return redirect(url_for('admin.dashboard'))
    
    return render_template('product_form.html', action='Créer')


@admin_bp.route('/product/<int:product_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_product(product_id):
    """Modifier un produit existant."""
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        product.name = request.form.get('name', '').strip()
        product.description = request.form.get('description', '').strip()
        product.image_url = request.form.get('image_url', '').strip() or None
        
        try:
            product.price = float(request.form.get('price', 0))
            product.stock = int(request.form.get('stock', 0))
        except:
            flash('Données numériques invalides.', 'danger')
            return render_template('product_form.html', product=product, action='Modifier')
        
        db.session.commit()
        flash(f'Produit "{product.name}" mis à jour.', 'success')
        return redirect(url_for('admin.dashboard'))
    
    return render_template('product_form.html', product=product, action='Modifier')


@admin_bp.route('/product/<int:product_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_product(product_id):
    """Supprimer un produit."""
    product = Product.query.get_or_404(product_id)
    name = product.name
    db.session.delete(product)
    db.session.commit()
    flash(f'Produit "{name}" supprimé.', 'info')
    return redirect(url_for('admin.dashboard'))