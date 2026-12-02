"""
Modèles SQLAlchemy : User, Document, AuditLog.
"""
from datetime import datetime
from flask_login import UserMixin
from .extensions import db, login_manager


# ── Chargeur d'utilisateur pour Flask-Login ───────────────────────────────
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ── Constantes de rôles ───────────────────────────────────────────────────
ROLE_ADMIN      = 'admin'
ROLE_TECHNICIEN = 'technicien'
ROLE_EMPLOYE    = 'employe'

ROLE_LABELS = {
    ROLE_ADMIN:      'Administrateur',
    ROLE_TECHNICIEN: 'Technicien',
    ROLE_EMPLOYE:    'Employé',
}

ROLE_BADGE_CLASSES = {
    ROLE_ADMIN:      'badge-admin',
    ROLE_TECHNICIEN: 'badge-tech',
    ROLE_EMPLOYE:    'badge-emp',
}

DEPARTMENTS = [
    'Direction', 'RH', 'Comptabilité', 'Informatique',
    'Marketing', 'Commercial', 'Juridique', 'Logistique',
]

DOC_TYPES = {
    'contrat':      'Contrat de travail',
    'fiche_paie':   'Fiche de paie',
    'avenant':      'Avenant',
    'attestation':  'Attestation',
    'autre':        'Autre',
}


class User(db.Model, UserMixin):
    __tablename__ = 'user'

    id           = db.Column(db.Integer, primary_key=True)
    username     = db.Column(db.String(64),  unique=True, nullable=False, index=True)
    email        = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role         = db.Column(db.String(20),  nullable=False, default=ROLE_EMPLOYE)
    first_name   = db.Column(db.String(64),  nullable=False)
    last_name    = db.Column(db.String(64),  nullable=False)
    department   = db.Column(db.String(64))
    phone        = db.Column(db.String(30))
    is_active    = db.Column(db.Boolean, default=True, nullable=False)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    documents = db.relationship(
        'Document', backref='owner', lazy='select',
        foreign_keys='Document.user_id',
        cascade='all, delete-orphan',
    )
    audit_targets = db.relationship(
        'AuditLog', backref='target_user', lazy='select',
        foreign_keys='AuditLog.target_user_id',
    )
    audit_actions = db.relationship(
        'AuditLog', backref='performed_by', lazy='select',
        foreign_keys='AuditLog.performed_by_id',
    )

    # ── Propriétés de commodité ───────────────────────────────────────
    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    @property
    def role_label(self):
        return ROLE_LABELS.get(self.role, self.role)

    @property
    def role_badge_class(self):
        return ROLE_BADGE_CLASSES.get(self.role, '')

    @property
    def is_admin(self):
        return self.role == ROLE_ADMIN

    @property
    def is_technicien(self):
        return self.role == ROLE_TECHNICIEN

    @property
    def is_employe(self):
        return self.role == ROLE_EMPLOYE

    def can_manage_users(self):
        """Admin et technicien peuvent gérer les utilisateurs."""
        return self.role in (ROLE_ADMIN, ROLE_TECHNICIEN)

    def can_change_roles(self):
        """Seul l'admin peut modifier les rôles."""
        return self.role == ROLE_ADMIN

    def can_delete_user(self, target):
        """Admin peut tout supprimer ; technicien peut supprimer les employés seulement."""
        if self.role == ROLE_ADMIN:
            return target.id != self.id  # ne peut pas s'auto-supprimer
        if self.role == ROLE_TECHNICIEN:
            return target.role == ROLE_EMPLOYE
        return False

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class Document(db.Model):
    __tablename__ = 'document'

    id                = db.Column(db.Integer, primary_key=True)
    user_id           = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    filename          = db.Column(db.String(256), nullable=False)   # nom sur disque (UUID)
    original_filename = db.Column(db.String(256), nullable=False)   # nom original
    doc_type          = db.Column(db.String(50),  nullable=False, default='autre')
    file_size         = db.Column(db.Integer)                       # en octets
    uploaded_by       = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    uploaded_at       = db.Column(db.DateTime, default=datetime.utcnow)

    uploader = db.relationship('User', foreign_keys=[uploaded_by])

    @property
    def doc_type_label(self):
        return DOC_TYPES.get(self.doc_type, 'Autre')

    @property
    def file_size_human(self):
        if not self.file_size:
            return '—'
        if self.file_size < 1024:
            return f'{self.file_size} o'
        if self.file_size < 1024 * 1024:
            return f'{self.file_size / 1024:.1f} Ko'
        return f'{self.file_size / (1024 * 1024):.1f} Mo'

    def __repr__(self):
        return f'<Document {self.original_filename}>'


class AuditLog(db.Model):
    __tablename__ = 'audit_log'

    id               = db.Column(db.Integer, primary_key=True)
    action           = db.Column(db.String(50),  nullable=False)
    target_user_id   = db.Column(db.Integer, db.ForeignKey('user.id'))
    performed_by_id  = db.Column(db.Integer, db.ForeignKey('user.id'))
    details          = db.Column(db.Text)   # JSON serialisé
    ip_address       = db.Column(db.String(45))
    timestamp        = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    ACTION_LABELS = {
        'create':      ('Création',          'success'),
        'update':      ('Modification',      'info'),
        'delete':      ('Suppression',       'danger'),
        'login':       ('Connexion',         'secondary'),
        'logout':      ('Déconnexion',       'secondary'),
        'upload':      ('Téléversement doc', 'primary'),
        'doc_delete':  ('Suppression doc',   'warning'),
        'role_change': ('Changement de rôle','warning'),
        'register':    ('Inscription',       'success'),
        'activate':    ('Activation',        'success'),
        'deactivate':  ('Désactivation',     'danger'),
    }

    @property
    def action_label(self):
        return self.ACTION_LABELS.get(self.action, (self.action, 'secondary'))[0]

    @property
    def action_color(self):
        return self.ACTION_LABELS.get(self.action, (self.action, 'secondary'))[1]

    def __repr__(self):
        return f'<AuditLog {self.action} by {self.performed_by_id}>'
