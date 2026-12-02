"""
Données de démonstration : comptes et entrées d'audit initiales.
"""
from .extensions import db
from .models import AuditLog, User, utcnow


DEMO_USERS = [
    {
        "email": "admin@demo.local",
        "password": "Admin123!",
        "full_name": "Alice Administrateur",
        "role": "administrateur",
        "department": "Direction",
        "job_title": "DRH",
        "phone": "01 23 45 67 89",
    },
    {
        "email": "tech@demo.local",
        "password": "Tech123!",
        "full_name": "Bob Technicien",
        "role": "technicien",
        "department": "RH",
        "job_title": "Gestionnaire paie",
        "phone": "01 23 45 67 90",
    },
    {
        "email": "emp@demo.local",
        "password": "Emp123!",
        "full_name": "Chloé Employée",
        "role": "employe",
        "department": "Commercial",
        "job_title": "Conseillère",
        "phone": "01 23 45 67 91",
    },
    {
        "email": "emp2@demo.local",
        "password": "Emp123!",
        "full_name": "David Employé",
        "role": "employe",
        "department": "Logistique",
        "job_title": "Magasinier",
        "phone": "01 23 45 67 92",
    },
]


def ensure_demo_data() -> None:
    """Crée les utilisateurs de démo s'ils n'existent pas encore."""
    if User.query.filter_by(email="admin@demo.local").first():
        return

    for data in DEMO_USERS:
        pwd = data["password"]
        fields = {k: v for k, v in data.items() if k != "password"}
        user = User(**fields)
        user.set_password(pwd)
        db.session.add(user)

    db.session.commit()

    admin = User.query.filter_by(email="admin@demo.local").first()
    if admin:
        log = AuditLog(
            actor_id=admin.id,
            target_user_id=None,
            action="system_seed",
            field_name=None,
            old_value=None,
            new_value=None,
            message="Initialisation des données de démonstration et des comptes de test.",
            created_at=utcnow(),
        )
        db.session.add(log)
        db.session.commit()
