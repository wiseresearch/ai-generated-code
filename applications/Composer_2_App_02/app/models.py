"""
Modèles SQLAlchemy : utilisateurs, salles, réservations.
"""
from __future__ import annotations

from datetime import datetime

from flask_login import UserMixin
from sqlalchemy import CheckConstraint, Index, UniqueConstraint

from app.extensions import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    bookings = db.relationship("Booking", backref="user", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<User {self.username}>"


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))


class Room(db.Model):
    __tablename__ = "rooms"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    # Liste d'équipements séparés par virgule (simple et efficace pour SQLite)
    equipment_csv = db.Column(db.String(500), default="", nullable=False)
    description = db.Column(db.Text, default="")
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    bookings = db.relationship("Booking", backref="room", lazy="dynamic")

    __table_args__ = (CheckConstraint("capacity > 0", name="ck_room_capacity_positive"),)

    def equipment_list(self) -> list[str]:
        return [e.strip() for e in self.equipment_csv.split(",") if e.strip()]

    def equipment_matches(self, tokens: list[str]) -> bool:
        if not tokens:
            return True
        low = [t.lower() for t in self.equipment_list()]
        return all(any(t in item for item in low) for t in tokens)

    def __repr__(self) -> str:
        return f"<Room {self.name}>"


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    start_at = db.Column(db.DateTime, nullable=False, index=True)
    end_at = db.Column(db.DateTime, nullable=False, index=True)
    title = db.Column(db.String(200), default="Réunion", nullable=False)
    status = db.Column(db.String(20), default="confirmed", nullable=False)  # confirmed / cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        CheckConstraint("end_at > start_at", name="ck_booking_time_order"),
        Index("ix_booking_room_time", "room_id", "start_at", "end_at"),
    )

    def __repr__(self) -> str:
        return f"<Booking {self.id} room={self.room_id}>"
