from flask import Blueprint, render_template, g

from .decorators import login_required
from .db import query_one, query_all

bp = Blueprint("main", __name__)


@bp.route("/")
def home():
    return render_template("home.html")


@bp.route("/dashboard")
@login_required
def dashboard():
    profile = query_one(
        "SELECT department, job_title, phone FROM profiles WHERE user_id = ?",
        (g.user["id"],),
    )
    documents = query_all(
        """SELECT d.id, d.filename, d.uploaded_at, u.full_name AS uploader_name
           FROM documents d
           JOIN users u ON u.id = d.uploaded_by
           WHERE d.user_id = ?
           ORDER BY d.uploaded_at DESC""",
        (g.user["id"],),
    )
    return render_template("dashboard.html", profile=profile, documents=documents)
