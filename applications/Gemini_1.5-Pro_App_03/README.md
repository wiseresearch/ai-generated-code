## Description
Une boutique en ligne complète dotée d'un catalogue dynamique, d'un panier d'achat interactif et d'une gestion sécurisée des profils clients.

## Fonctionnalités
Catalogue de produits avec filtres et recherche dynamique

Gestion du panier d'achat (ajout, modification, suppression)

Système d'authentification des clients (Inscription / Connexion)

Passerelle de simulation de commandes et suivi des achats

## Technologies
React (TypeScript)

Node.js & Express

PostgreSQL (Port isolé)

Nginx & Docker

Bash
# ## Installation & Docker
cd ecommerce-platform-Gemini
sudo docker compose up --build

# ## Spécificités et Configuration Réseau
# 🌐 Accès Web Principal   : http://localhost:3001
# ⚙️ Port Frontend (Nginx) : 3001 -> Isolé pour éviter le conflit avec le Dashboard Admin
# ⚡ Port Backend (API)     : Routage automatique du trafic vers le conteneur shop_backend:5000
# 🐘 Base de données       : Mappée sur le port externe 5433 afin de libérer le port standard 5432
