from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reservations = db.relationship(
        "Reservation", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


class Room(db.Model):
    __tablename__ = "rooms"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    equipment = db.Column(db.Text, default="")  # Comma-separated list
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reservations = db.relationship(
        "Reservation", backref="room", lazy="dynamic", cascade="all, delete-orphan"
    )

    @property
    def equipment_list(self):
        if not self.equipment:
            return []
        return [e.strip() for e in self.equipment.split(",") if e.strip()]

    def __repr__(self):
        return f"<Room {self.name}>"


class Reservation(db.Model):
    __tablename__ = "reservations"

    STATUS_CONFIRMED = "confirmed"
    STATUS_CANCELLED = "cancelled"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    notes = db.Column(db.Text, default="")
    start_datetime = db.Column(db.DateTime, nullable=False)
    end_datetime = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default=STATUS_CONFIRMED, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def is_active(self):
        return self.status == self.STATUS_CONFIRMED

    def duration_hours(self):
        delta = self.end_datetime - self.start_datetime
        return round(delta.total_seconds() / 3600, 1)

    def __repr__(self):
        return f"<Reservation {self.title} ({self.start_datetime})>"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
