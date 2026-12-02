from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from ..models.user import User
from ..models.patient import Patient
from ..models.doctor import Doctor
from .. import db
from werkzeug.security import check_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        role = request.form.get('role', 'patient')

        if User.query.filter_by(username=username).first():
            flash('Nom d\'utilisateur déjà pris !')
            return redirect(url_for('auth.register'))

        if User.query.filter_by(email=email).first():
            flash('Email déjà utilisé !')
            return redirect(url_for('auth.register'))

        user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            role=role
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        if role == 'patient':
            patient = Patient(user_id=user.id)
            db.session.add(patient)
        elif role == 'doctor':
            doctor = Doctor(
                user_id=user.id,
                specialization=request.form.get('specialization', 'Généraliste'),
                license_number=f'LIC-{user.id}'
            )
            db.session.add(doctor)
        db.session.commit()

        flash('Inscription réussie ! Connectez-vous.')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('users.dashboard'))

        flash('Nom d\'utilisateur ou mot de passe incorrect !')

    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
