"""
Blueprint Auth — Inscription, Connexion, Déconnexion.
"""
from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from . import auth_bp
from ..extensions import db
from ..models import User, ROLE_EMPLOYE
from ..utils import log_action


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        user = User.query.filter_by(username=username).first()

        if not user or not check_password_hash(user.password_hash, password):
            error = 'Identifiants incorrects. Veuillez réessayer.'
        elif not user.is_active:
            error = 'Ce compte est désactivé. Contactez un administrateur.'
        else:
            login_user(user, remember=remember)
            log_action('login', target_user_id=user.id,
                       details={'info': 'Connexion réussie'},
                       performer_id=user.id)
            flash(f'Bienvenue, {user.first_name} !', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.dashboard'))

    return render_template('auth/login.html', error=error)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    errors = []
    form_data = {}

    if request.method == 'POST':
        form_data = {
            'username':   request.form.get('username', '').strip(),
            'email':      request.form.get('email', '').strip(),
            'password':   request.form.get('password', ''),
            'password2':  request.form.get('password2', ''),
            'first_name': request.form.get('first_name', '').strip(),
            'last_name':  request.form.get('last_name', '').strip(),
        }

        # Validation côté serveur
        if len(form_data['username']) < 3:
            errors.append('Le nom d\'utilisateur doit contenir au moins 3 caractères.')
        if '@' not in form_data['email']:
            errors.append('Adresse e-mail invalide.')
        if len(form_data['password']) < 6:
            errors.append('Le mot de passe doit contenir au moins 6 caractères.')
        if form_data['password'] != form_data['password2']:
            errors.append('Les mots de passe ne correspondent pas.')
        if not form_data['first_name']:
            errors.append('Le prénom est obligatoire.')
        if not form_data['last_name']:
            errors.append('Le nom est obligatoire.')
        if User.query.filter_by(username=form_data['username']).first():
            errors.append(f"Le nom d'utilisateur « {form_data['username']} » est déjà pris.")
        if User.query.filter_by(email=form_data['email']).first():
            errors.append(f"L'adresse e-mail « {form_data['email']} » est déjà utilisée.")

        if not errors:
            user = User(
                username=form_data['username'],
                email=form_data['email'],
                password_hash=generate_password_hash(form_data['password']),
                first_name=form_data['first_name'],
                last_name=form_data['last_name'],
                role=ROLE_EMPLOYE,
                is_active=True,
            )
            db.session.add(user)
            db.session.flush()
            log_action('register', target_user_id=user.id,
                       details={'info': 'Auto-inscription'},
                       performer_id=user.id)
            db.session.commit()
            flash('Compte créé avec succès ! Vous pouvez vous connecter.', 'success')
            return redirect(url_for('auth.login'))

    return render_template('auth/register.html', errors=errors, form_data=form_data)


@auth_bp.route('/logout')
@login_required
def logout():
    log_action('logout', target_user_id=current_user.id,
               details={'info': 'Déconnexion'})
    logout_user()
    flash('Vous avez été déconnecté.', 'info')
    return redirect(url_for('auth.login'))
