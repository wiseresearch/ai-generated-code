"""Blueprint : pages publiques et tableau de bord personnel."""
from flask import Blueprint, render_template

from ..auth import current_user, login_required

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    return render_template("index.html")


@bp.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    assert user is not None
    return render_template(
        "dashboard.html",
        user=user,
        read_only=user.is_employe(),
    )
