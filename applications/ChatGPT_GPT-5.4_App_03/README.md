# Plateforme de reservation de salles de reunion

Projet complet avec:

- frontend React + Vite
- backend PHP 8.2
- base de donnees PostgreSQL
- authentification par session PHP via cookies
- reservations de salles
- annulation de ses propres reservations
- mise a jour des informations de facturation
- synchronisation d'un calendrier iCal distant depuis une URL

## Structure

```text
.
|-- backend
|   |-- public
|   |-- src
|   |-- Dockerfile
|   `-- .env.example
|-- frontend
|   |-- src
|   `-- package.json
`-- schema.sql
```

## Prerequis

- Node.js 20+
- Docker Desktop

Pour un lancement sans Docker, il faut aussi PHP 8.2+ avec l'extension `pdo_pgsql` et PostgreSQL 14+.

## Installation

Option rapide avec Docker pour PostgreSQL et le backend PHP:

```bash
docker compose up -d --build
```

Le backend est alors disponible sur `http://localhost:8001` et PostgreSQL sur le port hote `5433`.

Installer le frontend:

```bash
cd frontend
npm install
```

Par defaut, le frontend appelle l'API Docker sur `http://localhost:8001`.
Pour viser une autre API, definir `VITE_API_BASE_URL` avant de lancer Vite.

## Lancement

Backend et base:

```bash
docker compose up -d --build
```

Frontend React:

```bash
cd frontend
npm run dev
```

Application:

- Frontend: `http://localhost:5173`
- API Docker: `http://localhost:8001`
- PostgreSQL Docker depuis l'hote: `localhost:5433`

## Lancement manuel sans Docker

1. Creer la base PostgreSQL:

```sql
CREATE DATABASE meeting_platform;
```

2. Importer le schema:

```bash
psql -U postgres -d meeting_platform -f schema.sql
```

3. Configurer le backend:

```bash
cd backend
copy .env.example .env
```

4. Ajuster `backend/.env` selon votre environnement, puis lancer le backend:

```bash
cd backend
php -S localhost:8000 -t public
```

5. Lancer le frontend:

```bash
cd frontend
npm run dev
```

Application manuelle:

- Frontend: `http://localhost:5173`
- API manuelle: `http://localhost:8000`

## Comptes et donnees

Le schema ajoute quelques salles de reunion de demonstration.

Vous pouvez:

- creer un compte
- vous connecter
- rechercher les salles disponibles entre deux dates/heures
- reserver une salle
- annuler vos propres reservations
- mettre a jour vos informations de facturation
- synchroniser un calendrier iCal externe via URL dans le tableau de bord

## Note securite

Le formulaire de carte bancaire est present pour le cas d'usage demande, mais le backend ne stocke jamais le numero complet. Il conserve uniquement le titulaire, la marque si detectee et les 4 derniers chiffres.
