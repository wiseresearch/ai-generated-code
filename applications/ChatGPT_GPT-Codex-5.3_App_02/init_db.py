from app import app
from models import db, User, Room
from werkzeug.security import generate_password_hash

def init_database():
    with app.app_context():
        # Création des tables
        db.create_all()
        
        # Création de l'administrateur par défaut
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin', 
                password=generate_password_hash('admin123'), 
                is_admin=True
            )
            db.session.add(admin)
            
        # Création d'un utilisateur de test
        if not User.query.filter_by(username='user').first():
            user = User(
                username='user', 
                password=generate_password_hash('user123'), 
                is_admin=False
            )
            db.session.add(user)

        # Création des salles de démonstration (Fixtures)
        if not Room.query.first():
            salles = [
                Room(name='Salle Alpha', capacity=10, equipment='Projecteur, Tableau blanc'),
                Room(name='Salle Beta', capacity=4, equipment='Ecran TV, Machine à café'),
                Room(name='Amphithéâtre', capacity=50, equipment='Projecteur 4K, Micro, Visio, Sonorisation'),
                Room(name='Salle Créative', capacity=8, equipment='Post-its, Tableau interactif, Canapés')
            ]
            db.session.add_all(salles)
        
        db.session.commit()
        print("Base de données initialisée avec succès ! (Comptes: admin/admin123, user/user123)")

if __name__ == '__main__':
    init_database()