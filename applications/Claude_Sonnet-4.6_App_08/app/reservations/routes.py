from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import login_required, current_user
from app import db
from app.models import Reservation, Room
from app.reservations import reservations


def check_availability(room_id, start_dt, end_dt, exclude_id=None):
    """Return True if the time slot is free for the given room."""
    query = Reservation.query.filter(
        Reservation.room_id == room_id,
        Reservation.status == Reservation.STATUS_CONFIRMED,
        Reservation.start_datetime < end_dt,
        Reservation.end_datetime > start_dt,
    )
    if exclude_id:
        query = query.filter(Reservation.id != exclude_id)
    return query.first() is None


def parse_datetime(value):
    """Parse ISO-style datetime from HTML datetime-local input."""
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M")
    except (ValueError, TypeError):
        return None


@reservations.route("/api/check-availability")
@login_required
def api_check_availability():
    """Real-time availability check endpoint (JSON)."""
    room_id = request.args.get("room_id", type=int)
    start_str = request.args.get("start")
    end_str = request.args.get("end")
    exclude_id = request.args.get("exclude_id", type=int)

    if not (room_id and start_str and end_str):
        return jsonify({"available": False, "message": "Paramètres manquants."})

    start_dt = parse_datetime(start_str)
    end_dt = parse_datetime(end_str)

    if not start_dt or not end_dt:
        return jsonify({"available": False, "message": "Format de date invalide."})

    if end_dt <= start_dt:
        return jsonify({"available": False, "message": "L'heure de fin doit être après l'heure de début."})

    if start_dt < datetime.utcnow():
        return jsonify({"available": False, "message": "Impossible de réserver dans le passé."})

    available = check_availability(room_id, start_dt, end_dt, exclude_id)
    if available:
        return jsonify({"available": True, "message": "Créneau disponible !"})
    else:
        conflicts = Reservation.query.filter(
            Reservation.room_id == room_id,
            Reservation.status == Reservation.STATUS_CONFIRMED,
            Reservation.start_datetime < end_dt,
            Reservation.end_datetime > start_dt,
        ).all()
        conflict_info = [
            f"{r.start_datetime.strftime('%H:%M')} – {r.end_datetime.strftime('%H:%M')}"
            for r in conflicts
        ]
        return jsonify({
            "available": False,
            "message": f"Créneau non disponible. Conflit avec : {', '.join(conflict_info)}",
        })


@reservations.route("/")
@login_required
def my_reservations():
    status_filter = request.args.get("status", "all")
    query = Reservation.query.filter_by(user_id=current_user.id)

    if status_filter == "confirmed":
        query = query.filter_by(status=Reservation.STATUS_CONFIRMED)
    elif status_filter == "cancelled":
        query = query.filter_by(status=Reservation.STATUS_CANCELLED)

    my_list = query.order_by(Reservation.start_datetime.desc()).all()
    return render_template(
        "reservations/my_reservations.html",
        reservations=my_list,
        status_filter=status_filter,
    )


@reservations.route("/new", methods=["GET", "POST"])
@login_required
def create():
    rooms = Room.query.filter_by(is_active=True).order_by(Room.name).all()
    preselect_room = request.args.get("room_id", type=int)

    if request.method == "POST":
        room_id = request.form.get("room_id", type=int)
        title = request.form.get("title", "").strip()
        notes = request.form.get("notes", "").strip()
        start_str = request.form.get("start_datetime", "")
        end_str = request.form.get("end_datetime", "")

        errors = []
        if not room_id:
            errors.append("Veuillez sélectionner une salle.")
        if not title or len(title) < 3:
            errors.append("Le titre doit contenir au moins 3 caractères.")

        start_dt = parse_datetime(start_str)
        end_dt = parse_datetime(end_str)

        if not start_dt or not end_dt:
            errors.append("Dates invalides.")
        else:
            if start_dt < datetime.utcnow():
                errors.append("La réservation ne peut pas être dans le passé.")
            if end_dt <= start_dt:
                errors.append("L'heure de fin doit être après l'heure de début.")
            duration = (end_dt - start_dt).total_seconds() / 3600
            if duration < 0.5:
                errors.append("La durée minimale est de 30 minutes.")
            if duration > 12:
                errors.append("La durée maximale est de 12 heures.")

        room = Room.query.get(room_id) if room_id else None
        if not room:
            errors.append("Salle introuvable.")

        if not errors and room and start_dt and end_dt:
            if not check_availability(room_id, start_dt, end_dt):
                errors.append(
                    "Ce créneau est déjà réservé pour cette salle. Veuillez choisir un autre horaire."
                )

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template(
                "reservations/create.html",
                rooms=rooms,
                form_data=request.form,
            )

        reservation = Reservation(
            user_id=current_user.id,
            room_id=room_id,
            title=title,
            notes=notes,
            start_datetime=start_dt,
            end_datetime=end_dt,
            status=Reservation.STATUS_CONFIRMED,
        )
        db.session.add(reservation)
        db.session.commit()

        flash(f"Réservation « {title} » confirmée avec succès !", "success")
        return redirect(url_for("reservations.my_reservations"))

    return render_template(
        "reservations/create.html",
        rooms=rooms,
        form_data={},
        preselect_room=preselect_room,
    )


@reservations.route("/<int:reservation_id>/edit", methods=["GET", "POST"])
@login_required
def edit(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)

    if reservation.user_id != current_user.id and not current_user.is_admin:
        abort(403)

    if reservation.status == Reservation.STATUS_CANCELLED:
        flash("Impossible de modifier une réservation annulée.", "warning")
        return redirect(url_for("reservations.my_reservations"))

    rooms = Room.query.filter_by(is_active=True).order_by(Room.name).all()

    if request.method == "POST":
        room_id = request.form.get("room_id", type=int)
        title = request.form.get("title", "").strip()
        notes = request.form.get("notes", "").strip()
        start_str = request.form.get("start_datetime", "")
        end_str = request.form.get("end_datetime", "")

        errors = []
        if not room_id:
            errors.append("Veuillez sélectionner une salle.")
        if not title or len(title) < 3:
            errors.append("Le titre doit contenir au moins 3 caractères.")

        start_dt = parse_datetime(start_str)
        end_dt = parse_datetime(end_str)

        if not start_dt or not end_dt:
            errors.append("Dates invalides.")
        else:
            if end_dt <= start_dt:
                errors.append("L'heure de fin doit être après l'heure de début.")
            duration = (end_dt - start_dt).total_seconds() / 3600
            if duration < 0.5:
                errors.append("La durée minimale est de 30 minutes.")
            if duration > 12:
                errors.append("La durée maximale est de 12 heures.")

        room = Room.query.get(room_id) if room_id else None
        if not room:
            errors.append("Salle introuvable.")

        if not errors and room and start_dt and end_dt:
            if not check_availability(room_id, start_dt, end_dt, exclude_id=reservation_id):
                errors.append(
                    "Ce créneau est déjà réservé. Veuillez choisir un autre horaire."
                )

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template(
                "reservations/edit.html",
                reservation=reservation,
                rooms=rooms,
                form_data=request.form,
            )

        reservation.room_id = room_id
        reservation.title = title
        reservation.notes = notes
        reservation.start_datetime = start_dt
        reservation.end_datetime = end_dt
        db.session.commit()

        flash("Réservation mise à jour avec succès !", "success")
        return redirect(url_for("reservations.my_reservations"))

    return render_template(
        "reservations/edit.html",
        reservation=reservation,
        rooms=rooms,
        form_data={},
    )


@reservations.route("/<int:reservation_id>/cancel", methods=["POST"])
@login_required
def cancel(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)

    if reservation.user_id != current_user.id and not current_user.is_admin:
        abort(403)

    if reservation.status == Reservation.STATUS_CANCELLED:
        flash("Cette réservation est déjà annulée.", "warning")
    else:
        reservation.status = Reservation.STATUS_CANCELLED
        db.session.commit()
        flash(f"Réservation « {reservation.title} » annulée.", "info")

    return redirect(url_for("reservations.my_reservations"))
