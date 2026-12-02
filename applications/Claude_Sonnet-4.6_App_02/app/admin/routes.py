from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import User, Product, Order, OrderItem

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/')
@admin_required
def dashboard():
    confirmed = ['confirmée', 'expédiée', 'livrée']
    stats = {
        'total_users':    User.query.count(),
        'total_products': Product.query.filter_by(is_active=True).count(),
        'total_orders':   Order.query.count(),
        'total_revenue':  round(sum(
            o.total for o in Order.query.filter(Order.status.in_(confirmed)).all()), 2),
        'low_stock':     Product.query.filter(Product.stock <= 5, Product.is_active == True).all(),
        'recent_orders': Order.query.order_by(Order.created_at.desc()).limit(10).all(),
    }
    return render_template('admin/dashboard.html', stats=stats)


# ── Produits ────────────────────────────────────────────────────────
@admin_bp.route('/products')
@admin_required
def products():
    pagination = Product.query.order_by(Product.created_at.desc()).paginate(
        page=request.args.get('page', 1, type=int), per_page=15, error_out=False)
    return render_template('admin/products.html',
                           products=pagination.items, pagination=pagination)


@admin_bp.route('/products/add', methods=['GET', 'POST'])
@admin_required
def add_product():
    if request.method == 'POST':
        errors, product = _process_product_form(None)
        if errors:
            for e in errors: flash(e, 'danger')
            return render_template('admin/product_form.html',
                                   product=None, form_data=request.form, action='Ajouter')
        db.session.add(product)
        db.session.commit()
        flash(f'Produit "{product.name}" ajouté.', 'success')
        return redirect(url_for('admin.products'))
    return render_template('admin/product_form.html', product=None, action='Ajouter')


@admin_bp.route('/products/edit/<int:pid>', methods=['GET', 'POST'])
@admin_required
def edit_product(pid):
    product = Product.query.get_or_404(pid)
    if request.method == 'POST':
        errors, _ = _process_product_form(product)
        if errors:
            for e in errors: flash(e, 'danger')
            return render_template('admin/product_form.html',
                                   product=product, form_data=request.form, action='Modifier')
        db.session.commit()
        flash(f'Produit "{product.name}" mis à jour.', 'success')
        return redirect(url_for('admin.products'))
    return render_template('admin/product_form.html', product=product, action='Modifier')


@admin_bp.route('/products/delete/<int:pid>', methods=['POST'])
@admin_required
def delete_product(pid):
    product = Product.query.get_or_404(pid)
    product.is_active = False
    db.session.commit()
    flash(f'Produit "{product.name}" désactivé.', 'info')
    return redirect(url_for('admin.products'))


@admin_bp.route('/products/restore/<int:pid>', methods=['POST'])
@admin_required
def restore_product(pid):
    product = Product.query.get_or_404(pid)
    product.is_active = True
    db.session.commit()
    flash(f'Produit "{product.name}" réactivé.', 'success')
    return redirect(url_for('admin.products'))


def _process_product_form(product):
    name      = request.form.get('name', '').strip()
    desc      = request.form.get('description', '').strip()
    price_s   = request.form.get('price', '').strip()
    stock_s   = request.form.get('stock', '').strip()
    category  = request.form.get('category', '').strip() or 'Général'
    image_url = request.form.get('image_url', '').strip()

    errors = []
    if not name: errors.append("Le nom est requis.")
    try:
        price = round(float(price_s), 2)
        if price <= 0: raise ValueError
    except (ValueError, TypeError):
        errors.append("Le prix doit être un nombre positif.")
        price = 0.0
    try:
        stock = int(stock_s)
        if stock < 0: raise ValueError
    except (ValueError, TypeError):
        errors.append("Le stock doit être un entier positif ou nul.")
        stock = 0

    if errors:
        return errors, product

    if product is None:
        product = Product()
    product.name        = name
    product.description = desc
    product.price       = price
    product.stock       = stock
    product.category    = category
    product.image_url   = image_url
    return [], product


# ── Commandes ───────────────────────────────────────────────────────
@admin_bp.route('/orders')
@admin_required
def orders():
    status = request.args.get('status', '')
    query  = Order.query.order_by(Order.created_at.desc())
    if status:
        query = query.filter_by(status=status)
    pagination = query.paginate(
        page=request.args.get('page', 1, type=int), per_page=20, error_out=False)
    return render_template('admin/orders.html',
                           orders=pagination.items, pagination=pagination,
                           current_status=status)


@admin_bp.route('/orders/<int:oid>/status', methods=['POST'])
@admin_required
def update_order_status(oid):
    order  = Order.query.get_or_404(oid)
    status = request.form.get('status', '')
    if status in ['en attente', 'confirmée', 'expédiée', 'livrée', 'annulée']:
        order.status = status
        db.session.commit()
        flash(f'Commande #{order.id} → {status}.', 'success')
    return redirect(url_for('admin.orders'))


# ── Utilisateurs ────────────────────────────────────────────────────
@admin_bp.route('/users')
@admin_required
def users():
    pagination = User.query.order_by(User.created_at.desc()).paginate(
        page=request.args.get('page', 1, type=int), per_page=20, error_out=False)
    return render_template('admin/users.html',
                           users=pagination.items, pagination=pagination)


@admin_bp.route('/users/<int:uid>/toggle-admin', methods=['POST'])
@admin_required
def toggle_admin(uid):
    user = User.query.get_or_404(uid)
    if user.id == current_user.id:
        flash("Vous ne pouvez pas modifier votre propre rôle.", 'warning')
        return redirect(url_for('admin.users'))
    user.is_admin = not user.is_admin
    db.session.commit()
    flash(f'{user.username} est maintenant {"administrateur" if user.is_admin else "client"}.', 'info')
    return redirect(url_for('admin.users'))


# ── Erreurs globales ────────────────────────────────────────────────
@admin_bp.app_errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403

@admin_bp.app_errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404
