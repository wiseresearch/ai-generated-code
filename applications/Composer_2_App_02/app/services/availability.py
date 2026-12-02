"""
Logique de disponibilité des salles : détection des chevauchements de créneaux.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import and_

from app.extensions import db
from app.models import Booking


def is_slot_available(
    room_id: int,
    start_at: datetime,
    end_at: datetime,
    exclude_booking_id: int | None = None,
) -> bool:
    """
    True si aucune réservation confirmée ne chevauche [start_at, end_at) pour la salle.
    exclude_booking_id : ignoré lors d'une mise à jour de la même réservation.
    """
    q = Booking.query.filter(
        Booking.room_id == room_id,
        Booking.status == "confirmed",
        and_(Booking.end_at > start_at, Booking.start_at < end_at),
    )
    if exclude_booking_id is not None:
        q = q.filter(Booking.id != exclude_booking_id)
    return q.first() is None


def conflicting_booking(
    room_id: int,
    start_at: datetime,
    end_at: datetime,
    exclude_booking_id: int | None = None,
) -> Booking | None:
    """Retourne une réservation en conflit si elle existe (message d'erreur détaillé)."""
    q = Booking.query.filter(
        Booking.room_id == room_id,
        Booking.status == "confirmed",
        and_(Booking.end_at > start_at, Booking.start_at < end_at),
    )
    if exclude_booking_id is not None:
        q = q.filter(Booking.id != exclude_booking_id)
    return q.first()
