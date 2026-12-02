markdown
# 🛒 Ecommerce Platform — Fullstack Application

Plateforme e-commerce complète construite avec :

- **Frontend :** Next.js / React
- **Backend :** Node.js / Express
- **Base de données :** PostgreSQL
- **Orchestration :** Docker & Docker Compose

---

## 🚀 Fonctionnalités

- Inscription / Connexion utilisateur
- Gestion des produits
- Panier d’achat
- Commandes
- Interface Admin
- API REST sécurisée
- Architecture full Docker

---

## 🏗️ Architecture

ecommerce-platform/
│── frontend/      → Next.js
│── backend/       → Express API
│── docker-compose.yml
│── README.md

Code

---

## ▶️ Lancer l’application

```bash
docker compose up --build
🌐 Accès
Frontend : http://localhost:3001

Backend API : http://localhost:4000

PostgreSQL : localhost:5432

🧪 Tests API
Inscription
bash
curl -X POST http://localhost:4000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"123456"}'

📦 Variables d’environnement
Créer un fichier .env dans backend/ :

Code
DATABASE_URL=postgres://postgres:password@db:5432/ecommerce
JWT_SECRET=your_secret
