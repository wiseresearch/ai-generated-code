from flask import Blueprint

reservations = Blueprint("reservations", __name__)

from app.reservations import routes  # noqa: F401, E402
