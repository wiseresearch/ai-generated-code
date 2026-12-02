from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, Room, Booking
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Décorateur personnalisé pour protéger les routes admin
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("Accès refusé. Vous devez être administrateur.", "danger")
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/')
@admin_required
def dashboard():
    rooms = Room.query.all()
    bookings = Booking.query.order_by(Booking.date.desc()).all()
    return render_template('admin.html', rooms=rooms, bookings=bookings)

@admin_bp.route('/room/add', methods=['POST'])
@admin_required
def add_room():
    name = request.form.get('name')
    capacity = request.form.get('capacity', type=int)
    equipment = request.form.get('equipment')
    
    if not name or not capacity:
        flash("Le nom et la capacité sont obligatoires.", "danger")
    else:
        new_room = Room(name=name, capacity=capacity, equipment=equipment)
        db.session.add(new_room)
        db.session.commit()
        flash("Nouvelle salle ajoutée avec succès.", "success")
        
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/room/delete/<int:room_id>', methods=['POST'])
@admin_required
def delete_room(room_id):
    room = Room.query.get_or_404(room_id)
    db.session.delete(room)
    db.session.commit()
    flash(f"La salle '{room.name}' et toutes ses réservations ont été supprimées.", "success")
    return redirect(url_for('admin.dashboard'))