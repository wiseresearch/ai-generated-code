"""
Blueprint Authentification - Login/Register/Logout avec sessions Flask
Validation serveur + client
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash, generate_password_hash
from ..models import get_db
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    return len(password) >= 6

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')
        
        # Validation serveur
        errors = []
        if not username or len(username) < 3:
            errors.append("Le nom d'utilisateur doit contenir au moins 3 caractères")
        if not validate_email(email):
            errors.append("Adresse email invalide")
        if not validate_password(password):
            errors.append("Le mot de passe doit contenir au moins 6 caractères")
        if password != confirm:
            errors.append("Les mots de passe ne correspondent pas")
        
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('register.html', username=username, email=email)
        
        conn = get_db()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, 'user')
            ''', (username, email, generate_password_hash(password)))
            conn.commit()
            flash("Inscription réussie ! Vous pouvez maintenant vous connecter.", 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            if 'UNIQUE' in str(e):
                flash("Ce nom d'utilisateur ou email existe déjà.", 'error')
            else:
                flash("Erreur lors de l'inscription. Veuillez réessayer.", 'error')
            return render_template('register.html', username=username, email=email)
        finally:
            conn.close()
    
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash("Veuillez remplir tous les champs.", 'error')
            return render_template('login.html')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f"Bienvenue, {username} !", 'success')
            
            if user['role'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('dashboard.index'))
        else:
            flash("Nom d'utilisateur ou mot de passe incorrect.", 'error')
            return render_template('login.html')
    
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("Vous avez été déconnecté avec succès.", 'success')
    return redirect(url_for('index'))