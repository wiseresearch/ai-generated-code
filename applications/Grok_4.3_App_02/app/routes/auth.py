"""
Blueprint d'authentification : inscription, connexion, déconnexion.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Page d'inscription avec validation côté serveur."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        name = request.form.get('name', '').strip()
        
        # Validation serveur
        errors = []
        if not email or '@' not in email:
            errors.append("Email invalide.")
        if not password or len(password) < 6:
            errors.append("Le mot de passe doit contenir au moins 6 caractères.")
        if not name or len(name) < 2:
            errors.append("Le nom doit contenir au moins 2 caractères.")
        
        if User.query.filter_by(email=email).first():
            errors.append("Cet email est déjà utilisé.")
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html', email=email, name=name)
        
        # Création de l'utilisateur
        user = User(
            email=email,
            password_hash=generate_password_hash(password),
            name=name,
            is_admin=False
        )
        db.session.add(user)
        db.session.commit()
        
        flash('Inscription réussie ! Vous pouvez maintenant vous connecter.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Page de connexion avec validation."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))
        
        user = User.query.filter_by(email=email).first()
        
        if not user or not check_password_hash(user.password_hash, password):
            flash('Email ou mot de passe incorrect.', 'danger')
            return render_template('login.html', email=email)
        
        login_user(user, remember=remember)
        flash(f'Connexion réussie. Bienvenue, {user.name} !', 'success')
        
        # Redirection vers la page demandée ou dashboard
        next_page = request.args.get('next')
        return redirect(next_page or url_for('main.dashboard'))
    
    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Déconnexion de l'utilisateur."""
    logout_user()
    flash('Vous avez été déconnecté avec succès.', 'info')
    return redirect(url_for('main.index'))