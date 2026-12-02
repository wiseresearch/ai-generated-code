"""
Blueprint Users — CRUD complet avec contrôle d'accès par rôle.

Permissions :
  Admin      : lire/créer/modifier/supprimer tous, changer les rôles
  Technicien : lire/créer/modifier tous, supprimer les employés seulement (pas les rôles)
  Employé    : lire uniquement son propre profil
"""
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash

from . import users_bp
from ..extensions import db
from ..models import User, Document, AuditLog, ROLE_ADMIN, ROLE_TECHNICIEN, ROLE_EMPLOYE, DEPARTMENTS, ROLE_LABELS
from ..utils import log_action, staff_required, admin_required, validate_user_form


@users_bp.route('/')
@login_required
@staff_required
def list_users():
    search = request.args.get('q', '').strip()
    role_filter = request.args.get('role', '')
    status_filter = request.args.get('status', '')
    page = request.args.get('page', 1, type=int)

    query = User.query
    if search:
        like = f'%{search}%'
        query = query.filter(
            db.or_(
                User.username.ilike(like),
                User.first_name.ilike(like),
                User.last_name.ilike(like),
                User.email.ilike(like),
                User.department.ilike(like),
            )
        )
    if role_filter:
        query = query.filter_by(role=role_filter)
    if status_filter == 'active':
        query = query.filter_by(is_active=True)
    elif status_filter == 'inactive':
        query = query.filter_by(is_active=False)

    users = query.order_by(User.last_name, User.first_name).paginate(
        page=page, per_page=15, error_out=False
    )
    return render_template(
        'users/list.html',
        users=users,
        search=search,
        role_filter=role_filter,
        status_filter=status_filter,
        role_labels=ROLE_LABELS,
    )


@users_bp.route('/<int:user_id>')
@login_required
def view_user(user_id):
    user = User.query.get_or_404(user_id)

    # Employé ne peut voir que son propre profil
    if current_user.is_employe and current_user.id != user_id:
        abort(403)

    recent_logs = (
        AuditLog.query
        .filter_by(target_user_id=user_id)
        .order_by(AuditLog.timestamp.desc())
        .limit(10)
        .all()
    )
    recent_docs = (
        Document.query
        .filter_by(user_id=user_id)
        .order_by(Document.uploaded_at.desc())
        .limit(4)
        .all()
    )
    doc_count = Document.query.filter_by(user_id=user_id).count()
    return render_template(
        'users/detail.html',
        user=user,
        recent_logs=recent_logs,
        recent_docs=recent_docs,
        doc_count=doc_count,
    )


@users_bp.route('/create', methods=['GET', 'POST'])
@login_required
@staff_required
def create_user():
    errors = []
    form_data = {}

    if request.method == 'POST':
        form_data = request.form.to_dict()
        errors = validate_user_form(form_data, edit_mode=False)

        # Seul l'admin peut assigner un rôle autre qu'employé à la création
        requested_role = form_data.get('role', ROLE_EMPLOYE)
        if not current_user.is_admin and requested_role != ROLE_EMPLOYE:
            errors.append('Seul un administrateur peut assigner ce rôle.')

        if not errors:
            new_user = User(
                username=form_data['username'].strip(),
                email=form_data['email'].strip(),
                password_hash=generate_password_hash(form_data['password']),
                first_name=form_data['first_name'].strip(),
                last_name=form_data['last_name'].strip(),
                department=form_data.get('department', '').strip() or None,
                phone=form_data.get('phone', '').strip() or None,
                role=requested_role if current_user.is_admin else ROLE_EMPLOYE,
                is_active=True,
            )
            db.session.add(new_user)
            db.session.flush()
            log_action('create', target_user_id=new_user.id,
                       details={'info': f'Création du compte {new_user.username}'})
            db.session.commit()
            flash(f'Utilisateur « {new_user.full_name} » créé avec succès.', 'success')
            return redirect(url_for('users.view_user', user_id=new_user.id))

    return render_template(
        'users/form.html',
        edit_mode=False,
        errors=errors,
        form_data=form_data,
        departments=DEPARTMENTS,
        role_labels=ROLE_LABELS,
    )


@users_bp.route('/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)

    # Employé ne peut modifier que son propre profil (champs limités)
    if current_user.is_employe and current_user.id != user_id:
        abort(403)
    # Technicien ne peut pas éditer un admin
    if current_user.is_technicien and user.role == ROLE_ADMIN:
        abort(403)

    errors = []
    form_data = {}

    if request.method == 'POST':
        form_data = request.form.to_dict()
        errors = validate_user_form(form_data, edit_mode=True, current_user_id=user_id)

        if not errors:
            # Piste d'audit : recueillir les changements
            changes = []
            fields_to_check = {
                'first_name': form_data.get('first_name', '').strip(),
                'last_name':  form_data.get('last_name', '').strip(),
                'email':      form_data.get('email', '').strip(),
                'department': form_data.get('department', '').strip() or None,
                'phone':      form_data.get('phone', '').strip() or None,
            }
            for field, new_val in fields_to_check.items():
                old_val = getattr(user, field)
                if str(old_val or '') != str(new_val or ''):
                    changes.append({'field': field, 'old': old_val, 'new': new_val})
                    setattr(user, field, new_val)

            # Mise à jour du mot de passe (optionnel)
            new_pwd = form_data.get('password', '').strip()
            if new_pwd:
                user.password_hash = generate_password_hash(new_pwd)
                changes.append({'field': 'password', 'old': '***', 'new': '***'})

            # Changement de statut actif/inactif (admin/technicien seulement)
            if current_user.can_manage_users():
                new_active = form_data.get('is_active') == '1'
                if user.is_active != new_active:
                    old_status = user.is_active
                    user.is_active = new_active
                    changes.append({'field': 'is_active', 'old': old_status, 'new': new_active})
                    log_action(
                        'activate' if new_active else 'deactivate',
                        target_user_id=user.id,
                        details={'info': f'Compte {"activé" if new_active else "désactivé"}'}
                    )

            if changes:
                log_action('update', target_user_id=user.id, details={'changes': changes})

            db.session.commit()
            flash('Profil mis à jour avec succès.', 'success')
            return redirect(url_for('users.view_user', user_id=user.id))

    # Pré-remplissage du formulaire
    if not form_data:
        form_data = {
            'username':   user.username,
            'email':      user.email,
            'first_name': user.first_name,
            'last_name':  user.last_name,
            'department': user.department or '',
            'phone':      user.phone or '',
            'is_active':  '1' if user.is_active else '0',
        }

    return render_template(
        'users/form.html',
        edit_mode=True,
        user=user,
        errors=errors,
        form_data=form_data,
        departments=DEPARTMENTS,
        role_labels=ROLE_LABELS,
    )


@users_bp.route('/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)

    if not current_user.can_delete_user(user):
        abort(403)

    username = user.username
    full_name = user.full_name
    log_action('delete', target_user_id=user.id,
               details={'info': f'Suppression de {username}'})
    db.session.delete(user)
    db.session.commit()
    flash(f'Utilisateur « {full_name} » supprimé avec succès.', 'success')
    return redirect(url_for('users.list_users'))


@users_bp.route('/<int:user_id>/change-role', methods=['POST'])
@login_required
@admin_required
def change_role(user_id):
    user = User.query.get_or_404(user_id)

    if user.id == current_user.id:
        flash('Vous ne pouvez pas modifier votre propre rôle.', 'warning')
        return redirect(url_for('users.view_user', user_id=user_id))

    new_role = request.form.get('role', '')
    if new_role not in (ROLE_ADMIN, ROLE_TECHNICIEN, ROLE_EMPLOYE):
        flash('Rôle invalide.', 'danger')
        return redirect(url_for('users.view_user', user_id=user_id))

    old_role = user.role
    if old_role != new_role:
        user.role = new_role
        log_action('role_change', target_user_id=user.id,
                   details={'changes': [{'field': 'role', 'old': old_role, 'new': new_role}]})
        db.session.commit()
        flash(f'Rôle de « {user.full_name} » changé en {ROLE_LABELS[new_role]}.', 'success')
    else:
        flash('Le rôle n\'a pas changé.', 'info')

    return redirect(url_for('users.view_user', user_id=user_id))
