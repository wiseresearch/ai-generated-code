from datetime import datetime
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app.extensions import db
from app.models import User
from app.auth import auth_bp
from app.auth.forms import LoginForm, RegisterForm


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.index') if current_user.is_admin else url_for('dashboard.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip()).first()
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Compte désactivé. Contactez un administrateur.', 'danger')
                return redirect(url_for('auth.login'))

            login_user(user, remember=form.remember_me.data)
            user.last_login = datetime.utcnow()
            db.session.commit()

            flash(f'Bienvenue, {user.username} !', 'success')
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect(url_for('admin.index') if user.is_admin else url_for('dashboard.index'))

        flash('Identifiants incorrects. Vérifiez votre nom d\'utilisateur et mot de passe.', 'danger')

    return render_template('auth/login.html', form=form, title='Connexion')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Ce nom d\'utilisateur est déjà pris.', 'danger')
            return render_template('auth/register.html', form=form, title='Inscription')

        if User.query.filter_by(email=form.email.data).first():
            flash('Cette adresse email est déjà utilisée.', 'danger')
            return render_template('auth/register.html', form=form, title='Inscription')

        user = User(username=form.username.data.strip(), email=form.email.data.strip(), role='user')
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash('Compte créé ! Vous pouvez maintenant vous connecter.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form=form, title='Inscription')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Déconnexion réussie. À bientôt !', 'info')
    return redirect(url_for('index'))
