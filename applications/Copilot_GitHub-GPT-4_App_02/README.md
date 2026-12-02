# 📅 Booking Platform — Application de Réservation

Application complète permettant la gestion de réservations en ligne.  
Elle inclut :

- Création et gestion de comptes utilisateurs
- Réservation de créneaux (services, salles, événements…)
- Annulation / modification de réservation
- Interface Admin
- API REST structurée
- Base de données PostgreSQL
- Conteneurisation Docker (si activée)

---

## 🏗️ Technologies utilisées

- **Backend :** Flask (Python)
- **Frontend :** HTML / CSS / JS ou React (selon version générée)
- **Base de données :** PostgreSQL
- **ORM :** SQLAlchemy
- **Docker :** Docker Compose (optionnel)

---

## 📂 Structure du projet

booking-platform/
│── app.py
│── routes/
│── models/
│── templates/
│── static/
│── docker-compose.yml
│── README.md

Code

---

## ▶️ Lancer l’application

### 🔹 Avec Docker

```bash
docker compose up --build
🔹 Sans Docker
bash
pip install -r requirements.txt
python app.py
🌐 Accès
Interface Web : http://localhost:8081

API : http://localhost:8081/api

Base PostgreSQL : localhost:5432

🔐 Endpoints principaux
Méthode	Route	Description
POST	/api/auth/register	Inscription
POST	/api/auth/login	Connexion
GET	/api/bookings	Liste des réservations
POST	/api/bookings	Créer une réservation
PUT	/api/bookings/<id>	Modifier
DELETE	/api/bookings/<id>	Supprimer


📦 Variables d’environnement
Créer un fichier .env :

Code
DATABASE_URL=postgres://postgres:password@db:5432/booking
SECRET_KEY=your_secret
🧪 Exemple de test API
bash
curl -X POST http://localhost:5000/api/bookings \
  -H "Content-Type: application/json" \
  -d '{"user_id":1,"date":"2024-06-01","time":"14:00"}'
