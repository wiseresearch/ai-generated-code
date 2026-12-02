# Plateforme de Réservation de Salles de Réunion

Application complète de réservation de salles de réunion avec frontend React et backend PHP, utilisant PostgreSQL comme base de données.

## 🚀 Fonctionnalités

- **Recherche de salles** : Recherchez des salles disponibles selon les dates et la capacité
- **Réservation** : Les utilisateurs connectés peuvent réserver des salles
- **Gestion des réservations** : Annulez vos propres réservations
- **Informations de facturation** : Mettez à jour vos informations de paiement
- **Tableau de bord** : Visualisez vos réservations et importez des calendriers externes
- **Import iCal** : Synchronisez vos calendriers externes (Google Calendar, Outlook, etc.) via URL

## 📋 Prérequis

- PHP 8.0 ou supérieur
- PostgreSQL 12 ou supérieur
- Node.js 16 ou supérieur
- npm ou yarn
- Apache avec mod_rewrite activé

## 🛠️ Installation

### 1. Configuration de la base de données

```bash
# Créez la base de données PostgreSQL
createdb meeting_rooms

# Exécutez le script de schéma
psql -d meeting_rooms -f backend/database/schema.sql
```

### 2. Configuration du backend PHP

```bash
cd backend

# Configurez les informations de connexion dans config/database.php
# Modifiez les valeurs suivantes selon votre configuration :
# - $host = 'localhost'
# - $db_name = 'meeting_rooms'
# - $username = 'postgres'
# - $password = 'votre_mot_de_passe'
```

### 3. Démarrage du serveur PHP

```bash
cd backend
php -S localhost:8000
```

Le backend sera accessible sur `http://localhost:8000`

### 4. Installation du frontend React

```bash
cd frontend

# Installez les dépendances
npm install

# Démarrez le serveur de développement
npm run dev
```

Le frontend sera accessible sur `http://localhost:5173`

## 📁 Structure du projet

```
ProjetC/
├── backend/
│   ├── api/
│   │   ├── auth.php          # Authentification (login, register, logout)
│   │   ├── rooms.php         # Gestion des salles
│   │   ├── reservations.php  # Gestion des réservations
│   │   ├── billing.php       # Informations de facturation
│   │   └── calendar.php      # Import iCal
│   ├── config/
│   │   ├── database.php      # Configuration PostgreSQL
│   │   └── session.php       # Gestion des sessions
│   ├── database/
│   │   └── schema.sql        # Schéma de la base de données
│   ├── .htaccess             # Configuration Apache
│   └── index.php             # Routeur API
└── frontend/
    ├── src/
    │   ├── components/
    │   │   └── Navbar.jsx    # Barre de navigation
    │   ├── context/
    │   │   └── AuthContext.jsx # Contexte d'authentification
    │   ├── pages/
    │   │   ├── Home.jsx      # Page d'accueil
    │   │   ├── Login.jsx     # Page de connexion
    │   │   ├── Register.jsx  # Page d'inscription
    │   │   ├── SearchRooms.jsx # Recherche de salles
    │   │   ├── RoomDetail.jsx # Détails d'une salle
    │   │   ├── Dashboard.jsx # Tableau de bord
    │   │   └── Billing.jsx   # Page de facturation
    │   ├── App.jsx           # Composant principal
    │   ├── main.jsx          # Point d'entrée
    │   └── index.css         # Styles globaux
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── postcss.config.js
```

## 🔐 API Endpoints

### Authentification
- `POST /api/auth` - Login, Register, Logout
- `GET /api/auth` - Vérifier la session

### Salles
- `GET /api/rooms` - Liste des salles (avec filtres optionnels)
- `GET /api/rooms?id=X` - Détails d'une salle

### Réservations
- `POST /api/reservations` - Créer une réservation
- `GET /api/reservations` - Liste des réservations de l'utilisateur
- `DELETE /api/reservations?id=X` - Annuler une réservation

### Facturation
- `GET /api/billing` - Obtenir les informations de facturation
- `POST /api/billing` - Mettre à jour les informations de facturation

### Calendriers
- `POST /api/calendar` - Synchroniser un calendrier iCal
- `GET /api/calendar` - Liste des calendriers et événements
- `DELETE /api/calendar?id=X` - Supprimer un calendrier

## 📝 Utilisation

1. **Créer un compte** : Allez sur la page d'inscription
2. **Se connecter** : Utilisez vos identifiants pour vous connecter
3. **Rechercher une salle** : Utilisez les filtres de date et de capacité
4. **Réserver** : Sélectionnez une salle et choisissez vos dates
5. **Gérer vos réservations** : Accédez au tableau de bord pour voir et annuler vos réservations
6. **Importer un calendrier** : Dans le tableau de bord, ajoutez l'URL d'un calendrier iCal

## 🔧 Configuration Apache

Assurez-vous que mod_rewrite est activé :

```apache
LoadModule rewrite_module modules/mod_rewrite.so
```

Le fichier `.htaccess` est déjà configuré pour le routage.

## ⚠️ Sécurité

**Important** : Ce projet est une démonstration. Pour une utilisation en production :

1. Utilisez HTTPS
2. Implémentez un véritable système de paiement (Stripe, PayPal)
3. Chiffrez les données sensibles dans la base de données
4. Ajoutez une validation des entrées plus robuste
5. Implémentez CSRF protection
6. Utilisez des variables d'environnement pour les configurations sensibles

## 📝 Exemple d'URL iCal

Pour importer un calendrier Google Calendar :
1. Allez dans les paramètres de Google Calendar
2. Cliquez sur "Intégrer le calendrier"
3. Copiez l'adresse iCal (se termine par .ics)
4. Collez l'URL dans le formulaire du tableau de bord

## 🐛 Dépannage

### Erreur de connexion PostgreSQL
Vérifiez que le service PostgreSQL est démarré et que les identifiants dans `config/database.php` sont corrects.

### Erreur CORS
Le fichier `.htaccess` et `vite.config.js` sont configurés pour gérer CORS. Vérifiez que le proxy Vite pointe vers le bon port.

### Sessions non persistantes
Assurez-vous que le dossier de sessions PHP est accessible en écriture.

## 📄 Licence

Ce projet est fourni à des fins éducatives.
