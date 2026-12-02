"""
Script de peuplement initial de la base de données.
Crée des comptes démo, des salles et des réservations exemples.
Usage : python seed.py
"""
import os
from datetime import datetime, timedelta
from app import create_app, db
from app.models import User, Room, Reservation


def seed():
    app = create_app("development")

    with app.app_context():
        # Supprime et recrée toutes les tables
        db.drop_all()
        db.create_all()

        # ── Utilisateurs ──────────────────────────
        admin = User(username="admin", email="admin@demo.com", is_admin=True)
        admin.set_password("admin123")

        alice = User(username="alice", email="alice@demo.com")
        alice.set_password("alice123")

        bob = User(username="bob", email="bob@demo.com")
        bob.set_password("bob123")

        db.session.add_all([admin, alice, bob])
        db.session.commit()

        # ── Salles ────────────────────────────────
        rooms = [
            Room(
                name="Salle Laurentides",
                capacity=20,
                location="Bâtiment A — 1er étage",
                description="Grande salle lumineuse idéale pour les réunions d'équipe et présentations clients.",
                equipment="Projecteur 4K, Tableau blanc, Visioconférence Zoom, Climatisation",
                is_active=True,
            ),
            Room(
                name="Salle Charlevoix",
                capacity=8,
                location="Bâtiment A — 2ème étage",
                description="Salle intimiste pour les réunions restreintes et entretiens.",
                equipment="Écran TV 55\", Tableau blanc, WiFi haut débit",
                is_active=True,
            ),
            Room(
                name="Salle Innovation",
                capacity=30,
                location="Bâtiment B — Rez-de-chaussée",
                description="Espace modulable pour ateliers, formations et brainstorming.",
                equipment="Projecteur 4K, Tableau blanc, Visioconférence Teams, Climatisation, Sonorisation",
                is_active=True,
            ),
            Room(
                name="Salle Gaspésie",
                capacity=6,
                location="Bâtiment B — 1er étage",
                description="Salle de réunion compacte pour les équipes de direction.",
                equipment="Écran TV 42\", Vidéoprojecteur, WiFi haut débit",
                is_active=True,
            ),
            Room(
                name="Amphithéâtre INSTITUTION",
                capacity=100,
                location="Bâtiment C — Sous-sol",
                description="Grand amphithéâtre pour conférences, soutenances et événements.",
                equipment="Scène, Podium, Sonorisation professionnelle, Projecteur 4K, Climatisation, Microphones",
                is_active=True,
            ),
            Room(
                name="Salle Saguenay",
                capacity=12,
                location="Bâtiment A — 3ème étage",
                description="Salle polyvalente pour réunions de taille moyenne.",
                equipment="Tableau blanc, Écran TV 65\", Visioconférence Zoom",
                is_active=False,  # En maintenance
            ),
        ]

        db.session.add_all(rooms)
        db.session.commit()

        # ── Réservations exemples ──────────────────
        now = datetime.utcnow().replace(hour=8, minute=0, second=0, microsecond=0)
        today = now

        reservations = [
            # Alice — aujourd'hui
            Reservation(
                user_id=alice.id,
                room_id=rooms[0].id,
                title="Réunion de lancement projet IA",
                notes="Présentation aux parties prenantes, préparer slides",
                start_datetime=today.replace(hour=9),
                end_datetime=today.replace(hour=11),
                status="confirmed",
            ),
            Reservation(
                user_id=alice.id,
                room_id=rooms[1].id,
                title="Entretien candidat développeur",
                notes="CV dans le dossier RH",
                start_datetime=today.replace(hour=14),
                end_datetime=today.replace(hour=15),
                status="confirmed",
            ),
            # Bob — demain
            Reservation(
                user_id=bob.id,
                room_id=rooms[2].id,
                title="Formation Flask & SQLAlchemy",
                notes="25 participants, prévoir laptops",
                start_datetime=(today + timedelta(days=1)).replace(hour=9),
                end_datetime=(today + timedelta(days=1)).replace(hour=17),
                status="confirmed",
            ),
            # Admin — cette semaine
            Reservation(
                user_id=admin.id,
                room_id=rooms[4].id,
                title="Conférence annuelle INSTITUTION",
                notes="Vérifier sonorisation la veille",
                start_datetime=(today + timedelta(days=2)).replace(hour=10),
                end_datetime=(today + timedelta(days=2)).replace(hour=18),
                status="confirmed",
            ),
            # Réservation annulée (historique)
            Reservation(
                user_id=alice.id,
                room_id=rooms[3].id,
                title="Sprint planning — équipe data",
                notes="",
                start_datetime=(today - timedelta(days=3)).replace(hour=14),
                end_datetime=(today - timedelta(days=3)).replace(hour=16),
                status="cancelled",
            ),
            # Passée confirmée
            Reservation(
                user_id=bob.id,
                room_id=rooms[1].id,
                title="Point hebdomadaire équipe",
                notes="",
                start_datetime=(today - timedelta(days=7)).replace(hour=10),
                end_datetime=(today - timedelta(days=7)).replace(hour=11),
                status="confirmed",
            ),
        ]

        db.session.add_all(reservations)
        db.session.commit()

        print("\n✅  Base de données peuplée avec succès !")
        print("─" * 40)
        print("Comptes créés :")
        print("  👤 admin@demo.com  / admin123  (Administrateur)")
        print("  👤 alice@demo.com  / alice123")
        print("  👤 bob@demo.com    / bob123")
        print(f"\nSalles créées : {len(rooms)}")
        print(f"Réservations  : {len(reservations)}")
        print("─" * 40)
        print("Démarrez l'application avec : python run.py\n")


if __name__ == "__main__":
    seed()
