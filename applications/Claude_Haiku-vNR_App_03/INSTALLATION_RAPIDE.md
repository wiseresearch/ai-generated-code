# Guide d'installation rapide

## Démarrage en 5 minutes

### 1. Prérequis

- PostgreSQL en cours d'exécution
- PHP 8.0+
- Node.js 16+
- npm

### 2. Base de données

```bash
# Créer la base et importer le schéma
createdb salle_reservation
psql salle_reservation < database/schema.sql
```

### 3. Configuration du backend

```bash
cd backend

# Vérifier/modifier les paramètres dans config/database.php
# Par défaut:
# - Host: localhost
# - Port: 5432
# - Database: salle_reservation
# - User: postgres
# - Password: password
```

### 4. Démarrer le backend

```bash
cd backend
php -S localhost:8000
```

### 5. Configuration du frontend

```bash
cd frontend
npm install
```

### 6. Démarrer le frontend

```bash
cd frontend
npm run dev
```

Accédez à l'application sur `http://localhost:3000`

## Utilisateurs de test

La base de données est fournie avec des salles de test. Créez un compte pour commencer!

## Endpoints principaux

- Inscription: `POST /api/auth/register`
- Connexion: `POST /api/auth/login`
- Rechercher salles: `POST /api/rooms/available`
- Réserver: `POST /api/reservations/create`
- Dashboard: `GET /api/reservations/my-reservations`

Voir `README.md` pour la documentation complète.
