from functools import wraps
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.models import Room, Reservation, User
from app.admin import admin


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin.route("/")
@login_required
@admin_required
def dashboard():
    total_rooms = Room.query.count()
    active_rooms = Room.query.filter_by(is_active=True).count()
    total_users = User.query.count()
    total_reservations = Reservation.query.count()
    confirmed = Reservation.query.filter_by(status="confirmed").count()

    recent_reservations = (
        Reservation.query.order_by(Reservation.created_at.desc()).limit(10).all()
    )

    return render_template(
        "admin/dashboard.html",
        total_rooms=total_rooms,
        active_rooms=active_rooms,
        total_users=total_users,
        total_reservations=total_reservations,
        confirmed=confirmed,
        recent_reservations=recent_reservations,
    )


@admin.route("/rooms")
@login_required
@admin_required
def rooms():
    all_rooms = Room.query.order_by(Room.name).all()
    return render_template("admin/rooms.html", rooms=all_rooms)


@admin.route("/rooms/new", methods=["GET", "POST"])
@login_required
@admin_required
def room_new():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        capacity = request.form.get("capacity", "").strip()
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        equipment = request.form.get("equipment", "").strip()
        is_active = request.form.get("is_active") == "on"

        errors = []
        if not name or len(name) < 2:
            errors.append("Le nom de la salle est obligatoire (min 2 caractères).")
        if not capacity or not capacity.isdigit() or int(capacity) < 1:
            errors.append("La capacité doit être un entier positif.")
        if not location:
            errors.append("La localisation est obligatoire.")
        if Room.query.filter_by(name=name).first():
            errors.append("Une salle avec ce nom existe déjà.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("admin/room_form.html", room=None, form_data=request.form)

        room = Room(
            name=name,
            capacity=int(capacity),
            location=location,
            description=description,
            equipment=equipment,
            is_active=is_active,
        )
        db.session.add(room)
        db.session.commit()
        flash(f"Salle « {name} » créée avec succès !", "success")
        return redirect(url_for("admin.rooms"))

    return render_template("admin/room_form.html", room=None, form_data={})


@admin.route("/rooms/<int:room_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def room_edit(room_id):
    room = Room.query.get_or_404(room_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        capacity = request.form.get("capacity", "").strip()
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        equipment = request.form.get("equipment", "").strip()
        is_active = request.form.get("is_active") == "on"

        errors = []
        if not name or len(name) < 2:
            errors.append("Le nom de la salle est obligatoire (min 2 caractères).")
        if not capacity or not capacity.isdigit() or int(capacity) < 1:
            errors.append("La capacité doit être un entier positif.")
        if not location:
            errors.append("La localisation est obligatoire.")
        existing = Room.query.filter_by(name=name).first()
        if existing and existing.id != room.id:
            errors.append("Une salle avec ce nom existe déjà.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("admin/room_form.html", room=room, form_data=request.form)

        room.name = name
        room.capacity = int(capacity)
        room.location = location
        room.description = description
        room.equipment = equipment
        room.is_active = is_active
        db.session.commit()

        flash(f"Salle « {name} » mise à jour.", "success")
        return redirect(url_for("admin.rooms"))

    return render_template("admin/room_form.html", room=room, form_data={})


@admin.route("/rooms/<int:room_id>/delete", methods=["POST"])
@login_required
@admin_required
def room_delete(room_id):
    room = Room.query.get_or_404(room_id)
    name = room.name
    db.session.delete(room)
    db.session.commit()
    flash(f"Salle « {name} » supprimée.", "warning")
    return redirect(url_for("admin.rooms"))


@admin.route("/reservations")
@login_required
@admin_required
def reservations():
    status_filter = request.args.get("status", "all")
    query = Reservation.query

    if status_filter == "confirmed":
        query = query.filter_by(status="confirmed")
    elif status_filter == "cancelled":
        query = query.filter_by(status="cancelled")

    all_reservations = query.order_by(Reservation.start_datetime.desc()).all()
    return render_template(
        "admin/reservations.html",
        reservations=all_reservations,
        status_filter=status_filter,
    )


@admin.route("/reservations/<int:reservation_id>/cancel", methods=["POST"])
@login_required
@admin_required
def reservation_cancel(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    reservation.status = Reservation.STATUS_CANCELLED
    db.session.commit()
    flash(f"Réservation « {reservation.title} » annulée par l'administrateur.", "warning")
    return redirect(url_for("admin.reservations"))


@admin.route("/users")
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.username).all()
    return render_template("admin/users.html", users=all_users)


@admin.route("/users/<int:user_id>/toggle-admin", methods=["POST"])
@login_required
@admin_required
def toggle_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("Vous ne pouvez pas modifier votre propre rôle.", "danger")
    else:
        user.is_admin = not user.is_admin
        db.session.commit()
        role = "administrateur" if user.is_admin else "utilisateur"
        flash(f"{user.username} est maintenant {role}.", "success")
    return redirect(url_for("admin.users"))
