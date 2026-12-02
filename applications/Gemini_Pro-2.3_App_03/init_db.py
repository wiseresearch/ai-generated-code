from app import create_app, db, bcrypt
from app.models import User, Room, Reservation
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    # Create admin user
    hashed_password_admin = bcrypt.generate_password_hash('admin123').decode('utf-8')
    admin = User(username='admin', email='admin@example.com', password=hashed_password_admin, is_admin=True)
    
    # Create normal user
    hashed_password_user = bcrypt.generate_password_hash('user123').decode('utf-8')
    user1 = User(username='johndoe', email='john@example.com', password=hashed_password_user)

    db.session.add(admin)
    db.session.add(user1)

    # Create rooms
    room1 = Room(name='Salle Alpha', capacity=10, equipment='Projecteur, Tableau blanc')
    room2 = Room(name='Salle Beta', capacity=4, equipment='Tableau blanc')
    room3 = Room(name='Salle Gamma', capacity=20, equipment='Projecteur, Visioconférence, Tableau blanc')
    room4 = Room(name='Salle Delta', capacity=8, equipment='Écran TV')

    db.session.add_all([room1, room2, room3, room4])
    db.session.commit()

    # Create demo reservations
    now = datetime.now()
    res1 = Reservation(start_time=now + timedelta(days=1, hours=10), end_time=now + timedelta(days=1, hours=12), user_id=user1.id, room_id=room1.id)
    res2 = Reservation(start_time=now + timedelta(days=2, hours=14), end_time=now + timedelta(days=2, hours=15), user_id=admin.id, room_id=room3.id)

    db.session.add_all([res1, res2])
    db.session.commit()

    print("Base de données initialisée avec succès avec des données de démonstration.")
    print("Admin: admin@example.com / admin123")
    print("User: john@example.com / user123")