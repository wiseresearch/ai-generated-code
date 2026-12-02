from flask import render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import current_user, login_required
from app import db
from models.ticket import Ticket
from models.comment import Comment
from models.user import User
from wtforms import StringField, TextAreaField, SelectField, validators
from flask_wtf import FlaskForm
from flask import Blueprint

# Crée le Blueprint pour les routes des tickets
tickets_bp = Blueprint('tickets', __name__, url_prefix='/tickets')

class TicketForm(FlaskForm):
    title = StringField('Title', [validators.InputRequired(), validators.Length(max=100)])
    description = TextAreaField('Description', [validators.InputRequired()])
    priority = SelectField('Priority', choices=[
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('élevée', 'Élevée'),
        ('critique', 'Critique')
    ], default='faible')

@tickets_bp.route('/')
@login_required
def list_tickets():
    if current_user.role == 'admin':
        tickets = Ticket.query.all()
    elif current_user.role == 'technician':
        tickets = Ticket.query.filter_by(technician_id=current_user.id).all()
    else:
        tickets = Ticket.query.filter_by(user_id=current_user.id).all()
    return render_template('tickets/list.html', tickets=tickets, user=current_user)

@tickets_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_ticket():
    form = TicketForm()
    if form.validate_on_submit():
        ticket = Ticket(
            title=form.title.data,
            description=form.description.data,
            priority=form.priority.data,
            user_id=current_user.id
        )
        db.session.add(ticket)
        db.session.commit()
        flash('Ticket created successfully.')
        return redirect(url_for('tickets.list_tickets'))
    return render_template('tickets/create.html', form=form)

@tickets_bp.route('/<int:ticket_id>')
@login_required
def ticket_detail(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    if current_user.role != 'admin' and ticket.user_id != current_user.id and ticket.technician_id != current_user.id:
        abort(403)
    comments = Comment.query.filter_by(ticket_id=ticket_id).all()
    return render_template('tickets/detail.html', ticket=ticket, comments=comments, user=current_user)

@tickets_bp.route('/<int:ticket_id>/assign', methods=['POST'])
@login_required
def assign_ticket(ticket_id):
    if current_user.role != 'admin':
        abort(403)

    ticket = Ticket.query.get_or_404(ticket_id)
    technician_id = request.form.get('technician_id')
    ticket.technician_id = technician_id
    db.session.commit()
    flash('Ticket assigned successfully.')
    return redirect(url_for('tickets.ticket_detail', ticket_id=ticket_id))

@tickets_bp.route('/<int:ticket_id>/status', methods=['POST'])
@login_required
def update_status(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    if current_user.role != 'admin' and current_user.id != ticket.technician_id:
        abort(403)

    new_status = request.form.get('status')
    if new_status not in ['ouvert', 'en cours', 'résolu', 'fermé']:
        abort(400)

    ticket.status = new_status
    db.session.commit()
    flash('Ticket status updated.')
    return redirect(url_for('tickets.ticket_detail', ticket_id=ticket_id))

@tickets_bp.route('/<int:ticket_id>/comment', methods=['POST'])
@login_required
def add_comment(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    if current_user.role != 'admin' and current_user.id != ticket.user_id and current_user.id != ticket.technician_id:
        abort(403)

    content = request.form.get('content')
    if not content:
        abort(400)

    comment = Comment(
        content=content,
        user_id=current_user.id,
        ticket_id=ticket_id
    )
    db.session.add(comment)
    db.session.commit()
    flash('Comment added successfully.')
    return redirect(url_for('tickets.ticket_detail', ticket_id=ticket_id))

@tickets_bp.route('/<int:ticket_id>/delete', methods=['POST'])
@login_required
def delete_ticket(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    if current_user.role != 'admin' and current_user.id != ticket.user_id:
        abort(403)

    db.session.delete(ticket)
    db.session.commit()
    flash('Ticket deleted successfully.')
    return redirect(url_for('tickets.list_tickets'))
