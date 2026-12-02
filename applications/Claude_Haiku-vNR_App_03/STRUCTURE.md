# Structure complète du projet SalleReserve

```
ProjetC/
│
├── 📄 README.md                    ← Documentation principale
├── 📄 INSTALLATION_RAPIDE.md       ← Installation en 5 minutes
├── 📄 SERVER_SETUP.md              ← Configuration serveur web
├── 📄 API_EXAMPLES.md              ← Exemples d'utilisation API
├── 📄 DEVELOPPEMENT.md             ← Guide de développement
├── 📄 .gitignore                   ← Fichiers ignorés Git
├── 📄 .env.example                 ← Variables d'environnement
├── 📄 docker-compose.yml           ← Stack Docker complet
│
├── 📁 backend/                     # API REST PHP
│   ├── 📄 Dockerfile               # Image Docker PHP
│   ├── 📄 nginx.conf               # Configuration Nginx
│   ├── 📄 .htaccess                # Réécriture d'URL Apache
│   │
│   ├── 📁 api/
│   │   └── 📄 index.php            # ⭐ Routeur principal de l'API
│   │
│   ├── 📁 config/
│   │   ├── 📄 database.php         # Connexion PostgreSQL
│   │   ├── 📄 cors.php             # Configuration CORS
│   │   └── 📄 session.php          # Gestion des sessions (cookies)
│   │
│   ├── 📁 models/
│   │   ├── 📄 User.php             # Modèle utilisateur
│   │   ├── 📄 Room.php             # Modèle salle
│   │   ├── 📄 Reservation.php      # Modèle réservation
│   │   └── 📄 CalendarSync.php     # Modèle synchronisation calendrier
│   │
│   ├── 📁 controllers/
│   │   ├── 📄 UserController.php            # Gestion des utilisateurs
│   │   ├── 📄 RoomController.php            # Gestion des salles
│   │   ├── 📄 ReservationController.php     # Gestion des réservations
│   │   └── 📄 CalendarSyncController.php    # Gestion calendriers
│   │
│   └── 📁 utils/
│       ├── 📄 Response.php         # Classe pour les réponses JSON
│       └── 📄 ICalendar.php        # Parseur iCalendar (RFC 5545)
│
├── 📁 frontend/                    # Application React
│   ├── 📄 package.json             # Dépendances npm
│   ├── 📄 vite.config.js           # Configuration Vite
│   ├── 📄 index.html               # Page HTML
│   │
│   └── 📁 src/
│       ├── 📄 App.jsx              # Composant principal
│       ├── 📄 main.jsx             # Point d'entrée
│       │
│       ├── 📁 pages/
│       │   ├── 📄 Home.jsx         # Page d'accueil
│       │   ├── 📄 Login.jsx        # Page connexion
│       │   ├── 📄 Register.jsx     # Page inscription
│       │   ├── 📄 Search.jsx       # Page recherche de salles
│       │   └── 📄 Dashboard.jsx    # Tableau de bord utilisateur
│       │
│       ├── 📁 components/
│       │   ├── 📄 Navigation.jsx   # Navigation barre
│       │   ├── 📄 SearchForm.jsx   # Formulaire de recherche
│       │   ├── 📄 RoomList.jsx     # Liste des salles
│       │   └── 📄 RoomCard.jsx     # Carte d'une salle
│       │
│       ├── 📁 context/
│       │   └── 📄 AuthContext.jsx  # Context d'authentification
│       │
│       ├── 📁 utils/
│       │   └── 📄 api.js           # Client Axios configuré
│       │
│       └── 📁 styles/
│           ├── 📄 index.css        # Styles globaux
│           ├── 📄 App.css          # Styles pour pages
│           ├── 📄 Search.css       # Styles page recherche
│           ├── 📄 Auth.css         # Styles pages auth
│           └── 📄 Dashboard.css    # Styles tableau de bord
│
└── 📁 database/
    └── 📄 schema.sql               # Schéma PostgreSQL complet
```

## Flux de données

### 1. Authentification
```
User → Register/Login Page
     ↓
   React (Register.jsx/Login.jsx)
     ↓
   API POST /auth/register ou /auth/login
     ↓
   PHP (UserController.php)
     ↓
   Database (users table)
     ↓
   Session créée (cookie PHPSESSID)
     ↓
   Stored dans AuthContext
```

### 2. Recherche de salles
```
User → Search Page
     ↓
   React (Search.jsx)
     ↓
   Formulaire (SearchForm.jsx)
     ↓
   API POST /rooms/available
     ↓
   PHP (RoomController.php)
     ↓
   Database (rooms + reservations tables)
     ↓
   Liste de salles disponibles
     ↓
   Affichage (RoomList.jsx + RoomCard.jsx)
```

### 3. Réservation
```
User → Clic "Réserver"
     ↓
   React (RoomCard.jsx)
     ↓
   API POST /reservations/create
     ↓
   PHP (ReservationController.php)
     ↓
   Vérification conflit (CalendarSync.php)
     ↓
   Insertion en database (reservations table)
     ↓
   Réponse de succès
     ↓
   Mise à jour du dashboard
```

### 4. Synchronisation calendrier iCal
```
User → Ajouter calendrier iCal
     ↓
   React (Dashboard.jsx)
     ↓
   API POST /calendar/add
     ↓
   PHP (CalendarSyncController.php)
     ↓
   Téléchargement fichier .ics depuis URL
     ↓
   Parse iCal (ICalendar.php)
     ↓
   Extraction des événements (VEVENT)
     ↓
   Insertion en database (synced_events table)
     ↓
   Affichage des événements
```

## Points clés de l'architecture

### Backend (PHP)
✅ **Architecture MVC**
- Modèles (Models/) - Logique métier
- Contrôleurs (Controllers/) - Traitement requêtes
- Routeur (api/index.php) - Dispatch requêtes

✅ **Sécurité**
- Sessions par cookies (HttpOnly)
- Mots de passe hashés (BCRYPT)
- Validation CORS
- Protection contre les attaques XSS

✅ **Extensibilité**
- Classes réutilisables
- Modèles suivent pattern Repository
- Utilitaires centralisés

### Frontend (React)
✅ **Modularité**
- Composants réutilisables
- Pages indépendantes
- Contexte pour l'authentification

✅ **Gestion d'état**
- React Context API (authentification)
- State local dans composants
- API calls via Axios

✅ **Responsive**
- CSS media queries
- Grid et Flexbox
- Mobile-friendly

### Base de données (PostgreSQL)
✅ **Structure**
- 6 tables principales
- Contraintes d'intégrité
- Indexes pour performance

✅ **Relations**
- FK: users → reservations
- FK: rooms → reservations
- FK: users → calendar_syncs
- FK: calendar_syncs → synced_events

## Déploiement

```
┌─────────────────────────────────────────┐
│          Production Server              │
├─────────────────────────────────────────┤
│  Nginx (port 80/443)                    │
│    ├─ Static files (React build)        │
│    └─ Proxy vers PHP-FPM (port 9000)    │
├─────────────────────────────────────────┤
│  PHP-FPM (port 9000)                    │
│    └─ API REST                          │
├─────────────────────────────────────────┤
│  PostgreSQL (port 5432)                 │
│    └─ Base de données                   │
└─────────────────────────────────────────┘
```

## Technos utilisées

| Élément | Tech | Version |
|---------|------|---------|
| Frontend | React | 18.2.0 |
| Build | Vite | 4.2.0 |
| HTTP Client | Axios | 1.3.0 |
| Routing | React Router | 6.8.0 |
| Backend | PHP | 8.0+ |
| Database | PostgreSQL | 12+ |
| Serveur | Nginx/Apache | Latest |
| Conteneur | Docker | Latest |

## Fichiers importants

### À modifier pour déploiement
1. `backend/config/database.php` - Paramètres DB
2. `backend/config/cors.php` - Domaines CORS
3. `backend/config/session.php` - Sécurité (secure=true)
4. `frontend/src/utils/api.js` - URL API en production
5. `.env` - Variables d'environnement

### À consulter
1. `README.md` - Documentation complète
2. `INSTALLATION_RAPIDE.md` - Setup rapide
3. `API_EXAMPLES.md` - Exemples API
4. `DEVELOPPEMENT.md` - Guide dev
5. `SERVER_SETUP.md` - Configuration serveur

## Prochaines étapes possibles

1. **Authentification avancée**
   - OAuth2 (Google, GitHub)
   - 2FA (Two-Factor Authentication)
   - Reset password par email

2. **Paiement**
   - Intégration Stripe
   - Facturation automatique
   - Historique des paiements

3. **Notifications**
   - Notifications email
   - Notifications push (PWA)
   - Webhooks pour événements

4. **Analytics**
   - Dashboard administrateur
   - Statistiques d'utilisation
   - Rapports de revenus

5. **Performance**
   - Caching Redis
   - CDN pour assets
   - Optimisation requêtes DB

---

✨ **Projet prêt à l'emploi et à développer!**
