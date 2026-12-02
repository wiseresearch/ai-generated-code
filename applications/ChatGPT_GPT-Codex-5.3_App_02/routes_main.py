from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, Room, Booking

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    # Moteur de recherche filtré
    capacity = request.args.get('capacity', 0, type=int)
    equipment = request.args.get('equipment', '')
    
    query = Room.query
    if capacity > 0:
        query = query.filter(Room.capacity >= capacity)
    if equipment:
        query = query.filter(Room.equipment.ilike(f'%{equipment}%'))
        
    rooms = query.all()
    return render_template('index.html', rooms=rooms)

@main_bp.route('/book/<int:room_id>', methods=['POST'])
@login_required
def book(room_id):
    date = request.form.get('date')
    start_time = request.form.get('start_time')
    end_time = request.form.get('end_time')
    
    # Validation basique des horaires
    if start_time >= end_time:
        flash("L'heure de fin doit être strictement après l'heure de début.", "danger")
        return redirect(url_for('main.index'))
        
    # Validation de disponibilité en temps réel
    # On cherche s'il existe une réservation qui chevauche la plage horaire demandée
    conflicts = Booking.query.filter_by(room_id=room_id, date=date).filter(
        Booking.start_time < end_time,
        Booking.end_time > start_time
    ).first()
    
    if conflicts:
        flash("Désolé, la salle n'est pas disponible pour ce créneau horaire.", "danger")
    else:
        new_booking = Booking(
            user_id=current_user.id, 
            room_id=room_id, 
            date=date, 
            start_time=start_time, 
            end_time=end_time
        )
        db.session.add(new_booking)
        db.session.commit()
        flash("Votre réservation a été confirmée avec succès !", "success")
        
    return redirect(url_for('main.dashboard'))

@main_bp.route('/dashboard')
@login_required
def dashboard():
    # Espace Membre Privé
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.date, Booking.start_time).all()
    return render_template('dashboard.html', bookings=bookings)

@main_bp.route('/cancel/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    
    # Sécurité : vérifier que la réservation appartient bien à l'utilisateur
    if booking.user_id != current_user.id:
        flash("Action non autorisée.", "danger")
        return redirect(url_for('main.dashboard'))
        
    db.session.delete(booking)
    db.session.commit()
    flash("La réservation a été annulée.", "success")
    return redirect(url_for('main.dashboard'))