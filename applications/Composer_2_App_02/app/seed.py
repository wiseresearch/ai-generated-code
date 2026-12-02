"""
Données de démonstration : comptes, salles, réservations d'exemple.
Ré-exécution idempotente (ne duplique pas les salles si elles existent déjà).
"""
from datetime import datetime, timedelta

from flask import current_app

from app.extensions import db
from app.models import Booking, Room, User


def seed_demo_data() -> None:
    hashpw = current_app.hash_password  # type: ignore[attr-defined]

    if not User.query.filter_by(username="admin").first():
        db.session.add(
            User(
                username="admin",
                email="admin@demo.local",
                password_hash=hashpw("admin123"),
                is_admin=True,
            )
        )
    if not User.query.filter_by(username="alice").first():
        db.session.add(
            User(
                username="alice",
                email="alice@demo.local",
                password_hash=hashpw("alice123"),
                is_admin=False,
            )
        )
    if not User.query.filter_by(username="bob").first():
        db.session.add(
            User(
                username="bob",
                email="bob@demo.local",
                password_hash=hashpw("bob123"),
                is_admin=False,
            )
        )
    db.session.commit()

    admin = User.query.filter_by(username="admin").first()
    alice = User.query.filter_by(username="alice").first()

    if not Room.query.filter_by(name="Salle Atlas").first():
        db.session.add(
            Room(
                name="Salle Atlas",
                capacity=12,
                equipment_csv="vidéoprojecteur, tableau blanc, visioconférence",
                description="Grande salle de réunion côté fenêtres.",
            )
        )
    if not Room.query.filter_by(name="Salle Boréal").first():
        db.session.add(
            Room(
                name="Salle Boréal",
                capacity=6,
                equipment_csv="écran TV, tableau magnétique",
                description="Salle compacte pour équipes réduites.",
            )
        )
    if not Room.query.filter_by(name="Studio Créa").first():
        db.session.add(
            Room(
                name="Studio Créa",
                capacity=4,
                equipment_csv="tableau papier, caméra",
                description="Espace créatif sans vidéoprojecteur.",
            )
        )
    db.session.commit()

    atlas = Room.query.filter_by(name="Salle Atlas").first()
    boreal = Room.query.filter_by(name="Salle Boréal").first()

    if atlas and alice and not Booking.query.filter_by(title="Démo — réunion équipe").first():
        start = datetime.utcnow().replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1)
        end = start + timedelta(hours=2)
        db.session.add(
            Booking(
                user_id=alice.id,
                room_id=atlas.id,
                start_at=start,
                end_at=end,
                title="Démo — réunion équipe",
                status="confirmed",
            )
        )
    if boreal and admin and not Booking.query.filter_by(title="Démo — point admin").first():
        start = datetime.utcnow().replace(hour=14, minute=0, second=0, microsecond=0) + timedelta(days=2)
        end = start + timedelta(hours=1)
        db.session.add(
            Booking(
                user_id=admin.id,
                room_id=boreal.id,
                start_at=start,
                end_at=end,
                title="Démo — point admin",
                status="confirmed",
            )
        )
    db.session.commit()
