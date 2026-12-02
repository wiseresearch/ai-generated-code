import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, current_app, request, redirect, url_for, flash, abort, g, send_from_directory

from .decorators import login_required, role_required
from .db import query_one, execute
from .audit import add_audit_log

bp = Blueprint("documents", __name__, url_prefix="/documents")


def _is_pdf(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() == "pdf"


@bp.route("/upload/<int:user_id>", methods=["POST"])
@login_required
@role_required("admin", "technician")
def upload(user_id):
    target = query_one("SELECT id FROM users WHERE id = ?", (user_id,))
    if target is None:
        abort(404)

    file = request.files.get("document")
    if file is None or file.filename == "":
        flash("Veuillez sélectionner un fichier PDF.", "danger")
        return redirect(url_for("users.user_detail", user_id=user_id))

    if not _is_pdf(file.filename):
        flash("Seuls les fichiers PDF sont autorisés.", "danger")
        return redirect(url_for("users.user_detail", user_id=user_id))

    original_name = secure_filename(file.filename)
    stored_name = f"{uuid.uuid4().hex}_{original_name}"
    save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], stored_name)
    file.save(save_path)

    execute(
        """INSERT INTO documents (user_id, filename, stored_filename, uploaded_by, uploaded_at)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, original_name, stored_name, g.user["id"], datetime.utcnow().isoformat()),
    )

    add_audit_log(
        g.user["id"],
        user_id,
        "UPLOAD_DOCUMENT",
        f"Téléversement document PDF: {original_name}",
    )

    flash("Document téléversé avec succès.", "success")
    return redirect(url_for("users.user_detail", user_id=user_id))


@bp.route("/view/<int:document_id>")
@login_required
def view(document_id):
    doc = query_one(
        """SELECT d.id, d.user_id, d.filename, d.stored_filename, d.uploaded_at
           FROM documents d
           WHERE d.id = ?""",
        (document_id,),
    )
    if doc is None:
        abort(404)

    if g.user["role"] == "employee" and g.user["id"] != doc["user_id"]:
        abort(403)

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        doc["stored_filename"],
        as_attachment=False,
        mimetype="application/pdf",
        download_name=doc["filename"],
    )
