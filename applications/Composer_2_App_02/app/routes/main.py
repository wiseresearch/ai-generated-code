"""
Routes publiques : accueil, catalogue des salles avec filtres, tableau de bord utilisateur.
"""
from datetime import datetime

from flask import Blueprint, render_template, request
from flask_login import current_user, login_required

from app.forms import RoomSearchForm
from app.models import Booking, Room

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/salles", methods=["GET", "POST"])
def rooms():
    """Liste des salles avec moteur de recherche (capacité, équipements, nom)."""
    form = RoomSearchForm(request.form)
    if request.method == "GET":
        form.process(formdata=request.args)

    q = Room.query.filter_by(is_active=True)

    name = (form.q.data or "").strip()
    if name:
        q = q.filter(Room.name.ilike(f"%{name}%"))

    if form.min_capacity.data:
        q = q.filter(Room.capacity >= int(form.min_capacity.data))

    equip_raw = (form.equipment.data or "").strip().lower()
    if equip_raw:
        tokens = [t.strip() for t in equip_raw.replace(";", ",").split(",") if t.strip()]
        rooms_all = q.order_by(Room.name).all()
        rooms_list = [r for r in rooms_all if r.equipment_matches(tokens)]
        return render_template("rooms.html", form=form, rooms=rooms_list)

    rooms_list = q.order_by(Room.name).all()
    return render_template("rooms.html", form=form, rooms=rooms_list)


@main_bp.route("/dashboard")
@login_required
def dashboard():
    """Espace personnel après connexion."""
    now = datetime.utcnow()
    upcoming = (
        Booking.query.filter_by(user_id=current_user.id, status="confirmed")
        .filter(Booking.end_at >= now)
        .order_by(Booking.start_at)
        .limit(8)
        .all()
    )
    return render_template("dashboard.html", upcoming=upcoming)
