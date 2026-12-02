"""
Réservations : création avec vérification de disponibilité, espace « Mes réservations »,
API JSON pour contrôle temps réel côté client.
"""
from datetime import datetime

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.forms import BookingEditForm, BookingForm
from app.models import Booking, Room
from app.services.availability import conflicting_booking, is_slot_available

booking_bp = Blueprint("booking", __name__)


def _parse_query_dt(value: str) -> datetime | None:
    value = (value or "").strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


@booking_bp.route("/api/check-availability", methods=["GET"])
def api_check_availability():
    """
    Vérifie en temps réel si un créneau est libre (appelé par le JS avant soumission).
    Paramètres : room_id, start_at, end_at (formats AAAA-MM-JJ HH:MM)
    """
    try:
        room_id = int(request.args.get("room_id", ""))
    except ValueError:
        return jsonify({"ok": False, "error": "room_id invalide"}), 400
    if db.session.get(Room, room_id) is None:
        return jsonify({"ok": False, "error": "Salle introuvable"}), 404
    start = _parse_query_dt(request.args.get("start_at", ""))
    end = _parse_query_dt(request.args.get("end_at", ""))
    if not start or not end:
        return jsonify({"ok": False, "error": "Dates invalides"}), 400
    if end <= start:
        return jsonify({"ok": False, "error": "La fin doit être après le début."}), 400
    exclude = request.args.get("exclude_booking_id")
    ex_id = int(exclude) if exclude and exclude.isdigit() else None
    free = is_slot_available(room_id, start, end, exclude_booking_id=ex_id)
    return jsonify({"ok": True, "available": free, "room_id": room_id})


@booking_bp.route("/nouvelle", methods=["GET", "POST"])
@login_required
def new_booking():
    form = BookingForm()
    rooms = Room.query.filter_by(is_active=True).order_by(Room.name).all()
    if not rooms:
        flash("Aucune salle active n'est disponible pour le moment. Contactez un administrateur.", "warning")
        return redirect(url_for("main.rooms"))
    form.room_id.choices = [(r.id, f"{r.name} (cap. {r.capacity})") for r in rooms]

    if request.method == "GET" and request.args.get("room_id"):
        try:
            form.room_id.data = int(request.args.get("room_id"))
        except (TypeError, ValueError):
            pass

    if form.validate_on_submit():
        room_id = form.room_id.data
        start = form._parsed_start  # type: ignore[attr-defined]
        end = form._parsed_end  # type: ignore[attr-defined]
        if not is_slot_available(room_id, start, end):
            c = conflicting_booking(room_id, start, end)
            flash(
                "Ce créneau n'est plus disponible pour cette salle. "
                f"Conflit avec la réservation #{c.id if c else '?'}.",
                "danger",
            )
            return render_template("booking_new.html", form=form)
        b = Booking(
            user_id=current_user.id,
            room_id=room_id,
            start_at=start,
            end_at=end,
            title=form.title.data.strip(),
            status="confirmed",
        )
        db.session.add(b)
        db.session.commit()
        flash("Réservation confirmée.", "success")
        return redirect(url_for("booking.my_bookings"))

    return render_template("booking_new.html", form=form)


@booking_bp.route("/mes-reservations")
@login_required
def my_bookings():
    rows = (
        Booking.query.filter_by(user_id=current_user.id)
        .order_by(Booking.start_at.desc())
        .all()
    )
    return render_template("my_bookings.html", bookings=rows)


@booking_bp.route("/mes-reservations/<int:booking_id>/modifier", methods=["GET", "POST"])
@login_required
def edit_my_booking(booking_id: int):
    b = Booking.query.get_or_404(booking_id)
    if b.user_id != current_user.id:
        flash("Accès refusé.", "danger")
        return redirect(url_for("booking.my_bookings"))
    if b.status != "confirmed":
        flash("Cette réservation ne peut plus être modifiée.", "warning")
        return redirect(url_for("booking.my_bookings"))

    form = BookingEditForm()
    form.booking_id.data = str(b.id)
    if request.method == "GET":
        form.title.data = b.title
        form.start_at.data = b.start_at.strftime("%Y-%m-%d %H:%M")
        form.end_at.data = b.end_at.strftime("%Y-%m-%d %H:%M")

    if form.validate_on_submit():
        if int(form.booking_id.data) != b.id:
            flash("Données incohérentes.", "danger")
            return redirect(url_for("booking.my_bookings"))
        start = form._parsed_start  # type: ignore[attr-defined]
        end = form._parsed_end  # type: ignore[attr-defined]
        if not is_slot_available(b.room_id, start, end, exclude_booking_id=b.id):
            flash("Le nouveau créneau entre en conflit avec une autre réservation.", "danger")
            return render_template("booking_edit.html", form=form, booking=b)
        b.title = form.title.data.strip()
        b.start_at = start
        b.end_at = end
        db.session.commit()
        flash("Réservation mise à jour.", "success")
        return redirect(url_for("booking.my_bookings"))

    return render_template("booking_edit.html", form=form, booking=b)


@booking_bp.route("/mes-reservations/<int:booking_id>/annuler", methods=["POST"])
@login_required
def cancel_my_booking(booking_id: int):
    b = Booking.query.get_or_404(booking_id)
    if b.user_id != current_user.id:
        flash("Accès refusé.", "danger")
        return redirect(url_for("booking.my_bookings"))
    b.status = "cancelled"
    db.session.commit()
    flash("Réservation annulée.", "info")
    return redirect(url_for("booking.my_bookings"))
