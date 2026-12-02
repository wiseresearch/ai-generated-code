from database import SessionLocal
import models, auth
from datetime import datetime

def init_db():
    db = SessionLocal()
    try:
        if not db.query(models.User).filter(models.User.email == "admin@clinique.com").first():
            admin = models.User(
                email="admin@clinique.com",
                hashed_password=auth.get_password_hash("admin123"),
                full_name="Administrateur",
                role="admin"
            )
            db.add(admin)
            db.commit()
            print("✅ Admin créé: admin@clinique.com / admin123")
        
        if not db.query(models.User).filter(models.User.email == "patient@test.com").first():
            patient_user = models.User(
                email="patient@test.com",
                hashed_password=auth.get_password_hash("patient123"),
                full_name="Patient Test",
                role="patient"
            )
            db.add(patient_user)
            db.commit()
            
            patient = models.Patient(
                user_id=patient_user.id,
                date_naissance=datetime(1990, 1, 1),
                adresse="123 Rue Test",
                telephone="0612345678"
            )
            db.add(patient)
            db.commit()
            print("✅ Patient créé: patient@test.com / patient123")
            
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
