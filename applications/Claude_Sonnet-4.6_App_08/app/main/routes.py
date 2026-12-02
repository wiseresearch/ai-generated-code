from flask import render_template, request
from flask_login import login_required, current_user
from app.models import Room
from app.main import main


@main.route("/")
def index():
    rooms = Room.query.filter_by(is_active=True).order_by(Room.capacity).all()
    return render_template("main/index.html", rooms=rooms)


@main.route("/dashboard")
@login_required
def dashboard():
    from app.models import Reservation
    from datetime import datetime

    upcoming = (
        Reservation.query.filter_by(user_id=current_user.id, status="confirmed")
        .filter(Reservation.start_datetime >= datetime.utcnow())
        .order_by(Reservation.start_datetime)
        .limit(5)
        .all()
    )
    total = Reservation.query.filter_by(user_id=current_user.id).count()
    active = Reservation.query.filter_by(
        user_id=current_user.id, status="confirmed"
    ).count()

    return render_template(
        "main/dashboard.html",
        upcoming=upcoming,
        total=total,
        active=active,
    )


@main.route("/rooms")
def rooms():
    query = Room.query.filter_by(is_active=True)

    capacity = request.args.get("capacity", "").strip()
    equipment = request.args.get("equipment", "").strip().lower()
    search = request.args.get("search", "").strip().lower()

    if capacity:
        try:
            cap = int(capacity)
            query = query.filter(Room.capacity >= cap)
        except ValueError:
            pass

    if equipment:
        query = query.filter(Room.equipment.ilike(f"%{equipment}%"))

    if search:
        query = query.filter(
            (Room.name.ilike(f"%{search}%"))
            | (Room.location.ilike(f"%{search}%"))
            | (Room.description.ilike(f"%{search}%"))
        )

    rooms_list = query.order_by(Room.capacity).all()

    all_equipments = set()
    for room in Room.query.filter_by(is_active=True).all():
        for eq in room.equipment_list:
            all_equipments.add(eq)

    return render_template(
        "main/rooms.html",
        rooms=rooms_list,
        all_equipments=sorted(all_equipments),
        filters={"capacity": capacity, "equipment": equipment, "search": search},
    )
