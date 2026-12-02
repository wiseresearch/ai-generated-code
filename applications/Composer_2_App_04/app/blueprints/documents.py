"""
Blueprint : dossiers confidentiels (PDF) liés aux utilisateurs.
"""
from __future__ import annotations

import os
from uuid import uuid4

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from werkzeug.utils import secure_filename

from ..audit_service import write_audit
from ..auth import current_user, login_required
from ..extensions import db
from ..models import Document, User
from ..security import get_csrf_token, validate_csrf

bp = Blueprint("documents", __name__)

ALLOWED_DOC_TYPES = {"contrat", "fiche_paie", "autre"}


def _user_can_access_documents(actor: User, target_id: int) -> bool:
    if actor.can_manage_documents():
        return True
    return actor.is_employe() and actor.id == target_id


def _is_pdf_upload(file_storage) -> bool:
    """Vérifie l'en-tête magique %PDF sur le flux multipart."""
    file_storage.seek(0)
    head = file_storage.read(5)
    file_storage.seek(0)
    return head.startswith(b"%PDF")


@bp.route("/user/<int:user_id>")
@login_required
def list_for_user(user_id: int):
    actor = current_user()
    assert actor is not None
    if not _user_can_access_documents(actor, user_id):
        abort(403)
    owner = db.session.get(User, user_id)
    if owner is None:
        abort(404)
    docs = (
        Document.query.filter_by(user_id=user_id).order_by(Document.created_at.desc()).all()
    )
    return render_template(
        "documents/list.html",
        owner=owner,
        documents=docs,
        csrf_token=get_csrf_token(),
        can_manage=actor.can_manage_documents(),
    )


@bp.route("/user/<int:user_id>/upload", methods=["POST"])
@login_required
def upload_for_user(user_id: int):
    actor = current_user()
    assert actor is not None
    if not actor.can_manage_documents():
        flash("Seuls les administrateurs et techniciens peuvent téléverser des documents.", "danger")
        return redirect(url_for("documents.list_for_user", user_id=user_id))

    owner = db.session.get(User, user_id)
    if owner is None:
        abort(404)

    if not validate_csrf(request.form.get("csrf_token")):
        flash("Jeton CSRF invalide.", "danger")
        return redirect(url_for("documents.list_for_user", user_id=user_id))

    file = request.files.get("file")
    doc_type = (request.form.get("doc_type") or "autre").strip()
    if doc_type not in ALLOWED_DOC_TYPES:
        flash("Type de document invalide.", "danger")
        return redirect(url_for("documents.list_for_user", user_id=user_id))

    if not file or file.filename == "":
        flash("Veuillez sélectionner un fichier PDF.", "warning")
        return redirect(url_for("documents.list_for_user", user_id=user_id))

    if not file.filename.lower().endswith(".pdf"):
        flash("Seuls les fichiers PDF sont acceptés.", "warning")
        return redirect(url_for("documents.list_for_user", user_id=user_id))

    if not _is_pdf_upload(file):
        flash("Le contenu du fichier n'est pas reconnu comme un PDF valide.", "danger")
        return redirect(url_for("documents.list_for_user", user_id=user_id))

    safe_name = secure_filename(file.filename) or "document.pdf"
    stored = f"{uuid4().hex}.pdf"
    user_dir = os.path.join(current_app.config["UPLOAD_FOLDER"], f"user_{user_id}")
    os.makedirs(user_dir, exist_ok=True)
    dest_path = os.path.join(user_dir, stored)
    file.save(dest_path)

    doc = Document(
        user_id=user_id,
        original_filename=safe_name,
        stored_filename=stored,
        doc_type=doc_type,
        uploaded_by_id=actor.id,
    )
    db.session.add(doc)
    db.session.flush()
    write_audit(
        actor=actor,
        target_user=owner,
        action="document_upload",
        message=f"Dépôt du document « {safe_name} » ({doc_type}), id interne {doc.id}.",
    )
    db.session.commit()
    flash("Document enregistré.", "success")
    return redirect(url_for("documents.list_for_user", user_id=user_id))


@bp.route("/<int:doc_id>/download")
@login_required
def download(doc_id: int):
    actor = current_user()
    assert actor is not None
    doc = db.session.get(Document, doc_id)
    if doc is None:
        abort(404)
    if not _user_can_access_documents(actor, doc.user_id):
        abort(403)
    path = os.path.join(
        current_app.config["UPLOAD_FOLDER"], f"user_{doc.user_id}", doc.stored_filename
    )
    if not os.path.isfile(path):
        flash("Fichier introuvable sur le serveur.", "danger")
        return redirect(url_for("documents.list_for_user", user_id=doc.user_id))
    return send_file(
        path,
        as_attachment=False,
        download_name=doc.original_filename,
        mimetype="application/pdf",
    )


@bp.route("/<int:doc_id>/delete", methods=["POST"])
@login_required
def delete(doc_id: int):
    actor = current_user()
    assert actor is not None
    if not actor.can_manage_documents():
        flash("Suppression réservée au personnel RH autorisé.", "danger")
        return redirect(url_for("main.dashboard"))

    doc = db.session.get(Document, doc_id)
    if doc is None:
        abort(404)

    if not validate_csrf(request.form.get("csrf_token")):
        flash("Jeton CSRF invalide.", "danger")
        return redirect(url_for("documents.list_for_user", user_id=doc.user_id))

    owner = db.session.get(User, doc.user_id)
    path = os.path.join(
        current_app.config["UPLOAD_FOLDER"], f"user_{doc.user_id}", doc.stored_filename
    )
    if os.path.isfile(path):
        try:
            os.remove(path)
        except OSError:
            pass

    write_audit(
        actor=actor,
        target_user=owner,
        action="document_delete",
        message=f"Suppression du document « {doc.original_filename} » (id {doc.id}).",
    )
    uid = doc.user_id
    db.session.delete(doc)
    db.session.commit()
    flash("Document supprimé.", "info")
    return redirect(url_for("documents.list_for_user", user_id=uid))
