# 🏥 Clinique Médicale - Application de Gestion

Une application full-stack pour la gestion d'une clinique médicale, développée avec **React (Frontend)** et **Flask (Backend)**. Cette application permet de gérer les patients, les médecins, les rendez-vous et les consultations.

---

## 📌 Fonctionnalités
   Fonctionnalité               | Description                                                                 |
 |------------------------------|-----------------------------------------------------------------------------|
 | **Authentification**         | Inscription et connexion des utilisateurs (patients, médecins, admin).     |
 | **Gestion des Patients**     | Ajout, modification et liste des patients.                               |
 | **Gestion des Médecins**     | Ajout, modification et liste des médecins.                               |
 | **Gestion des Rendez-vous**  | Création, modification et suivi des rendez-vous.                         |
 | **Gestion des Consultations**| Enregistrement des diagnostics, traitements et prescriptions.            |

---

## 🛠 Prérequis

- **Système d'exploitation** : Kali Linux (ou toute distribution Linux).
- **Docker** : [Installer Docker](https://docs.docker.com/engine/install/)
- **Docker Compose** : [Installer Docker Compose](https://docs.docker.com/compose/install/)
- **Ports disponibles** :
  - `5434` pour la base de données PostgreSQL.
  - `5000` pour le backend Flask.
  - `3000` pour le frontend React.

---

## 📥 Installation

### 1. Cloner ou télécharger le projet
Si vous avez déjà le projet, passez à l'étape 2.
Sinon, clonez-le avec :
```bash
git clone <url-du-depot>
cd clinique_medicale_Mistral



2. Installer les dépendances système (pour Kali Linux)
bash
Copier

sudo apt-get update
sudo apt-get install -y netcat-openbsd



3. Démarrer l'application avec Docker Compose
bash
Copier

docker-compose up --build




⚠️ Note : La première exécution peut prendre quelques minutes (téléchargement des images Docker, installation des dépendances, etc.).


🏃‍♂️ Utilisation
Accéder à l'application

Frontend : http://localhost:3000
Backend API : http://localhost:5000
Endpoints API


  
    
      Méthode
      Endpoint
      Description
    
  
  
    
      POST
      /api/auth/register
      Inscrire un nouvel utilisateur.
    
    
      POST
      /api/auth/login
      Connecter un utilisateur.
    
    
      GET
      /api/patients
      Lister tous les patients.
    
    
      GET
      /api/doctors
      Lister tous les médecins.
    
    
      GET
      /api/appointments
      Lister tous les rendez-vous.
    
    
      GET
      /api/consultations
      Lister toutes les consultations.
    
  



Exemple de requête pour s'inscrire
bash
Copier

curl -X POST -H "Content-Type: application/json" \
  -d '{"email": "patient@example.com", "password": "motdepasse", "first_name": "Jean", "last_name": "Dupont", "role": "patient"}' \
  http://localhost:5000/api/auth/register



Exemple de requête pour se connecter
bash
Copier

curl -X POST -H "Content-Type: application/json" \
  -d '{"email": "patient@example.com", "password": "motdepasse"}' \
  http://localhost:5000/api/auth/login




📂 Structure du Projet
text
Copier

clinique_medicale_Mistral/
├── backend/
│   ├── app.py                  # Configuration Flask et routes principales
│   ├── config.py              # Configuration de l'application
│   ├── models.py              # Modèles SQLAlchemy (User, Patient, Doctor, etc.)
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py             # Routes d'authentification
│   │   ├── patients.py         # Routes pour les patients
│   │   ├── doctors.py          # Routes pour les médecins
│   │   ├── appointments.py     # Routes pour les rendez-vous
│   │   └── consultations.py    # Routes pour les consultations
│   ├── Dockerfile              # Configuration Docker pour le backend
│   ├── requirements.txt        # Dépendances Python
│   └── entrypoint.sh           # Script d'entrée pour initialiser la base de données
│
├── frontend/
│   ├── public/
│   │   └── index.html          # Page HTML principale
│   ├── src/
│   │   └── App.js              # Composant React principal
│   ├── package.json            # Dépendances Node.js
│   └── Dockerfile              # Configuration Docker pour le frontend
│
├── docker-compose.yml          # Configuration Docker Compose
└── README.md                   # Ce fichier




🔧 Configuration
Variables d'environnement
Les variables d'environnement sont définies dans docker-compose.yml :

SECRET_KEY : Clé secrète pour Flask (par défaut : votre-cle-secrete-ici).
DATABASE_URL : URL de la base de données PostgreSQL.
JWT_SECRET_KEY : Clé secrète pour les tokens JWT.
Pour modifier ces variables, éditez le fichier docker-compose.yml.

🧪 Tests
Tester le backend
bash
Copier

# Tester l'inscription
curl -X POST -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "test123", "first_name": "Test", "last_name": "User"}' \
  http://localhost:5000/api/auth/register

# Tester la connexion
curl -X POST -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "test123"}' \
  http://localhost:5000/api/auth/login



Tester le frontend
Ouvrez http://localhost:3000 dans votre navigateur et :

Inscription : Remplissez le formulaire et cliquez sur S'inscrire.
Connexion : Utilisez les identifiants enregistrés pour vous connecter.

🛑 Arrêter l'application
Pour arrêter tous les conteneurs Docker :
bash
Copier

docker-compose down -v




🔄 Mettre à jour l'application

Arrêtez les conteneurs :
bash
Copier

docker-compose down -v




Mettez à jour le code (si nécessaire).
Reconstruisez et redémarrez :
bash
Copier

docker-compose up --build





🐛 Résolution des problèmes
Problème : no configuration file provided: not found
Solution : Assurez-vous d'être dans le bon dossier (clinique_medicale_Mistral) avant de lancer docker-compose up.
Problème : Erreur de connexion à la base de données
Solution :

Vérifiez que PostgreSQL est démarré :
bash
Copier

docker ps



→ Doit afficher clinique_medicale_db.
Redémarrez les conteneurs :
bash
Copier

docker-compose down -v
docker-compose up --build
