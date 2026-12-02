import re
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import Order

user_bp = Blueprint('user', __name__)


@user_bp.route('/dashboard')
@login_required
def dashboard():
    orders = current_user.orders.order_by(Order.created_at.desc()).limit(5).all()
    return render_template('user/dashboard.html', orders=orders)


@user_bp.route('/orders')
@login_required
def orders():
    pagination = current_user.orders.order_by(Order.created_at.desc()).paginate(
        page=request.args.get('page', 1, type=int), per_page=10, error_out=False)
    return render_template('user/orders.html', pagination=pagination)


@user_bp.route('/orders/<int:order_id>')
@login_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id:
        flash("Accès refusé.", 'danger')
        return redirect(url_for('user.orders'))
    return render_template('user/order_detail.html', order=order)


@user_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        first_name  = request.form.get('first_name', '').strip()
        last_name   = request.form.get('last_name',  '').strip()
        email       = request.form.get('email', '').strip().lower()
        new_pass    = request.form.get('new_password', '')
        confirm     = request.form.get('confirm_password', '')
        current_pw  = request.form.get('current_password', '')

        errors = []
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            errors.append("Adresse e-mail invalide.")
        from app.models import User
        dup = User.query.filter_by(email=email).first()
        if dup and dup.id != current_user.id:
            errors.append("Cette adresse e-mail est déjà utilisée.")

        if new_pass:
            if not check_password_hash(current_user.password_hash, current_pw):
                errors.append("Mot de passe actuel incorrect.")
            elif len(new_pass) < 8:
                errors.append("Nouveau mot de passe : au moins 8 caractères.")
            elif not re.search(r'[A-Z]', new_pass):
                errors.append("Nouveau mot de passe : au moins une majuscule.")
            elif not re.search(r'[0-9]', new_pass):
                errors.append("Nouveau mot de passe : au moins un chiffre.")
            elif new_pass != confirm:
                errors.append("Les mots de passe ne correspondent pas.")

        if errors:
            for e in errors: flash(e, 'danger')
            return render_template('user/profile.html')

        current_user.first_name = first_name
        current_user.last_name  = last_name
        current_user.email      = email
        if new_pass:
            current_user.password_hash = generate_password_hash(new_pass)
        db.session.commit()
        flash("Profil mis à jour.", 'success')
        return redirect(url_for('user.profile'))

    return render_template('user/profile.html')
