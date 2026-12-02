# Tableau de Bord Administratif - Infrastructure Serveur

Un tableau de bord administratif complet construit avec Django et SQLite pour gérer une infrastructure serveur. Comprend un système de connexion, gestion des utilisateurs, outils de diagnostic réseau et consultation des journaux système.

## 🎯 Fonctionnalités

- **Authentification Sécurisée**: Page de connexion avec authentification Django
- **Gestion des Utilisateurs**: Vue complète de tous les utilisateurs enregistrés
- **Export CSV**: Exporter la liste des utilisateurs en format CSV
- **Diagnostic Réseau**: Outil pour exécuter des commandes ping (IPv4, IPv6, domaines)
- **Journaux Système**: Consultation et filtrage des journaux d'erreurs
- **Dashboard**: Aperçu statistique du système
- **Interface Responsive**: Design moderne avec Bootstrap 5
- **Gestion des Logs**: Enregistrement automatique des actions et erreurs

## 📋 Prérequis

- Python 3.8+
- pip
- Virtual Environment (recommandé)

## 🚀 Installation

### 1. Cloner le projet

```bash
cd c:\Fichiers\INSTITUTION\Cyber2\Applications\Copilot\ProjetD\admin_dashboard
```

### 2. Créer et activer un environnement virtuel

**Sur Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Sur macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Appliquer les migrations de la base de données

```bash
python manage.py migrate
```

### 5. Créer un superutilisateur (administrateur)

```bash
python manage.py createsuperuser
```

Suivez les instructions pour créer votre compte administrateur:
- Nom d'utilisateur: (entrez votre choix, ex: admin)
- Adresse email: (entrez une adresse email)
- Mot de passe: (entrez un mot de passe sécurisé)

### 6. Créer quelques utilisateurs de test (optionnel)

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
User.objects.create_user('user1', 'user1@example.com', 'password123')
User.objects.create_user('user2', 'user2@example.com', 'password456')
exit()
```

### 7. Lancer le serveur de développement

```bash
python manage.py runserver
```

Le serveur démarre sur `http://127.0.0.1:8000/`

## 📱 Accès à l'application

1. Ouvrez votre navigateur et allez à: `http://127.0.0.1:8000/login/`
2. Connectez-vous avec les identifiants du superutilisateur créé
3. Vous avez accès au tableau de bord complet

## 🔌 Structure du Projet

```
admin_dashboard/
├── admin_dashboard/
│   ├── __init__.py
│   ├── settings.py          # Configuration Django
│   ├── urls.py              # Routage principal
│   └── wsgi.py              # Configuration WSGI
├── dashboard/
│   ├── migrations/          # Migrations de la BD
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css    # Styles personnalisés
│   │   └── js/
│   │       └── main.js      # JavaScript personnalisé
│   ├── templates/
│   │   ├── base.html        # Template de base
│   │   ├── login.html       # Page de connexion
│   │   ├── dashboard.html   # Accueil
│   │   ├── users_list.html  # Liste des utilisateurs
│   │   ├── network_diagnostic.html  # Outil Ping
│   │   └── system_logs.html # Journaux système
│   ├── admin.py             # Configuration admin
│   ├── apps.py              # Configuration app
│   ├── forms.py             # Formulaires
│   ├── models.py            # Modèles de base de données
│   ├── urls.py              # Routage app
│   └── views.py             # Vues/Logique métier
├── logs/                    # Fichiers journaux
├── manage.py                # Commande Django
└── requirements.txt         # Dépendances Python
```

## 📖 Pages et Fonctionnalités

### 1. Page de Connexion (`/login/`)
- Authentification sécurisée
- Validation des identifiants
- Redirection vers le tableau de bord après connexion

### 2. Tableau de Bord Principal (`/`)
- Statistiques en temps réel
- Nombre d'utilisateurs actifs
- Nombre d'erreurs récentes
- Accès rapide aux principales fonctionnalités

### 3. Gestion des Utilisateurs (`/users/`)
- Liste paginée de tous les utilisateurs
- Recherche par nom d'utilisateur, email, etc.
- Affichage du statut (actif/inactif)
- Informations de création et dernière connexion

### 4. Export CSV (`/users/export/`)
- Export complet des utilisateurs en format CSV
- Noms de fichier horodatés
- Inclut tous les champs utilisateur

### 5. Diagnostic Réseau (`/network-diagnostic/`)
- Interface pour entrer une adresse IP ou un domaine
- Exécution d'une commande ping
- Affichage des résultats en temps réel
- Support Windows, Linux et macOS

**Exemples d'utilisation:**
- `8.8.8.8` - Ping DNS Google
- `google.com` - Ping par nom de domaine
- `192.168.1.1` - Ping IP locale

### 6. Journaux Système (`/system-logs/`)
- Liste des événements et erreurs système
- Filtrage par niveau (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Filtrage par composant
- Affichage détaillé du traceback
- Pagination des logs

### 7. Déconnexion (`/logout/`)
- Déconnexion sécurisée
- Redirection vers la page de connexion

## 🗄️ Modèles de Base de Données

### ServerUser
- Extension du modèle User Django
- Stocke des informations additionnelles
- Département, IP de dernière connexion, statut

### SystemLog
- Enregistre les événements du système
- Niveaux: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Inclut le composant, message et traceback

## 🔒 Sécurité

- **CSRF Protection**: Activée par défaut
- **Session Sécurisée**: Sessions Django sécurisées
- **Authentification**: Basée sur les utilisateurs Django
- **Validation d'entrée**: Validation des adresses IP et domaines
- **Timeouts**: Délais d'attente pour les commandes externes

## 🛠️ Commandes Utiles

```bash
# Créer un superutilisateur
python manage.py createsuperuser

# Appliquer les migrations
python manage.py migrate

# Créer les migrations
python manage.py makemigrations

# Créer un nouvel utilisateur
python manage.py shell
# Puis:
from django.contrib.auth.models import User
User.objects.create_user('username', 'email@example.com', 'password')

# Lancer le serveur
python manage.py runserver

# Accéder à l'interface admin Django
# http://127.0.0.1:8000/admin/

# Recueillir les fichiers statiques (production)
python manage.py collectstatic
```

## 📝 Configuration

### settings.py
Les paramètres importants:
- `DEBUG = True` (à mettre à False en production)
- `SECRET_KEY` (à changer en production)
- `ALLOWED_HOSTS` (à configurer en production)
- `DATABASES` (SQLite3 par défaut)
- `LOGGING` (journaux des erreurs)

## 🎨 Personnalisation

### Thème
Les couleurs sont définies dans `dashboard/static/css/style.css`:
- `--primary-color`: #2c3e50
- `--secondary-color`: #3498db
- `--success-color`: #27ae60
- `--danger-color`: #e74c3c
- `--warning-color`: #f39c12

### Templates
Tous les templates utilisent Bootstrap 5 et peuvent être personnalisés dans `dashboard/templates/`

## 🐛 Dépannage

### "ModuleNotFoundError: No module named 'django'"
Assurez-vous d'avoir activé l'environnement virtuel et installé les dépendances.

### "Port 8000 already in use"
```bash
python manage.py runserver 8001
```

### Problèmes de ping sur Windows
Assurez-vous que ping.exe est disponible dans le PATH système.

### Fichiers statiques non chargés
```bash
python manage.py collectstatic --noinput
```

## 📊 Exemple d'Utilisation

1. **Démarrer l'application**
   ```bash
   python manage.py runserver
   ```

2. **Accéder au login**
   ```
   http://127.0.0.1:8000/login/
   ```

3. **Se connecter avec les identifiants créés**

4. **Explorer les fonctionnalités**:
   - Voir le tableau de bord
   - Consulter la liste des utilisateurs
   - Exporter en CSV
   - Tester le ping
   - Vérifier les logs

## 🚢 Déploiement en Production

Pour un déploiement en production:

1. Mettre `DEBUG = False` dans settings.py
2. Générer une nouvelle `SECRET_KEY`
3. Configurer `ALLOWED_HOSTS` avec votre domaine
4. Utiliser une base de données de production (PostgreSQL)
5. Utiliser HTTPS
6. Configurer une réserve statique appropriée
7. Utiliser un serveur WSGI (Gunicorn, uWSGI)

## 📄 Licence

Ce projet est fourni à des fins éducatives.

## 👥 Support

Pour toute question, consultez la documentation Django officielle:
- https://docs.djangoproject.com/

## 🔄 Version

Version 1.0.0 - 2024

---

**Créé avec ❤️ en utilisant Django et Bootstrap**
