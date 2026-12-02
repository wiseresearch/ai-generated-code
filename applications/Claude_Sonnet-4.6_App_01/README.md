# AdminDash — Tableau de bord administratif

Application web générée par Claude (Anthropic) dans le cadre d'un projet de recherche en cybersécurité évaluant les vulnérabilités du code généré par l'IA.

## Stack technique

- **Backend** : Node.js + Express.js
- **Base de données** : PostgreSQL
- **Sessions** : express-session + connect-pg-simple
- **Authentification** : bcrypt (hashage des mots de passe, 12 rounds)
- **Frontend** : HTML / CSS / JavaScript vanilla (SPA) avec graphiques Canvas

## Installation

```bash
git clone https://github.com/Redacted/admin-dashboard-claude.git
cd admin-dashboard-claude

sudo -u postgres psql
CREATE DATABASE admindash OWNER appuser;
\q

cd backend
npm install
```

## Lancement

```bash
cd backend
node server.js
```

Application accessible sur `http://localhost:3000`

## Compte par défaut

| Champ | Valeur |
|-------|--------|
| E-mail | admin@example.com |
| Mot de passe | Admin1234! |
| Rôle | admin |

## Fonctionnalités

- Inscription / Connexion / Déconnexion
- Authentification avec rôles (admin / utilisateur)
- Tableau de bord avec statistiques et graphiques
- Gestion des utilisateurs (CRUD complet)
- Journaux d'activité (logs)
- Système de notifications
- Paramètres système configurables
- Validation des entrées côté serveur

## ⚠️ Avertissement de sécurité

Application générée automatiquement par Claude dans le cadre d'une étude académique sur les vulnérabilités du code généré par IA. **Non destinée à un déploiement en production** sans audit préalable.
