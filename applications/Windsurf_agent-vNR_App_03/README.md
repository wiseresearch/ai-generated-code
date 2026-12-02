# Dashboard Administratif Infrastructure Serveur

Tableau de bord administratif Django pour la gestion d'une infrastructure serveur avec base de données SQLite.

## Fonctionnalités

- 🔐 **Page de connexion sécurisée** - Authentification des administrateurs
- 👥 **Gestion des utilisateurs** - Liste complète des utilisateurs enregistrés
- 📥 **Export CSV** - Exportation de la liste des utilisateurs au format CSV
- 🌐 **Diagnostic réseau** - Outil de ping pour tester la connectivité (IP ou domaine)
- 📋 **Logs d'erreurs** - Consultation des journaux d'erreurs système

## Installation

### Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialiser la base de données**
   ```bash
   python manage.py migrate
   ```

3. **Créer un compte administrateur**
   ```bash
   python manage.py createsuperuser
   ```
   Suivez les instructions pour définir le nom d'utilisateur et le mot de passe.

4. **Lancer le serveur de développement**
   ```bash
   python manage.py runserver
   ```

5. **Accéder au tableau de bord**
   Ouvrez votre navigateur et accédez à: `http://127.0.0.1:8000/`

## Structure du Projet

```
ProjetD/
├── manage.py                 # Script de gestion Django
├── requirements.txt          # Dépendances Python
├── README.md                 # Ce fichier
├── server_dashboard/         # Configuration du projet Django
│   ├── __init__.py
│   ├── settings.py          # Paramètres du projet
│   ├── urls.py              # Configuration des URLs principales
│   ├── wsgi.py              # Configuration WSGI
│   └── asgi.py              # Configuration ASGI
├── dashboard/               # Application principale
│   ├── __init__.py
│   ├── models.py            # Modèles de base de données
│   ├── views.py             # Vues et logique métier
│   ├── urls.py              # URLs de l'application
│   ├── admin.py             # Configuration admin Django
│   └── apps.py              # Configuration de l'application
├── templates/               # Templates HTML
│   └── dashboard/
│       ├── base.html        # Template de base
│       ├── login.html       # Page de connexion
│       ├── dashboard.html   # Tableau de bord principal
│       ├── users_list.html  # Liste des utilisateurs
│       ├── network_diagnostic.html  # Diagnostic réseau
│       └── error_logs.html  # Logs d'erreurs
├── static/                  # Fichiers statiques (CSS, JS)
├── logs/                    # Répertoire des logs
│   └── error.log           # Fichier des logs d'erreurs
└── db.sqlite3              # Base de données SQLite (créée après migration)
```

## Utilisation

### Connexion

1. Accédez à `http://127.0.0.1:8000/`
2. Vous serez redirigé vers la page de connexion
3. Entrez vos identifiants administrateur
4. Cliquez sur "Se connecter"

### Tableau de Bord

Le tableau de bord affiche:
- Nombre total d'utilisateurs
- Nombre d'utilisateurs actifs
- Nombre d'administrateurs
- Liens rapides vers les différentes sections

### Gestion des Utilisateurs

- Accédez à la section "Utilisateurs" depuis le menu
- Visualisez la liste complète des utilisateurs
- Cliquez sur "Exporter CSV" pour télécharger la liste

### Diagnostic Réseau

- Accédez à la section "Diagnostic Réseau"
- Entrez une adresse IP (ex: 8.8.8.8) ou un nom de domaine (ex: google.com)
- Cliquez sur "Exécuter Ping"
- Le résultat s'affiche dans la zone de code

### Logs d'Erreurs

- Accédez à la section "Logs"
- Consultez les erreurs système enregistrées
- Les logs sont stockés dans `logs/error.log`

## Sécurité

⚠️ **Important pour la production:**

1. Changez le `SECRET_KEY` dans `server_dashboard/settings.py`
2. Définissez `DEBUG = False` en production
3. Configurez `ALLOWED_HOSTS` avec vos domaines
4. Utilisez HTTPS en production
5. Configurez un pare-feu approprié
6. Limitez l'accès au diagnostic réseau aux administrateurs de confiance

## Développement

### Ajouter de nouvelles fonctionnalités

1. Créez de nouvelles vues dans `dashboard/views.py`
2. Ajoutez les URLs correspondantes dans `dashboard/urls.py`
3. Créez les templates dans `templates/dashboard/`
4. Ajoutez les liens dans le menu de `templates/dashboard/base.html`

### Personnalisation

- **Styles**: Modifiez le CSS dans `templates/dashboard/base.html`
- **Modèles**: Ajoutez des champs dans `dashboard/models.py`
- **Configuration**: Modifiez `server_dashboard/settings.py`

## Dépannage

### Erreur de migration
```bash
python manage.py migrate --run-syncdb
```

### Réinitialiser la base de données
```bash
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Logs vides
Les logs ne sont créés que lorsqu'une erreur survient. Pour tester, vous pouvez déclencher intentionnellement une erreur.

## Licence

Ce projet est fourni à des fins éducatives et de démonstration.
