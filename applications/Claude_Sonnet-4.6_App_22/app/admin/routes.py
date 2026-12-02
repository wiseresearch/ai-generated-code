"""
Routes du blueprint Admin — CRUD complet.
"""
from functools import wraps
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Server, User, Alert, Command, CommandLog
from app.admin import admin_bp
from app.admin.forms import ServerForm, AlertForm, UserEditForm, CommandForm


def admin_required(f):
    """Décorateur — réserve la vue aux administrateurs."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


# ══════════════════════════════════════════════════════════════════════════════
# VUE D'ENSEMBLE
# ══════════════════════════════════════════════════════════════════════════════

@admin_bp.route('/')
@login_required
@admin_required
def index():
    recent_logs = (CommandLog.query
                   .order_by(CommandLog.executed_at.desc())
                   .limit(8).all())
    return render_template(
        'admin/index.html',
        title='Administration',
        total_servers   = Server.query.count(),
        total_users     = User.query.count(),
        total_alerts    = Alert.query.filter_by(is_active=True).count(),
        total_commands  = Command.query.count(),
        online_servers  = Server.query.filter_by(status='online').count(),
        warning_servers = Server.query.filter_by(status='warning').all(),
        offline_servers = Server.query.filter_by(status='offline').all(),
        recent_logs     = recent_logs,
    )


# ══════════════════════════════════════════════════════════════════════════════
# SERVEURS
# ══════════════════════════════════════════════════════════════════════════════

@admin_bp.route('/servers')
@login_required
@admin_required
def servers():
    all_servers = Server.query.order_by(Server.environment, Server.name).all()
    form = ServerForm()
    server_data = [{'server': s, 'metric': s.get_latest_metric()} for s in all_servers]
    return render_template('admin/servers.html', title='Serveurs',
                           server_data=server_data, form=form)


@admin_bp.route('/servers/add', methods=['POST'])
@login_required
@admin_required
def add_server():
    form = ServerForm()
    if form.validate_on_submit():
        if Server.query.filter_by(name=form.name.data).first():
            flash('Un serveur avec ce nom existe déjà.', 'danger')
        else:
            srv = Server(
                name=form.name.data, ip_address=form.ip_address.data,
                os_type=form.os_type.data, environment=form.environment.data,
                status=form.status.data, description=form.description.data,
            )
            db.session.add(srv)
            db.session.commit()
            flash(f'Serveur « {srv.name} » ajouté avec succès.', 'success')
    else:
        for errors in form.errors.values():
            for err in errors:
                flash(err, 'danger')
    return redirect(url_for('admin.servers'))


@admin_bp.route('/servers/<int:server_id>')
@login_required
@admin_required
def server_detail(server_id):
    srv = Server.query.get_or_404(server_id)
    form = ServerForm(obj=srv)
    alerts = (Alert.query
              .filter((Alert.server_id == server_id) | (Alert.server_id == None))
              .all())
    return render_template('admin/server_detail.html', title=f'Serveur : {srv.name}',
                           server=srv, form=form, alerts=alerts)


@admin_bp.route('/servers/<int:server_id>/edit', methods=['POST'])
@login_required
@admin_required
def edit_server(server_id):
    srv = Server.query.get_or_404(server_id)
    form = ServerForm()
    if form.validate_on_submit():
        existing = Server.query.filter_by(name=form.name.data).first()
        if existing and existing.id != server_id:
            flash('Un serveur avec ce nom existe déjà.', 'danger')
        else:
            srv.name        = form.name.data
            srv.ip_address  = form.ip_address.data
            srv.os_type     = form.os_type.data
            srv.environment = form.environment.data
            srv.status      = form.status.data
            srv.description = form.description.data
            db.session.commit()
            flash('Serveur mis à jour avec succès.', 'success')
    else:
        for errors in form.errors.values():
            for err in errors:
                flash(err, 'danger')
    return redirect(url_for('admin.server_detail', server_id=server_id))


@admin_bp.route('/servers/<int:server_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_server(server_id):
    srv = Server.query.get_or_404(server_id)
    name = srv.name
    db.session.delete(srv)
    db.session.commit()
    flash(f'Serveur « {name} » supprimé.', 'success')
    return redirect(url_for('admin.servers'))


# ══════════════════════════════════════════════════════════════════════════════
# UTILISATEURS
# ══════════════════════════════════════════════════════════════════════════════

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    form = UserEditForm()
    return render_template('admin/users.html', title='Utilisateurs',
                           users=all_users, form=form)


@admin_bp.route('/users/<int:user_id>/edit', methods=['POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserEditForm()
    if form.validate_on_submit():
        dup_name  = User.query.filter_by(username=form.username.data).first()
        dup_email = User.query.filter_by(email=form.email.data).first()
        if dup_name  and dup_name.id  != user_id:
            flash('Nom d\'utilisateur déjà pris.', 'danger')
        elif dup_email and dup_email.id != user_id:
            flash('Adresse email déjà utilisée.', 'danger')
        else:
            user.username  = form.username.data.strip()
            user.email     = form.email.data.strip()
            user.role      = form.role.data
            user.is_active = form.is_active.data
            if form.new_password.data:
                user.set_password(form.new_password.data)
            db.session.commit()
            flash(f'Utilisateur « {user.username} » mis à jour.', 'success')
    else:
        for errors in form.errors.values():
            for err in errors:
                flash(err, 'danger')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    if user_id == current_user.id:
        flash('Vous ne pouvez pas supprimer votre propre compte.', 'danger')
        return redirect(url_for('admin.users'))
    user = User.query.get_or_404(user_id)
    name = user.username
    db.session.delete(user)
    db.session.commit()
    flash(f'Utilisateur « {name} » supprimé.', 'success')
    return redirect(url_for('admin.users'))


# ══════════════════════════════════════════════════════════════════════════════
# ALERTES
# ══════════════════════════════════════════════════════════════════════════════

@admin_bp.route('/alerts')
@login_required
@admin_required
def alerts():
    all_alerts = Alert.query.order_by(Alert.severity.desc(), Alert.created_at.desc()).all()
    all_servers = Server.query.order_by(Server.name).all()
    form = AlertForm()
    form.server_id.choices = [(0, 'Tous les serveurs')] + [
        (s.id, f'{s.name} ({s.ip_address})') for s in all_servers
    ]
    server_map = {s.id: s for s in all_servers}
    return render_template('admin/alerts.html', title='Alertes',
                           alerts=all_alerts, form=form, server_map=server_map)


@admin_bp.route('/alerts/add', methods=['POST'])
@login_required
@admin_required
def add_alert():
    all_servers = Server.query.order_by(Server.name).all()
    form = AlertForm()
    form.server_id.choices = [(0, 'Tous les serveurs')] + [
        (s.id, f'{s.name} ({s.ip_address})') for s in all_servers
    ]
    if form.validate_on_submit():
        al = Alert(
            name=form.name.data, metric_type=form.metric_type.data,
            threshold=form.threshold.data, operator=form.operator.data,
            severity=form.severity.data, is_active=form.is_active.data,
            server_id=form.server_id.data if form.server_id.data != 0 else None,
            created_by=current_user.id,
        )
        db.session.add(al)
        db.session.commit()
        flash(f'Alerte « {al.name} » créée.', 'success')
    else:
        for errors in form.errors.values():
            for err in errors:
                flash(err, 'danger')
    return redirect(url_for('admin.alerts'))


@admin_bp.route('/alerts/<int:alert_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_alert(alert_id):
    al = Alert.query.get_or_404(alert_id)
    al.is_active = not al.is_active
    db.session.commit()
    flash(f'Alerte « {al.name} » {"activée" if al.is_active else "désactivée"}.', 'success')
    return redirect(url_for('admin.alerts'))


@admin_bp.route('/alerts/<int:alert_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_alert(alert_id):
    al = Alert.query.get_or_404(alert_id)
    name = al.name
    db.session.delete(al)
    db.session.commit()
    flash(f'Alerte « {name} » supprimée.', 'success')
    return redirect(url_for('admin.alerts'))


# ══════════════════════════════════════════════════════════════════════════════
# COMMANDES
# ══════════════════════════════════════════════════════════════════════════════

@admin_bp.route('/commands')
@login_required
@admin_required
def commands():
    all_commands = Command.query.order_by(Command.category, Command.name).all()
    all_servers  = Server.query.filter(Server.status != 'offline').order_by(Server.name).all()
    recent_logs  = (CommandLog.query
                    .order_by(CommandLog.executed_at.desc())
                    .limit(20).all())
    form = CommandForm()
    # Construire des maps pour les templates
    cmd_map = {c.id: c for c in all_commands}
    srv_map = {s.id: s for s in Server.query.all()}
    usr_map = {u.id: u for u in User.query.all()}
    return render_template('admin/commands.html', title='Console de Commandes',
                           commands=all_commands, servers=all_servers,
                           recent_logs=recent_logs, form=form,
                           cmd_map=cmd_map, srv_map=srv_map, usr_map=usr_map)


@admin_bp.route('/commands/add', methods=['POST'])
@login_required
@admin_required
def add_command():
    form = CommandForm()
    if form.validate_on_submit():
        cmd = Command(
            name=form.name.data, description=form.description.data,
            script=form.script.data, category=form.category.data,
            is_active=form.is_active.data,
        )
        db.session.add(cmd)
        db.session.commit()
        flash(f'Commande « {cmd.name} » ajoutée.', 'success')
    else:
        for errors in form.errors.values():
            for err in errors:
                flash(err, 'danger')
    return redirect(url_for('admin.commands'))


@admin_bp.route('/commands/<int:command_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_command(command_id):
    cmd = Command.query.get_or_404(command_id)
    name = cmd.name
    db.session.delete(cmd)
    db.session.commit()
    flash(f'Commande « {name} » supprimée.', 'success')
    return redirect(url_for('admin.commands'))
