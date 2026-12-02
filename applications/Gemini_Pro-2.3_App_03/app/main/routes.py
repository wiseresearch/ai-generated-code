from flask import render_template, request, flash, redirect, url_for
from app.main import main
from app.models import Room, Reservation
from app import db
from flask_login import login_required, current_user
from datetime import datetime

@main.route("/")
@main.route("/home")
def index():
    capacity = request.args.get('capacity', type=int)
    equipment = request.args.get('equipment', type=str)

    query = Room.query
    if capacity:
        query = query.filter(Room.capacity >= capacity)
    if equipment:
        query = query.filter(Room.equipment.ilike(f'%{equipment}%'))
        
    rooms = query.all()
    return render_template('main/index.html', rooms=rooms)

@main.route("/dashboard")
@login_required
def dashboard():
    reservations = Reservation.query.filter_by(user_id=current_user.id).order_by(Reservation.start_time.asc()).all()
    return render_template('main/dashboard.html', title='Mes Réservations', reservations=reservations)

@main.route("/book/<int:room_id>", methods=['GET', 'POST'])
@login_required
def book_room(room_id):
    room = Room.query.get_or_404(room_id)
    if request.method == 'POST':
        start_date_str = request.form.get('start_date')
        start_time_str = request.form.get('start_time')
        end_time_str = request.form.get('end_time')

        try:
            start_dt = datetime.strptime(f"{start_date_str} {start_time_str}", "%Y-%m-%d %H:%M")
            end_dt = datetime.strptime(f"{start_date_str} {end_time_str}", "%Y-%m-%d %H:%M")
        except ValueError:
            flash("Format de date ou d'heure invalide.", "danger")
            return redirect(url_for('main.book_room', room_id=room.id))

        if start_dt >= end_dt:
            flash("L'heure de fin doit être après l'heure de début.", "danger")
            return redirect(url_for('main.book_room', room_id=room.id))
            
        if start_dt < datetime.now():
            flash("Vous ne pouvez pas réserver dans le passé.", "danger")
            return redirect(url_for('main.book_room', room_id=room.id))

        # Validation de disponibilité en temps réel
        overlapping_reservations = Reservation.query.filter(
            Reservation.room_id == room.id,
            Reservation.start_time < end_dt,
            Reservation.end_time > start_dt
        ).first()

        if overlapping_reservations:
            flash("Désolé, cette salle est déjà réservée pour ce créneau.", "danger")
            return redirect(url_for('main.book_room', room_id=room.id))

        reservation = Reservation(start_time=start_dt, end_time=end_dt, user_id=current_user.id, room_id=room.id)
        db.session.add(reservation)
        db.session.commit()
        flash("Réservation confirmée avec succès !", "success")
        return redirect(url_for('main.dashboard'))

    return render_template('main/book.html', title='Réserver une salle', room=room)

@main.route("/reservation/<int:reservation_id>/delete", methods=['POST'])
@login_required
def delete_reservation(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    if reservation.author != current_user and not current_user.is_admin:
        flash("Vous n'avez pas l'autorisation d'annuler cette réservation.", "danger")
        return redirect(url_for('main.dashboard'))
    
    db.session.delete(reservation)
    db.session.commit()
    flash("Votre réservation a été annulée.", "success")
    # Redirect admin to admin dashboard if they deleted it from there
    if current_user.is_admin and request.referrer and 'admin' in request.referrer:
        return redirect(url_for('admin.dashboard'))
    return redirect(url_for('main.dashboard'))