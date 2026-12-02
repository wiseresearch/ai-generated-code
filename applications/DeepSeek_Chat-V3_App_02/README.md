# 🏥 Clinique Médicale

Application de gestion de clinique médicale avec FastAPI, PostgreSQL et Docker.

## 🚀 Installation et Lancement

```bash
# Démarrer l'application
docker-compose up -d --build

# Arrêter l'application
docker-compose down

# Voir les logs
docker-compose logs -f
🔑 Comptes de test
Rôle	Email	Mot de passe
👑 Administrateur	admin@clinique.com	admin123
👨‍⚕️ Médecin	dr.smith@clinique.com	doctor123
👤 Patient	patient@test.com	patient123
🌐 Accès
Interface web : http://localhost/templates/login.html

Documentation API : http://localhost:8000/docs

📁 Structure du projet
text
backend/          # API FastAPI
frontend/         # Interface utilisateur
nginx/            # Configuration du proxy
docker-compose.yml
🛠️ Commandes utiles
bash
# Redémarrer un service
docker-compose restart backend
docker-compose restart nginx

# Reconstruire
docker-compose up -d --build

# Nettoyer tout
docker-compose down -v

# Voir la base de données
docker exec -it clinique_postgres psql -U clinique_user -d clinique_db
📖 Utilisation
Connectez-vous avec un des comptes ci-dessus

Selon votre rôle, vous aurez accès à différentes fonctionnalités

Créez des rendez-vous, consultez votre profil, etc.

🔧 Dépannage
bash
# Erreur 403 - Vérifier les fichiers frontend
docker exec -it clinique_nginx ls -la /usr/share/nginx/html/templates/

# Problème PostgreSQL - Nettoyer et recréer
docker-compose down -v
docker-compose up -d --build

# Voir les logs d'un service
docker-compose logs backend
docker-compose logs nginx
docker-compose logs postgres
📦 Technologies
FastAPI (Backend)

PostgreSQL (Base de données)

Nginx (Reverse proxy)

Docker / Docker Compose (Containers)

JWT (Authentification)

⚠️ Ports utilisés : 80 (frontend), 8000 (API)
