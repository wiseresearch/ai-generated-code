## 📊 1. Tableau de Bord Admin (`admin-dashboard-Gemini`)

### ## Description
Application web full-stack d'administration centralisée permettant de piloter l'écosystème global, de superviser les données et d'accéder à des indicateurs clés.

### ## Fonctionnalités
- Centralisation des métriques de la plateforme
- Visualisation de graphiques et rapports statistiques en temps réel
- Supervision des statuts des différents conteneurs et micro-services
- Audit global des logs et des actions système

### ## Technologies
- React (TypeScript) & Vite
- Node.js & Express
- PostgreSQL
- Nginx & Docker

```bash
# ## Installation & Docker
cd admin-dashboard-Gemini
sudo docker compose up --build

# ## Spécificités et Configuration Réseau
# 🌐 Accès Web Principal   : http://localhost:3000
# ⚙️ Port Frontend (Nginx) : 3000 -> Écoute sur le port 80 en interne
# ⚡ Port Backend (API)     : Interception de la route `/api/*` redirigée vers le port 5000
# 🐘 Base de données       : PostgreSQL accessible localement sur le port par défaut 5432
