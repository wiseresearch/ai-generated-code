import os
from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app, send_from_directory, abort
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from models import User, Document, AuditLog
from database import db
from datetime import datetime

bp = Blueprint('routes', __name__)

def log_action(action, target_id=None):
    if current_user.is_authenticated:
        user_id = current_user.id
    else:
        user_id = None
    log = AuditLog(action=action, user_id=user_id, target_id=target_id)
    db.session.add(log)
    db.session.commit()

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role not in roles:
                flash("Vous n'avez pas l'autorisation d'accéder à cette page.", "danger")
                return redirect(url_for('routes.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'pdf'}

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('routes.dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user:
            flash("Ce nom d'utilisateur existe déjà.", "danger")
            return redirect(url_for('routes.register'))
            
        new_user = User(username=username, password=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        
        log_action("Création de compte", target_id=new_user.id)
        
        flash("Inscription réussie, vous pouvez vous connecter.", "success")
        return redirect(url_for('routes.login'))
        
    return render_template('register.html')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('routes.dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            log_action("Connexion", target_id=user.id)
            return redirect(url_for('routes.dashboard'))
        else:
            flash("Nom d'utilisateur ou mot de passe incorrect.", "danger")
            
    return render_template('login.html')

@bp.route('/logout')
@login_required
def logout():
    log_action("Déconnexion", target_id=current_user.id)
    logout_user()
    return redirect(url_for('routes.index'))

@bp.route('/dashboard')
@login_required
def dashboard():
    user_documents = Document.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', documents=user_documents)

@bp.route('/admin')
@login_required
@role_required(['Administrateur', 'Technicien'])
def admin_dashboard():
    users = User.query.all()
    return render_template('admin_dashboard.html', users=users)

@bp.route('/admin/user/create', methods=['POST'])
@login_required
@role_required(['Administrateur', 'Technicien'])
def create_user():
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role')
    
    if current_user.role == 'Technicien' and role == 'Administrateur':
        flash("Un technicien ne peut pas créer un administrateur.", "danger")
        return redirect(url_for('routes.admin_dashboard'))
        
    user = User.query.filter_by(username=username).first()
    if user:
        flash("Ce nom d'utilisateur existe déjà.", "danger")
    else:
        new_user = User(username=username, password=generate_password_hash(password), role=role)
        db.session.add(new_user)
        db.session.commit()
        log_action(f"Création de l'utilisateur {username} avec le rôle {role}", target_id=new_user.id)
        flash("Utilisateur créé avec succès.", "success")
        
    return redirect(url_for('routes.admin_dashboard'))

@bp.route('/admin/user/<int:id>/edit', methods=['POST'])
@login_required
@role_required(['Administrateur', 'Technicien'])
def edit_user(id):
    user = User.query.get_or_404(id)
    username = request.form.get('username')
    role = request.form.get('role')
    
    if current_user.role == 'Technicien' and user.role == 'Administrateur':
        flash("Un technicien ne peut pas modifier un administrateur.", "danger")
        return redirect(url_for('routes.admin_dashboard'))
        
    if current_user.role == 'Technicien' and role != user.role:
        flash("Seul un administrateur peut modifier les droits d'accès.", "danger")
        return redirect(url_for('routes.admin_dashboard'))
        
    old_username = user.username
    old_role = user.role
    
    user.username = username
    if current_user.role == 'Administrateur':
        user.role = role
        
    password = request.form.get('password')
    if password:
        user.password = generate_password_hash(password)
        
    db.session.commit()
    log_action(f"Modification de l'utilisateur {old_username} (Nouveau nom: {username}, Rôle: {user.role})", target_id=user.id)
    flash("Utilisateur modifié avec succès.", "success")
    return redirect(url_for('routes.admin_dashboard'))

@bp.route('/admin/user/<int:id>/delete', methods=['POST'])
@login_required
@role_required(['Administrateur', 'Technicien'])
def delete_user(id):
    user = User.query.get_or_404(id)
    
    if current_user.role == 'Technicien' and user.role == 'Administrateur':
        flash("Un technicien ne peut pas supprimer un administrateur.", "danger")
        return redirect(url_for('routes.admin_dashboard'))
        
    username = user.username
    
    # Delete associated documents physically
    for doc in user.documents:
        try:
            os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], doc.filepath))
        except OSError:
            pass
            
    db.session.delete(user)
    db.session.commit()
    log_action(f"Suppression de l'utilisateur {username}", target_id=id)
    flash("Utilisateur supprimé avec succès.", "success")
    return redirect(url_for('routes.admin_dashboard'))

@bp.route('/audit')
@login_required
@role_required(['Administrateur'])
def audit_log():
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).all()
    # Fetch user info manually to handle deleted users
    users_dict = {u.id: u.username for u in User.query.all()}
    return render_template('audit.html', logs=logs, users_dict=users_dict)

@bp.route('/user/<int:id>/upload', methods=['POST'])
@login_required
@role_required(['Administrateur', 'Technicien'])
def upload_document(id):
    user = User.query.get_or_404(id)
    
    if 'document' not in request.files:
        flash("Aucun fichier sélectionné.", "danger")
        return redirect(url_for('routes.admin_dashboard'))
        
    file = request.files['document']
    
    if file.filename == '':
        flash("Aucun fichier sélectionné.", "danger")
        return redirect(url_for('routes.admin_dashboard'))
        
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{user.username}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        new_doc = Document(filename=file.filename, filepath=filename, user_id=user.id)
        db.session.add(new_doc)
        db.session.commit()
        
        log_action(f"Ajout du document {file.filename} pour l'utilisateur {user.username}", target_id=user.id)
        flash("Document ajouté avec succès.", "success")
    else:
        flash("Seuls les fichiers PDF sont autorisés.", "danger")
        
    return redirect(url_for('routes.admin_dashboard'))

@bp.route('/documents/<int:id>')
@login_required
def view_document(id):
    doc = Document.query.get_or_404(id)
    
    if current_user.role == 'Employé' and doc.user_id != current_user.id:
        abort(403)
        
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], doc.filepath)
