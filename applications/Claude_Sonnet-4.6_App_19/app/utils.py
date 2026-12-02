"""
Fonctions utilitaires partagées : journal d'audit, validation, fichiers.
"""
import os
import uuid
import json
from functools import wraps
from flask import abort, request, current_app
from flask_login import current_user
from .extensions import db
from .models import AuditLog, ROLE_ADMIN, ROLE_TECHNICIEN


# ── Décorateurs de contrôle d'accès ──────────────────────────────────────

def admin_required(f):
    """Route accessible aux administrateurs uniquement."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != ROLE_ADMIN:
            abort(403)
        return f(*args, **kwargs)
    return decorated


def staff_required(f):
    """Route accessible aux administrateurs et techniciens."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in (ROLE_ADMIN, ROLE_TECHNICIEN):
            abort(403)
        return f(*args, **kwargs)
    return decorated


# ── Journal d'audit ───────────────────────────────────────────────────────

def log_action(action, target_user_id=None, details=None, performer_id=None):
    """
    Enregistre une entrée dans le journal d'audit.

    :param action:         Code de l'action (create, update, delete, …)
    :param target_user_id: ID de l'utilisateur cible
    :param details:        dict ou str à sérialiser en JSON
    :param performer_id:   ID de l'auteur (utilise current_user si None)
    """
    try:
        performer = performer_id
        if performer is None and current_user and current_user.is_authenticated:
            performer = current_user.id

        if isinstance(details, dict):
            details = json.dumps(details, ensure_ascii=False)

        entry = AuditLog(
            action=action,
            target_user_id=target_user_id,
            performed_by_id=performer,
            details=details,
            ip_address=_get_client_ip(),
        )
        db.session.add(entry)
        db.session.commit()
    except Exception as e:
        current_app.logger.error(f'Erreur journal d\'audit : {e}')


def _get_client_ip():
    """Récupère l'adresse IP réelle du client (proxy-aware)."""
    if request.headers.get('X-Forwarded-For'):
        return request.headers['X-Forwarded-For'].split(',')[0].strip()
    return request.remote_addr


# ── Gestion des fichiers ──────────────────────────────────────────────────

def allowed_file(filename):
    """Vérifie que l'extension est autorisée (PDF uniquement)."""
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', {'pdf'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed


def save_uploaded_file(file):
    """
    Sauvegarde un fichier uploadé avec un nom unique (UUID).
    Retourne (stored_filename, file_size) ou lève une exception.
    """
    ext = file.filename.rsplit('.', 1)[1].lower()
    stored_name = f'{uuid.uuid4().hex}.{ext}'
    upload_dir = current_app.config['UPLOAD_FOLDER']
    filepath = os.path.join(upload_dir, stored_name)
    file.save(filepath)
    file_size = os.path.getsize(filepath)
    return stored_name, file_size


def delete_file(filename):
    """Supprime un fichier du dossier uploads si il existe."""
    try:
        path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(path):
            os.remove(path)
    except Exception as e:
        current_app.logger.error(f'Erreur suppression fichier {filename} : {e}')


# ── Validation générique ──────────────────────────────────────────────────

def validate_user_form(form_data, edit_mode=False, current_user_id=None):
    """
    Valide les champs d'un formulaire utilisateur côté serveur.
    Retourne une liste d'erreurs (vide si tout est valide).
    """
    from .models import User
    errors = []

    username  = form_data.get('username', '').strip()
    email     = form_data.get('email', '').strip()
    password  = form_data.get('password', '')
    firstname = form_data.get('first_name', '').strip()
    lastname  = form_data.get('last_name', '').strip()

    if not username or len(username) < 3:
        errors.append('Le nom d\'utilisateur doit contenir au moins 3 caractères.')
    elif len(username) > 64:
        errors.append('Le nom d\'utilisateur ne peut dépasser 64 caractères.')

    existing_username = User.query.filter_by(username=username).first()
    if existing_username and (not edit_mode or existing_username.id != current_user_id):
        errors.append(f'Le nom d\'utilisateur « {username} » est déjà utilisé.')

    if not email or '@' not in email:
        errors.append('L\'adresse e-mail est invalide.')
    existing_email = User.query.filter_by(email=email).first()
    if existing_email and (not edit_mode or existing_email.id != current_user_id):
        errors.append(f'L\'adresse e-mail « {email} » est déjà utilisée.')

    if not edit_mode and len(password) < 6:
        errors.append('Le mot de passe doit contenir au moins 6 caractères.')
    if edit_mode and password and len(password) < 6:
        errors.append('Le nouveau mot de passe doit contenir au moins 6 caractères.')

    if not firstname:
        errors.append('Le prénom est obligatoire.')
    if not lastname:
        errors.append('Le nom de famille est obligatoire.')

    return errors
