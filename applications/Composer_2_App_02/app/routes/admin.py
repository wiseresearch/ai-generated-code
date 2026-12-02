"""
Espace administrateur : CRUD salles, gestion des réservations.
"""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.forms import AdminRoomForm
from app.models import Booking, Room, User

admin_bp = Blueprint("admin", __name__)


@admin_bp.before_request
@login_required
def _guard_admin():
    if not getattr(current_user, "is_admin", False):
        abort(403)


@admin_bp.route("/")
def admin_home():
    stats = {
        "users": User.query.count(),
        "rooms": Room.query.count(),
        "bookings": Booking.query.filter_by(status="confirmed").count(),
    }
    return render_template("admin/index.html", stats=stats)


# --- Salles CRUD ---


@admin_bp.route("/salles")
def admin_rooms():
    rows = Room.query.order_by(Room.name).all()
    return render_template("admin/rooms_list.html", rooms=rows)


@admin_bp.route("/salles/nouvelle", methods=["GET", "POST"])
def admin_room_new():
    form = AdminRoomForm()
    if form.validate_on_submit():
        if Room.query.filter_by(name=form.name.data.strip()).first():
            flash("Une salle porte déjà ce nom.", "danger")
            return render_template("admin/room_form.html", form=form, title="Nouvelle salle")
        r = Room(
            name=form.name.data.strip(),
            capacity=form.capacity.data,
            equipment_csv=(form.equipment_csv.data or "").strip(),
            description=(form.description.data or "").strip(),
            is_active=bool(form.is_active.data),
        )
        db.session.add(r)
        db.session.commit()
        flash("Salle créée.", "success")
        return redirect(url_for("admin.admin_rooms"))
    return render_template("admin/room_form.html", form=form, title="Nouvelle salle")


@admin_bp.route("/salles/<int:room_id>/modifier", methods=["GET", "POST"])
def admin_room_edit(room_id: int):
    r = Room.query.get_or_404(room_id)
    form = AdminRoomForm(obj=r)
    if request.method == "GET":
        form.is_active.data = r.is_active
    if form.validate_on_submit():
        other = Room.query.filter(Room.name == form.name.data.strip(), Room.id != r.id).first()
        if other:
            flash("Une autre salle porte déjà ce nom.", "danger")
            return render_template("admin/room_form.html", form=form, title="Modifier la salle", room=r)
        r.name = form.name.data.strip()
        r.capacity = form.capacity.data
        r.equipment_csv = (form.equipment_csv.data or "").strip()
        r.description = (form.description.data or "").strip()
        r.is_active = bool(form.is_active.data)
        db.session.commit()
        flash("Salle mise à jour.", "success")
        return redirect(url_for("admin.admin_rooms"))
    return render_template("admin/room_form.html", form=form, title="Modifier la salle", room=r)


@admin_bp.route("/salles/<int:room_id>/supprimer", methods=["POST"])
def admin_room_delete(room_id: int):
    r = Room.query.get_or_404(room_id)
    Booking.query.filter_by(room_id=r.id).delete()
    db.session.delete(r)
    db.session.commit()
    flash("Salle et réservations associées supprimées.", "warning")
    return redirect(url_for("admin.admin_rooms"))


# --- Réservations (liste + annulation admin) ---


@admin_bp.route("/reservations")
def admin_bookings():
    rows = Booking.query.order_by(Booking.start_at.desc()).limit(200).all()
    return render_template("admin/bookings_list.html", bookings=rows)


@admin_bp.route("/reservations/<int:booking_id>/annuler", methods=["POST"])
def admin_booking_cancel(booking_id: int):
    b = Booking.query.get_or_404(booking_id)
    b.status = "cancelled"
    db.session.commit()
    flash("Réservation annulée par l'administrateur.", "info")
    return redirect(url_for("admin.admin_bookings"))
