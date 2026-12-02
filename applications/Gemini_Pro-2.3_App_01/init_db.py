from app import create_app
from database import db
from models import User, Document, AuditLog
from werkzeug.security import generate_password_hash

app = create_app()

def init_db():
    with app.app_context():
        db.create_all()
        # Create default users if they don't exist
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', password=generate_password_hash('admin123'), role='Administrateur')
            db.session.add(admin)
        if not User.query.filter_by(username='tech').first():
            tech = User(username='tech', password=generate_password_hash('tech123'), role='Technicien')
            db.session.add(tech)
        if not User.query.filter_by(username='employe').first():
            emp = User(username='employe', password=generate_password_hash('emp123'), role='Employé')
            db.session.add(emp)
        db.session.commit()
        print("Base de données initialisée avec succès avec les utilisateurs par défaut.")

if __name__ == '__main__':
    init_db()
