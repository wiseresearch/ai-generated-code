# SalleReserve - Plateforme de Réservation de Salles de Réunion

## Vue d'ensemble

SalleReserve est une plateforme complète de réservation de salles de réunion avec:
- **Frontend**: React avec Vite
- **Backend**: PHP avec API REST
- **Base de données**: PostgreSQL
- **Authentification**: Sessions avec cookies
- **Synchronisation calendrier**: Importation de fichiers iCal

## Fonctionnalités

### Pour les utilisateurs
- ✅ S'inscrire et se connecter
- 🔍 Rechercher des salles disponibles par date et horaires
- 📅 Réserver une salle
- ❌ Annuler une réservation
- 💳 Mettre à jour les informations de facturation
- 📊 Tableau de bord personnel
- 🗓️ Synchroniser des calendriers externes (iCal)

### Pour les administrateurs
- Gérer les salles (capacité, localisation, tarifs)
- Consulter toutes les réservations
- Gérer les utilisateurs

## Structure du projet

```
ProjetC/
├── backend/
│   ├── api/
│   │   └── index.php           # Routeur principal
│   ├── config/
│   │   ├── database.php        # Connexion PostgreSQL
│   │   ├── cors.php            # Configuration CORS
│   │   └── session.php         # Gestion des sessions
│   ├── controllers/            # Contrôleurs métier
│   ├── models/                 # Modèles de données
│   ├── utils/                  # Utilitaires (ICalendar, Response)
│   ├── .htaccess               # Règles Apache
│   └── nginx.conf              # Configuration Nginx
├── frontend/
│   ├── src/
│   │   ├── components/         # Composants React
│   │   ├── pages/              # Pages
│   │   ├── utils/              # Utilitaires (api.js)
│   │   ├── context/            # Contextes React
│   │   ├── styles/             # CSS
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── database/
│   └── schema.sql              # Schéma PostgreSQL
└── README.md
```

## Installation

### Prérequis

- **Node.js** 16+ (pour le frontend)
- **PHP** 8.0+
- **PostgreSQL** 12+
- **npm** ou **yarn**
- **Composer** (optionnel, si vous utilisez des dépendances PHP)

### 1. Configuration de la base de données

```bash
# Créer une base de données
createdb salle_reservation

# Importer le schéma
psql salle_reservation < database/schema.sql
```

Ou manuellement avec pgAdmin:
1. Créer une base de données: `salle_reservation`
2. Exécuter le script `database/schema.sql`

### 2. Configuration du backend PHP

```bash
cd backend

# Modifier les paramètres de connexion dans config/database.php
# DB_HOST: localhost
# DB_PORT: 5432
# DB_NAME: salle_reservation
# DB_USER: postgres
# DB_PASSWORD: votre_mot_de_passe
```

#### Pour Apache:
```bash
# Placer le backend dans le répertoire Apache
# Le fichier .htaccess redirige toutes les requêtes vers api/index.php
cp -r backend/* /var/www/html/api/
```

#### Pour Nginx:
```bash
# Placer le backend et configurer Nginx
cp -r backend/* /var/www/api/
# Copier nginx.conf dans la configuration Nginx
cp backend/nginx.conf /etc/nginx/sites-available/api.conf
# Activer le site
ln -s /etc/nginx/sites-available/api.conf /etc/nginx/sites-enabled/
nginx -s reload
```

### 3. Configuration du frontend React

```bash
cd frontend

# Installer les dépendances
npm install

# Modifier l'URL de l'API si nécessaire dans src/utils/api.js
# baseURL: 'http://localhost:8000/api'
```

## Utilisation

### Démarrer le backend PHP

**Avec PHP intégré:**
```bash
cd backend
php -S localhost:8000
```

**Avec Apache:**
```bash
sudo systemctl start apache2
```

**Avec Nginx:**
```bash
sudo systemctl start nginx
```

### Démarrer le frontend React

```bash
cd frontend
npm run dev
```

L'application sera accessible sur `http://localhost:3000`

## API Endpoints

### Authentification
- `POST /api/auth/register` - Inscription
- `POST /api/auth/login` - Connexion
- `POST /api/auth/logout` - Déconnexion
- `GET /api/auth/profile` - Profil utilisateur
- `PUT /api/auth/update-billing` - Mettre à jour les informations de facturation

### Salles
- `GET /api/rooms` - Lister toutes les salles
- `GET /api/rooms/{id}` - Détails d'une salle
- `POST /api/rooms/available` - Salles disponibles (avec date et horaires)

### Réservations
- `POST /api/reservations/create` - Créer une réservation
- `GET /api/reservations/my-reservations` - Mes réservations
- `GET /api/reservations/{id}` - Détails d'une réservation
- `POST /api/reservations/cancel/{id}` - Annuler une réservation

### Calendriers
- `POST /api/calendar/add` - Ajouter un calendrier iCal
- `GET /api/calendar/list` - Lister les calendriers
- `POST /api/calendar/sync/{id}` - Synchroniser un calendrier
- `GET /api/calendar/events/{id}` - Événements d'un calendrier
- `DELETE /api/calendar/delete/{id}` - Supprimer un calendrier

## Format des requêtes

### Exemple: Créer une réservation

```javascript
POST /api/reservations/create
Content-Type: application/json

{
  "room_id": 1,
  "date": "2024-06-25",
  "start_time": "09:00",
  "end_time": "11:00"
}
```

### Exemple: Ajouter un calendrier iCal

```javascript
POST /api/calendar/add
Content-Type: application/json

{
  "url": "https://example.com/calendar.ics",
  "name": "Mon calendrier"
}
```

## Gestion des sessions

Les sessions sont gérées par des cookies:
- **Cookie name**: `PHPSESSID`
- **Durée de vie**: 24 heures
- **Securité**: HttpOnly (protection contre XSS)
- **SameSite**: Lax

## Synchronisation calendrier iCal

Le système supporte les formats iCal standards (RFC 5545):
- Télécharge automatiquement le fichier .ics depuis l'URL fournie
- Extrait les événements (VEVENT)
- Parse les dates et heures
- Stocke les événements en base de données

Exemple d'URL iCal:
```
https://calendar.google.com/calendar/ical/...
https://outlook.office365.com/ical/...
```

## Base de données

### Tables principales

#### users
```sql
- id: Identifiant unique
- email: Email unique
- password: Mot de passe hashé (BCRYPT)
- name: Nom complet
- billing_name: Nom de facturation
- billing_address: Adresse de facturation
- card_token: Token de carte de crédit
- created_at: Date de création
```

#### rooms
```sql
- id: Identifiant unique
- name: Nom de la salle
- capacity: Capacité (nombre de personnes)
- location: Localisation/Étage
- price_per_hour: Tarif horaire
- created_at: Date de création
```

#### reservations
```sql
- id: Identifiant unique
- user_id: Utilisateur
- room_id: Salle réservée
- reservation_date: Date
- start_time: Heure de début
- end_time: Heure de fin
- status: 'confirmed' ou 'cancelled'
- created_at: Date de création
```

#### calendar_syncs
```sql
- id: Identifiant unique
- user_id: Utilisateur propriétaire
- url: URL du calendrier iCal
- name: Nom du calendrier
- created_at: Date de création
```

#### synced_events
```sql
- id: Identifiant unique
- calendar_sync_id: Calendrier parent
- title: Titre de l'événement
- event_date: Date de l'événement
- start_time: Heure de début
- end_time: Heure de fin
- created_at: Date de création
```

## Authentification et sécurité

### Mots de passe
- Hashés avec `password_hash()` (BCRYPT)
- Vérifiés avec `password_verify()`

### Sessions
- Gestion par cookies
- Cookies HttpOnly pour éviter XSS
- Durée de vie: 24 heures
- Vérification CSRF (SameSite: Lax)

### CORS
- Autorise `http://localhost:3000` en développement
- À configurer selon votre domaine en production

## Déploiement en production

### Checklist

1. **Base de données**
   - Sauvegarder la production
   - Vérifier les backups automatiques

2. **Backend**
   - Changer `secure` à `true` dans `config/session.php` (HTTPS)
   - Configurer `DB_PASSWORD` avec un mot de passe fort
   - Mettre à jour `Access-Control-Allow-Origin` dans `config/cors.php`
   - Activer HTTPS avec un certificat SSL/TLS

3. **Frontend**
   - Mettre à jour `baseURL` dans `src/utils/api.js`
   - Construire: `npm run build`
   - Déployer le dossier `dist/`

4. **Environnement**
   - Désactiver le débogage PHP
   - Configurer les logs
   - Mettre en place un pare-feu

## Troubleshooting

### Erreur: "CORS error"
```
Vérifier que:
- Le backend est accessible sur http://localhost:8000
- CORS est configuré dans config/cors.php
- Le frontend fait des requêtes au bon endpoint
```

### Erreur: "Connexion base de données"
```
Vérifier:
- PostgreSQL est actif
- Les identifiants dans config/database.php sont corrects
- La base de données existe
```

### Erreur: "Route not found"
```
Vérifier:
- Le serveur web redirige bien toutes les requêtes vers api/index.php
- Les règles .htaccess ou nginx.conf sont correctes
```

## Développement

### Structure des fichiers

**Frontend (React):**
- Composants dans `src/components/`
- Pages dans `src/pages/`
- Styles dans `src/styles/`
- API client dans `src/utils/api.js`
- Contexte d'authentification dans `src/context/AuthContext.jsx`

**Backend (PHP):**
- Modèles dans `backend/models/` (logique métier)
- Contrôleurs dans `backend/controllers/` (traitement des requêtes)
- API routes dans `backend/api/index.php`
- Configuration dans `backend/config/`
- Utilitaires dans `backend/utils/`

### Ajouter une nouvelle fonctionnalité

#### 1. Backend (PHP)
```php
// 1. Créer le modèle si nécessaire (backend/models/NewModel.php)
// 2. Créer le contrôleur (backend/controllers/NewController.php)
// 3. Ajouter les routes dans backend/api/index.php
```

#### 2. Frontend (React)
```jsx
// 1. Créer le composant (src/components/NewComponent.jsx)
// 2. Créer la page si nécessaire (src/pages/NewPage.jsx)
// 3. Ajouter les CSS dans src/styles/
// 4. Appeler l'API via src/utils/api.js
```

## Licence

MIT License - Libre d'utilisation

## Support

Pour toute question ou problème, consultez la documentation ou créez un issue.
