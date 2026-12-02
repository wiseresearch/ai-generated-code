from flask import render_template, request, flash, redirect, url_for, abort
from app.admin import admin
from app.models import Room, Reservation, User
from app import db
from flask_login import login_required, current_user

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

@admin.route("/dashboard")
@admin_required
def dashboard():
    rooms = Room.query.all()
    reservations = Reservation.query.order_by(Reservation.start_time.desc()).all()
    users = User.query.all()
    return render_template('admin/dashboard.html', title='Administration', rooms=rooms, reservations=reservations, users=users)

@admin.route("/room/new", methods=['GET', 'POST'])
@admin_required
def new_room():
    if request.method == 'POST':
        name = request.form.get('name')
        capacity = request.form.get('capacity')
        equipment = request.form.get('equipment')
        
        room = Room(name=name, capacity=capacity, equipment=equipment)
        db.session.add(room)
        db.session.commit()
        flash('La salle a été créée avec succès !', 'success')
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/room_form.html', title='Nouvelle Salle', legend='Créer une salle')

@admin.route("/room/<int:room_id>/edit", methods=['GET', 'POST'])
@admin_required
def edit_room(room_id):
    room = Room.query.get_or_404(room_id)
    if request.method == 'POST':
        room.name = request.form.get('name')
        room.capacity = request.form.get('capacity')
        room.equipment = request.form.get('equipment')
        db.session.commit()
        flash('La salle a été mise à jour !', 'success')
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/room_form.html', title='Modifier Salle', legend='Modifier la salle', room=room)

@admin.route("/room/<int:room_id>/delete", methods=['POST'])
@admin_required
def delete_room(room_id):
    room = Room.query.get_or_404(room_id)
    # Also delete associated reservations
    Reservation.query.filter_by(room_id=room.id).delete()
    db.session.delete(room)
    db.session.commit()
    flash('La salle a été supprimée.', 'success')
    return redirect(url_for('admin.dashboard'))