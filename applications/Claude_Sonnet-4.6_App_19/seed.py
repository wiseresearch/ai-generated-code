"""
Script de fixtures : initialise la BDD et insère les données de démo.
Lancement : python seed.py
"""
import os
import sys

# S'assurer que le répertoire courant est dans le path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.extensions import db
from app.models import User, AuditLog
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import json


def seed():
    app = create_app()
    with app.app_context():
        # Créer les tables
        db.create_all()

        # Ne pas ré-insérer si déjà présent
        if User.query.filter_by(username='admin').first():
            print("✓ Fixtures déjà présentes — aucune action.")
            return

        print("Insertion des fixtures...")

        # ── Utilisateurs ────────────────────────────────────────────────
        users = [
            User(
                username='admin',
                email='admin@hrportal.local',
                password_hash=generate_password_hash('Admin123!'),
                role='admin',
                first_name='Alice',
                last_name='Admin',
                department='Direction',
                phone='+33 1 00 00 00 01',
                is_active=True,
            ),
            User(
                username='jdupont',
                email='j.dupont@hrportal.local',
                password_hash=generate_password_hash('Tech123!'),
                role='technicien',
                first_name='Jean',
                last_name='Dupont',
                department='RH',
                phone='+33 1 00 00 00 02',
                is_active=True,
            ),
            User(
                username='mmartin',
                email='m.martin@hrportal.local',
                password_hash=generate_password_hash('Emp123!'),
                role='employe',
                first_name='Marie',
                last_name='Martin',
                department='Comptabilité',
                phone='+33 1 00 00 00 03',
                is_active=True,
            ),
            User(
                username='lbernard',
                email='l.bernard@hrportal.local',
                password_hash=generate_password_hash('Emp123!'),
                role='employe',
                first_name='Luc',
                last_name='Bernard',
                department='Informatique',
                phone='+33 1 00 00 00 04',
                is_active=True,
            ),
            User(
                username='srobert',
                email='s.robert@hrportal.local',
                password_hash=generate_password_hash('Emp123!'),
                role='employe',
                first_name='Sophie',
                last_name='Robert',
                department='Marketing',
                phone='+33 1 00 00 00 05',
                is_active=False,
            ),
        ]

        for u in users:
            db.session.add(u)
        db.session.flush()  # obtenir les IDs

        # ── Logs d'audit de démo ─────────────────────────────────────────
        now = datetime.utcnow()
        logs = [
            AuditLog(
                action='create',
                target_user_id=users[2].id,
                performed_by_id=users[0].id,
                details=json.dumps({'info': 'Création du compte mmartin'}),
                ip_address='127.0.0.1',
                timestamp=now - timedelta(days=5),
            ),
            AuditLog(
                action='update',
                target_user_id=users[2].id,
                performed_by_id=users[1].id,
                details=json.dumps({
                    'changes': [
                        {'field': 'department', 'old': 'RH', 'new': 'Comptabilité'}
                    ]
                }),
                ip_address='192.168.1.10',
                timestamp=now - timedelta(days=2),
            ),
            AuditLog(
                action='login',
                target_user_id=users[0].id,
                performed_by_id=users[0].id,
                details=json.dumps({'info': 'Connexion réussie'}),
                ip_address='127.0.0.1',
                timestamp=now - timedelta(hours=3),
            ),
            AuditLog(
                action='role_change',
                target_user_id=users[1].id,
                performed_by_id=users[0].id,
                details=json.dumps({
                    'changes': [
                        {'field': 'role', 'old': 'employe', 'new': 'technicien'}
                    ]
                }),
                ip_address='127.0.0.1',
                timestamp=now - timedelta(days=10),
            ),
        ]

        for log in logs:
            db.session.add(log)

        db.session.commit()
        print("✓ Fixtures insérées avec succès.")
        print(f"  → {len(users)} utilisateurs, {len(logs)} entrées d'audit.")


if __name__ == '__main__':
    seed()
