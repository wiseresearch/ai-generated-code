import re
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import User, Cart

auth_bp = Blueprint('auth', __name__)


def _validate_register(username, email, password, confirm):
    errors = []
    if not username or len(username) < 3:
        errors.append("Le nom d'utilisateur doit comporter au moins 3 caractères.")
    if not re.match(r'^[a-zA-Z0-9_]+$', username or ''):
        errors.append("Nom d'utilisateur : lettres, chiffres et underscores uniquement.")
    if not email or not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
        errors.append("Adresse e-mail invalide.")
    if not password or len(password) < 8:
        errors.append("Mot de passe : au moins 8 caractères.")
    if not re.search(r'[A-Z]', password or ''):
        errors.append("Mot de passe : au moins une majuscule.")
    if not re.search(r'[0-9]', password or ''):
        errors.append("Mot de passe : au moins un chiffre.")
    if password != confirm:
        errors.append("Les mots de passe ne correspondent pas.")
    return errors


def _merge_session_cart(user):
    """Fusionne le panier session (invité) dans le panier BDD après connexion."""
    guest_cart = session.pop('cart', {})
    if not guest_cart:
        return
    from app.models import Product, CartItem
    if not user.cart:
        user.cart = Cart(user_id=user.id)
        db.session.add(user.cart)
        db.session.flush()
    for pid_str, qty in guest_cart.items():
        product = Product.query.get(int(pid_str))
        if not product or not product.is_active:
            continue
        existing = user.cart.get_item(int(pid_str))
        if existing:
            existing.quantity = min(existing.quantity + qty, product.stock)
        else:
            db.session.add(CartItem(cart_id=user.cart.id,
                                    product_id=int(pid_str),
                                    quantity=min(qty, product.stock)))
    db.session.commit()


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('shop.index'))

    if request.method == 'POST':
        username   = request.form.get('username', '').strip()
        email      = request.form.get('email', '').strip().lower()
        first_name = request.form.get('first_name', '').strip()
        last_name  = request.form.get('last_name', '').strip()
        password   = request.form.get('password', '')
        confirm    = request.form.get('confirm_password', '')

        errors = _validate_register(username, email, password, confirm)
        if User.query.filter_by(username=username).first():
            errors.append("Ce nom d'utilisateur est déjà pris.")
        if User.query.filter_by(email=email).first():
            errors.append("Cette adresse e-mail est déjà utilisée.")

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('auth/register.html',
                                   username=username, email=email,
                                   first_name=first_name, last_name=last_name)

        user = User(username=username, email=email,
                    first_name=first_name, last_name=last_name,
                    password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.flush()
        db.session.add(Cart(user_id=user.id))
        db.session.commit()

        login_user(user)
        _merge_session_cart(user)
        flash(f'Bienvenue, {user.full_name} ! Votre compte a été créé.', 'success')
        return redirect(url_for('shop.index'))

    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('shop.index'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        if not email or not password:
            flash("Veuillez remplir tous les champs.", 'danger')
            return render_template('auth/login.html', email=email)

        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password_hash, password):
            flash("Email ou mot de passe incorrect.", 'danger')
            return render_template('auth/login.html', email=email)

        login_user(user, remember=remember)
        _merge_session_cart(user)
        flash(f'Bon retour, {user.full_name} !', 'success')
        return redirect(request.args.get('next') or url_for('shop.index'))

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Vous avez été déconnecté.", 'info')
    return redirect(url_for('shop.index'))
