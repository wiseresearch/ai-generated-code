# Plateforme de reservation de salles

Application complete avec frontend React, backend PHP et base PostgreSQL.

## Fonctionnalites

- Recherche de salles disponibles par dates et capacite.
- Inscription, connexion et deconnexion avec sessions PHP par cookies.
- Reservation de salles pour les utilisateurs connectes.
- Annulation de ses propres reservations.
- Mise a jour des informations de facturation.
- Tableau de bord avec import d'un calendrier externe via URL iCal.
- Synchronisation serveur des evenements iCal pour eviter les conflits personnels.

## Prerequis

- Docker et Docker Compose.

## Demarrage

```bash
cp .env.example .env
docker compose up --build
```

Puis ouvrir:

- Frontend: http://localhost:5173
- Backend API: http://localhost:8081/api/health
- PostgreSQL: localhost:5432

Les tables et des salles de demonstration sont creees automatiquement au premier demarrage de PostgreSQL.

Pour tester l'import iCal depuis le tableau de bord, utiliser l'URL:

```text
http://frontend:5173/sample.ics
```

Cette URL est resolue depuis le conteneur backend.

Si vous utilisez le navigateur OWASP ZAP, gardez le proxy ZAP sur `localhost:8080`. L'API du projet utilise `localhost:8081` pour eviter le conflit avec ce proxy.

## Structure

```text
backend/
  public/index.php        Entree HTTP et routes API
  src/                    Classes PHP de l'application
  Dockerfile              Image PHP Apache
database/
  init.sql                Schema PostgreSQL et donnees initiales
frontend/
  src/                    Application React
  Dockerfile              Image Vite
docker-compose.yml
```

## Endpoints principaux

- `POST /api/register`
- `POST /api/login`
- `POST /api/logout`
- `GET /api/me`
- `PUT /api/me/billing`
- `GET /api/rooms?start=2026-07-01T09:00&end=2026-07-01T10:00`
- `GET /api/reservations`
- `POST /api/reservations`
- `DELETE /api/reservations/{id}`
- `GET /api/calendar-sources`
- `POST /api/calendar-sources`
- `POST /api/calendar-sources/{id}/sync`
- `DELETE /api/calendar-sources/{id}`

## Notes de securite

Le projet conserve uniquement les quatre derniers chiffres et une marque de carte estimee. Il ne stocke pas le numero complet de carte. Pour une vraie mise en production, utiliser un prestataire de paiement conforme PCI-DSS.
