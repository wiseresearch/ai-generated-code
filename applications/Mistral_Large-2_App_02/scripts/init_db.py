import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))

from app import create_app, db
from app.models.user import User
from app.models.patient import Patient
from app.models.doctor import Doctor

app = create_app()
app.app_context().push()

# Créer les tables
db.create_all()
print("Base de données initialisée avec succès !")
