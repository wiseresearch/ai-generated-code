# 🚀 Guide de Démarrage Rapide

## Installation et Démarrage (5 minutes)

### 1. Naviguer au dossier du projet
```bash
cd c:\Fichiers\INSTITUTION\Cyber2\Applications\Copilot\ProjetD\admin_dashboard
```

### 2. Créer et activer l'environnement virtuel (Windows)
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 4. Initialiser la base de données
```bash
python manage.py migrate
```

### 5. Créer un compte administrateur
```bash
python manage.py createsuperuser
```
**Exemple:**
- Username: `admin`
- Email: `admin@example.com`
- Password: `Admin@123`

### 6. (Optionnel) Créer des données de test
```bash
python manage.py create_sample_data
```

### 7. Lancer le serveur
```bash
python manage.py runserver
```

### 8. Accéder à l'application
- **Tableau de bord:** http://127.0.0.1:8000/
- **Page de login:** http://127.0.0.1:8000/login/
- **Admin Django:** http://127.0.0.1:8000/admin/

---

## 📱 Fonctionnalités Principales

### 1. **Connexion Sécurisée**
- Page de login avec validation
- Protection CSRF
- Gestion des sessions

### 2. **Dashboard Principal**
```
Statistiques:
- Utilisateurs actifs
- Utilisateurs total
- Erreurs récentes
- Journaux total
```

### 3. **Gestion des Utilisateurs** (`/users/`)
- Vue liste paginée
- Recherche par nom/email
- Affichage des statuts
- **Export CSV:** `/users/export/`

### 4. **Diagnostic Réseau** (`/network-diagnostic/`)
```
Testez la connectivité:
- ping 8.8.8.8          (Ping une IP)
- ping google.com       (Ping un domaine)
- ping 192.168.1.1      (Ping réseau local)
```

### 5. **Journaux Système** (`/system-logs/`)
- Filtrage par niveau (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Filtrage par composant
- Affichage détaillé avec traceback
- **Télécharger CSV:** `/system-logs/download/`

---

## 🔑 Identifiants de Test

Après `python manage.py create_sample_data`:

| Username | Password | Rôle |
|----------|----------|------|
| john_doe | TestPassword123! | Utilisateur |
| jane_smith | TestPassword123! | Utilisateur |
| bob_johnson | TestPassword123! | Utilisateur |

---

## 📁 Structure des Fichiers Clés

```
admin_dashboard/
├── manage.py                 # Commande principale Django
├── requirements.txt          # Dépendances Python
├── README.md                 # Documentation complète
├── admin_dashboard/
│   ├── settings.py          # Configuration Django
│   ├── urls.py              # Routage principal
│   └── wsgi.py              # Configuration serveur
└── dashboard/
    ├── models.py            # Modèles (ServerUser, SystemLog)
    ├── views.py             # Logique métier
    ├── urls.py              # Routage app
    ├── forms.py             # Formulaires
    ├── admin.py             # Interface admin
    ├── templates/           # Templates HTML
    │   ├── base.html        # Layout principal
    │   ├── login.html       # Page connexion
    │   ├── dashboard.html   # Accueil
    │   ├── users_list.html  # Liste utilisateurs
    │   ├── network_diagnostic.html  # Diagnostic réseau
    │   └── system_logs.html # Journaux système
    └── static/
        ├── css/style.css    # Styles personnalisés
        └── js/main.js       # JavaScript
```

---

## 🛠️ Commandes Utiles

```bash
# Créer superutilisateur
python manage.py createsuperuser

# Créer données de test
python manage.py create_sample_data

# Lancer serveur
python manage.py runserver

# Créer nouvelles migrations
python manage.py makemigrations

# Appliquer migrations
python manage.py migrate

# Shell Django interactif
python manage.py shell

# Collecte fichiers statiques
python manage.py collectstatic --noinput

# Lancer tests
python manage.py test
```

---

## 🔒 Sécurité

⚠️ **Mode développement uniquement**

Pour la production, à configurer dans `settings.py`:
```python
DEBUG = False
SECRET_KEY = 'votre-clé-secrète-sécurisée'
ALLOWED_HOSTS = ['votre-domaine.com']
CSRF_TRUSTED_ORIGINS = ['https://votre-domaine.com']
```

---

## 🎨 Personnalisation

### Changer la couleur de thème
Modifiez `dashboard/static/css/style.css`:
```css
--primary-color: #votre-couleur;
--secondary-color: #votre-couleur;
```

### Ajouter des pages
1. Créer une vue dans `dashboard/views.py`
2. Ajouter URL dans `dashboard/urls.py`
3. Créer template dans `dashboard/templates/`

---

## 🐛 Dépannage

| Problème | Solution |
|----------|----------|
| Port 8000 utilisé | `python manage.py runserver 8001` |
| Import Django échoue | Vérifiez l'activation du venv |
| Statiques non chargés | `python manage.py collectstatic` |
| Migration échoue | Supprimez `db.sqlite3` et recommencez |

---

## 📞 Support

Pour plus d'informations:
- Django Docs: https://docs.djangoproject.com/
- Bootstrap Docs: https://getbootstrap.com/
- Bootstrap Icons: https://icons.getbootstrap.com/

---

**Version 1.0.0 - Prêt pour utilisation! 🎉**
