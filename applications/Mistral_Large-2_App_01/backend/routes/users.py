from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import current_user, login_required
from app import db
from models.user import User
from wtforms import StringField, PasswordField, SelectField, validators
from flask_wtf import FlaskForm
from flask import Blueprint

# Crée le Blueprint pour les routes des utilisateurs
users_bp = Blueprint('users', __name__, url_prefix='/users')

class UserForm(FlaskForm):
    username = StringField('Username', [validators.InputRequired(), validators.Length(min=4, max=80)])
    email = StringField('Email', [validators.InputRequired(), validators.Email()])
    password = PasswordField('Password', [validators.Length(min=6)])
    role = SelectField('Role', choices=[
        ('user', 'User'),
        ('technician', 'Technician'),
        ('admin', 'Admin')
    ])

@users_bp.route('/')
@login_required
def list_users():
    if current_user.role != 'admin':
        abort(403)
    users = User.query.all()
    return render_template('users/list.html', users=users, user=current_user)

@users_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_user():
    if current_user.role != 'admin':
        abort(403)

    form = UserForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user:
            flash('Username already exists.')
            return redirect(url_for('users.create_user'))

        user = User(
            username=form.username.data,
            email=form.email.data,
            role=form.role.data
        )
        if form.password.data:
            user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('User created successfully.')
        return redirect(url_for('users.list_users'))
    return render_template('users/edit.html', form=form, action='Create')

@users_bp.route('/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    if current_user.role != 'admin':
        abort(403)

    user = User.query.get_or_404(user_id)
    form = UserForm(obj=user)
    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        user.role = form.role.data
        if form.password.data:
            user.set_password(form.password.data)
        db.session.commit()
        flash('User updated successfully.')
        return redirect(url_for('users.list_users'))
    return render_template('users/edit.html', form=form, user=user, action='Edit')

@users_bp.route('/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        abort(403)

    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Cannot delete your own account.')
        return redirect(url_for('users.list_users'))

    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully.')
    return redirect(url_for('users.list_users'))
