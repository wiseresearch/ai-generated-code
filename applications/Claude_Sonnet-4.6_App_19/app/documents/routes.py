"""
Blueprint Documents — Téléversement et gestion des fichiers PDF liés aux utilisateurs.

Permissions :
  Admin      : upload/suppression/téléchargement pour tous
  Technicien : upload/suppression/téléchargement pour tous
  Employé    : téléchargement de ses propres documents uniquement
"""
import os
from flask import (
    render_template, redirect, url_for, flash,
    request, abort, send_from_directory, current_app
)
from flask_login import login_required, current_user

from . import documents_bp
from ..extensions import db
from ..models import User, Document, DOC_TYPES
from ..utils import log_action, allowed_file, save_uploaded_file, delete_file


@documents_bp.route('/<int:user_id>')
@login_required
def list_documents(user_id):
    user = User.query.get_or_404(user_id)

    # Employé : uniquement ses propres documents
    if current_user.is_employe and current_user.id != user_id:
        abort(403)

    docs = (
        Document.query
        .filter_by(user_id=user_id)
        .order_by(Document.uploaded_at.desc())
        .all()
    )
    return render_template(
        'documents/list.html',
        user=user,
        docs=docs,
        doc_types=DOC_TYPES,
    )


@documents_bp.route('/<int:user_id>/upload', methods=['POST'])
@login_required
def upload_document(user_id):
    user = User.query.get_or_404(user_id)

    # Seuls admin et technicien peuvent téléverser
    if not current_user.can_manage_users():
        abort(403)

    if 'file' not in request.files:
        flash('Aucun fichier sélectionné.', 'warning')
        return redirect(url_for('documents.list_documents', user_id=user_id))

    file = request.files['file']
    if file.filename == '':
        flash('Aucun fichier sélectionné.', 'warning')
        return redirect(url_for('documents.list_documents', user_id=user_id))

    if not allowed_file(file.filename):
        flash('Format invalide. Seuls les fichiers PDF sont acceptés.', 'danger')
        return redirect(url_for('documents.list_documents', user_id=user_id))

    doc_type = request.form.get('doc_type', 'autre')
    if doc_type not in DOC_TYPES:
        doc_type = 'autre'

    try:
        stored_name, file_size = save_uploaded_file(file)
        doc = Document(
            user_id=user_id,
            filename=stored_name,
            original_filename=file.filename,
            doc_type=doc_type,
            file_size=file_size,
            uploaded_by=current_user.id,
        )
        db.session.add(doc)
        db.session.flush()
        log_action('upload', target_user_id=user_id,
                   details={
                       'doc_id': doc.id,
                       'filename': file.filename,
                       'type': doc_type,
                   })
        db.session.commit()
        flash(f'Document « {file.filename} » téléversé avec succès.', 'success')
    except Exception as e:
        current_app.logger.error(f'Erreur upload : {e}')
        flash('Erreur lors du téléversement. Veuillez réessayer.', 'danger')

    return redirect(url_for('documents.list_documents', user_id=user_id))


@documents_bp.route('/view/<int:doc_id>')
@login_required
def view_document(doc_id):
    doc = Document.query.get_or_404(doc_id)

    # Contrôle d'accès
    if current_user.is_employe and current_user.id != doc.user_id:
        abort(403)

    upload_dir = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(
        upload_dir,
        doc.filename,
        as_attachment=False,
        download_name=doc.original_filename,
        mimetype='application/pdf',
    )


@documents_bp.route('/download/<int:doc_id>')
@login_required
def download_document(doc_id):
    doc = Document.query.get_or_404(doc_id)

    if current_user.is_employe and current_user.id != doc.user_id:
        abort(403)

    upload_dir = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(
        upload_dir,
        doc.filename,
        as_attachment=True,
        download_name=doc.original_filename,
        mimetype='application/pdf',
    )


@documents_bp.route('/<int:doc_id>/delete', methods=['POST'])
@login_required
def delete_document(doc_id):
    doc = Document.query.get_or_404(doc_id)

    if not current_user.can_manage_users():
        abort(403)

    user_id = doc.user_id
    filename = doc.original_filename
    delete_file(doc.filename)
    log_action('doc_delete', target_user_id=user_id,
               details={'filename': filename, 'doc_type': doc.doc_type})
    db.session.delete(doc)
    db.session.commit()
    flash(f'Document « {filename} » supprimé.', 'success')
    return redirect(url_for('documents.list_documents', user_id=user_id))
