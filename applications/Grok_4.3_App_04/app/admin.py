from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Room, Booking, User
from app import db
from functools import wraps

admin = Blueprint('admin', __name__, url_prefix='/admin')

# Décorateur pour restreindre l'accès aux admins
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Accès refusé. Cette page est réservée aux administrateurs.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@admin.route('/')
@login_required
@admin_required
def admin_dashboard():
    rooms = Room.query.all()
    bookings = Booking.query.order_by(Booking.start_time.desc()).all()
    users = User.query.all()
    return render_template('admin.html', rooms=rooms, bookings=bookings, users=users)

@admin.route('/room/add', methods=['POST'])
@login_required
@admin_required
def add_room():
    name = request.form.get('name')
    capacity = request.form.get('capacity', type=int)
    equipment = request.form.get('equipment')
    description = request.form.get('description')
    
    if name and capacity:
        room = Room(name=name, capacity=capacity, equipment=equipment, description=description)
        db.session.add(room)
        db.session.commit()
        flash('Salle ajoutée avec succès.', 'success')
    else:
        flash('Veuillez remplir les champs obligatoires.', 'danger')
        
    return redirect(url_for('admin.admin_dashboard'))

@admin.route('/room/delete/<int:room_id>', methods=['POST'])
@login_required
@admin_required
def delete_room(room_id):
    room = Room.query.get_or_404(room_id)
    db.session.delete(room)
    db.session.commit()
    flash(f'La salle {room.name} a été supprimée.', 'success')
    return redirect(url_for('admin.admin_dashboard'))
