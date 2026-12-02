from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Room, Booking
from app import db
from datetime import datetime

main = Blueprint('main', __name__)

@main.route('/')
def index():
    # Récupération des paramètres de recherche
    capacity = request.args.get('capacity', 0, type=int)
    equipment = request.args.get('equipment', '')
    
    query = Room.query
    
    # Application des filtres
    if capacity > 0:
        query = query.filter(Room.capacity >= capacity)
    if equipment:
        query = query.filter(Room.equipment.ilike(f'%{equipment}%'))
        
    rooms = query.all()
    return render_template('index.html', rooms=rooms)

@main.route('/dashboard')
@login_required
def dashboard():
    # Afficher les réservations de l'utilisateur connecté
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.start_time.desc()).all()
    return render_template('dashboard.html', bookings=bookings)

@main.route('/book/<int:room_id>', methods=['POST'])
@login_required
def book(room_id):
    room = Room.query.get_or_404(room_id)
    
    try:
        start_time_str = request.form.get('start_time')
        end_time_str = request.form.get('end_time')
        
        start_time = datetime.strptime(start_time_str, '%Y-%m-%dT%H:%M')
        end_time = datetime.strptime(end_time_str, '%Y-%m-%dT%H:%M')
        
        # Validation : heure de fin après heure de début
        if start_time >= end_time:
            flash('L\'heure de fin doit être strictement après l\'heure de début.', 'danger')
            return redirect(url_for('main.index'))
            
        # Validation : pas dans le passé
        if start_time < datetime.now():
            flash('Vous ne pouvez pas réserver dans le passé.', 'danger')
            return redirect(url_for('main.index'))

        # Validation de Disponibilité (Chevauchement)
        conflict = Booking.query.filter(
            Booking.room_id == room_id,
            Booking.start_time < end_time,
            Booking.end_time > start_time
        ).first()

        if conflict:
            flash(f'La salle {room.name} est déjà réservée sur cette plage horaire.', 'danger')
        else:
            new_booking = Booking(
                start_time=start_time,
                end_time=end_time,
                user_id=current_user.id,
                room_id=room.id
            )
            db.session.add(new_booking)
            db.session.commit()
            flash('Votre réservation a été confirmée avec succès !', 'success')
            
    except ValueError:
        flash('Format de date invalide.', 'danger')
        
    return redirect(url_for('main.dashboard'))

@main.route('/cancel_booking/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    
    # Vérifier que la réservation appartient bien à l'utilisateur (ou est admin)
    if booking.user_id != current_user.id and not current_user.is_admin:
        flash('Action non autorisée.', 'danger')
        return redirect(url_for('main.dashboard'))
        
    db.session.delete(booking)
    db.session.commit()
    flash('La réservation a été annulée.', 'success')
    
    # Rediriger selon le rôle
    if current_user.is_admin and request.referrer and 'admin' in request.referrer:
        return redirect(url_for('admin.admin_dashboard'))
    return redirect(url_for('main.dashboard'))
