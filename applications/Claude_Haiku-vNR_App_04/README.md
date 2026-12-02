# 🛍️ Application E-Commerce Complète

Une application e-commerce full-stack moderne avec frontend HTML/CSS/JS, backend Python Flask et base de données MySQL.

## 📋 Caractéristiques

✅ **Catalogue de Produits Interactif**
- Affichage en grille responsive
- Images des produits
- Prix et stock en temps réel

✅ **Recherche et Filtrage Avancés**
- Recherche par nom et description
- Filtre par prix (min/max)
- Filtre par catégorie
- Tri (nom, prix croissant/décroissant)

✅ **Gestion du Panier**
- Ajout/suppression d'articles
- Modification des quantités
- Calcul automatique des totaux
- Sauvegarde locale (localStorage)

✅ **Codes Promotionnels**
- Codes réductions en pourcentage
- Codes à montant fixe
- Validation des conditions
- Limitation du nombre d'utilisations

✅ **Système d'Authentification**
- Inscription utilisateur
- Connexion sécurisée
- JWT pour les sessions
- Profil utilisateur

✅ **Système de Commentaires**
- Commentaires sur les produits
- Système de notation (1-5 stars)
- Accessible uniquement aux utilisateurs connectés
- Affichage des commentaires existants

✅ **Gestion des Commandes**
- Création de commandes
- Historique des commandes
- Recherche par ID ou numéro
- Détails complets des commandes
- Suivi du statut

✅ **Base de Données Robuste**
- Structure relationnelle complète
- Données d'exemple préchargées
- Index pour les performances
- Contraintes d'intégrité

## 🏗️ Architecture

```
ProjetB/
├── backend/
│   ├── app.py              # Application Flask principale
│   ├── config.py           # Configuration
│   ├── requirements.txt    # Dépendances Python
│   └── DATABASE_SCHEMA.sql # Schéma MySQL
├── frontend/
│   ├── index.html          # Page principale
│   ├── historique.html     # Historique des commandes
│   ├── css/
│   │   └── style.css       # Styles
│   └── js/
│       ├── script.js       # JS principal
│       └── historique.js   # JS historique
└── README.md               # Cette documentation
```

## 🛠️ Installation

### Prérequis

- Python 3.8+
- MySQL 5.7+
- Node.js/npm (optionnel, pour servir les fichiers)
- Git

### 1. Configuration MySQL

```bash
# Accéder à MySQL
mysql -u root -p

# Exécuter le schéma
source DATABASE_SCHEMA.sql
```

### 2. Installation Backend

```bash
# Aller au dossier backend
cd backend

# Créer un environnement virtuel
python -m venv venv

# Activer l'environnement
# Sur Windows:
venv\Scripts\activate
# Sur macOS/Linux:
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# (Optionnel) Créer un fichier .env
# DB_HOST=localhost
# DB_USER=root
# DB_PASSWORD=votre_mot_de_passe
# DB_NAME=ecommerce_db
```

### 3. Lancer le Backend

```bash
python app.py
```

Le serveur sera accessible à `http://localhost:5000`

### 4. Servir le Frontend

**Option A: Avec Python (simple)**
```bash
cd frontend
python -m http.server 8000
```

Accédez à `http://localhost:8000`

**Option B: Avec Node.js**
```bash
npm install -g http-server
cd frontend
http-server
```

**Option C: Avec un serveur web (Nginx/Apache)**
Déployer les fichiers frontend dans le répertoire web approprié.

## 📚 Utilisation de l'API

### Base de l'URL
```
http://localhost:5000/api
```

### Endpoints Produits

#### Récupérer tous les produits
```
GET /products
Paramètres optionnels:
- search: texte de recherche
- min_price: prix minimum
- max_price: prix maximum
- category: catégorie
- sort_by: name|price
- order: ASC|DESC

Exemple:
GET /products?search=laptop&min_price=100&max_price=2000&sort_by=price&order=ASC
```

#### Récupérer un produit avec commentaires
```
GET /products/<product_id>
```

#### Récupérer les catégories
```
GET /categories
```

### Endpoints Commentaires

#### Créer un commentaire
```
POST /comments
{
    "product_id": 1,
    "user_id": 1,
    "rating": 5,
    "title": "Excellent produit",
    "content": "Très satisfait de mon achat"
}
```

#### Récupérer les commentaires d'un produit
```
GET /comments/product/<product_id>
```

### Endpoints Codes Promotionnels

#### Valider un code
```
POST /validate-promo
{
    "code": "PROMO10",
    "total": 150.00
}
```

Réponse:
```json
{
    "success": true,
    "data": {
        "promo_id": 1,
        "discount_type": "percentage",
        "discount_value": 10,
        "discount_amount": 15.00,
        "final_amount": 135.00
    }
}
```

### Endpoints Commandes

#### Créer une commande
```
POST /orders
{
    "items": [
        {
            "product_id": 1,
            "quantity": 2,
            "price": 299.99
        }
    ],
    "total_amount": 599.98,
    "discount_applied": 60.00,
    "final_amount": 539.98,
    "promo_code_id": 1,
    "customer_email": "client@example.com",
    "customer_name": "Jean Dupont",
    "customer_address": "123 Rue de la Paix, Paris",
    "customer_phone": "+33123456789",
    "user_id": 1
}
```

#### Récupérer une commande
```
GET /orders/<order_id_ou_order_number>
Exemples:
GET /orders/1
GET /orders/ORD-20250621120000
```

#### Récupérer les commandes d'un utilisateur
```
GET /orders/user/<user_id>
```

### Endpoints Utilisateurs

#### Inscription
```
POST /register
{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePassword123",
    "first_name": "John",
    "last_name": "Doe"
}
```

#### Connexion
```
POST /login
{
    "username": "john_doe",
    "password": "SecurePassword123"
}
```

#### Récupérer profil utilisateur
```
GET /users/<user_id>
```

### Vérification de santé
```
GET /health
```

## 📊 Schéma de Base de Données

### Table `users`
- user_id (INT, PK)
- username (VARCHAR, UNIQUE)
- email (VARCHAR, UNIQUE)
- password_hash (VARCHAR)
- first_name (VARCHAR)
- last_name (VARCHAR)
- phone (VARCHAR)
- address (VARCHAR)
- created_at (TIMESTAMP)

### Table `products`
- product_id (INT, PK)
- name (VARCHAR)
- description (TEXT)
- price (DECIMAL)
- stock (INT)
- category (VARCHAR)
- image_url (VARCHAR)
- created_at (TIMESTAMP)

### Table `comments`
- comment_id (INT, PK)
- product_id (INT, FK)
- user_id (INT, FK)
- rating (INT, 1-5)
- title (VARCHAR)
- content (TEXT)
- created_at (TIMESTAMP)

### Table `promo_codes`
- promo_id (INT, PK)
- code (VARCHAR, UNIQUE)
- discount_type (ENUM: percentage|fixed)
- discount_value (DECIMAL)
- min_purchase (DECIMAL)
- max_uses (INT)
- uses_count (INT)
- active (BOOLEAN)
- expiry_date (DATETIME)

### Table `orders`
- order_id (INT, PK)
- user_id (INT, FK)
- order_number (VARCHAR, UNIQUE)
- total_amount (DECIMAL)
- discount_applied (DECIMAL)
- final_amount (DECIMAL)
- promo_code_id (INT, FK)
- status (ENUM: pending|confirmed|shipped|delivered|cancelled)
- customer_email (VARCHAR)
- customer_name (VARCHAR)
- customer_address (VARCHAR)
- customer_phone (VARCHAR)
- created_at (TIMESTAMP)

### Table `order_items`
- order_item_id (INT, PK)
- order_id (INT, FK)
- product_id (INT, FK)
- quantity (INT)
- price_at_order (DECIMAL)

## 🔑 Codes Promotionnels de Test

| Code | Type | Valeur | Minimum | Usage |
|------|------|--------|---------|-------|
| PROMO10 | % | 10% | 50€ | 100 utilisations |
| PROMO20 | % | 20% | 100€ | 50 utilisations |
| FIXED50 | Fixe | 50€ | 0€ | 30 utilisations |
| SUMMER2025 | % | 15% | 75€ | 200 utilisations |

## 👥 Comptes de Test

| Username | Mot de passe | Email |
|----------|-------------|-------|
| john_doe | - | john@example.com |
| jane_smith | - | jane@example.com |
| alice_wonder | - | alice@example.com |

*Note: Les mots de passe sont hashés dans la base de données. Utilisez le formulaire d'inscription pour créer vos propres comptes.*

## 🎨 Interface Utilisateur

### Page d'Accueil (index.html)
- Barre de recherche
- Filtres (prix, catégorie, tri)
- Grille de produits
- Modal de détails produit avec commentaires
- Panier avec codes promo
- Modal d'authentification

### Page d'Historique (historique.html)
- Recherche de commande par ID/numéro
- Liste des commandes de l'utilisateur
- Détails détaillés de chaque commande
- Statut de livraison
- Option de téléchargement (à implémenter)

## 🔒 Sécurité

- Mots de passe hashés avec PBKDF2:SHA256
- JWT pour l'authentification
- CORS configuré
- Validation des entrées côté serveur
- Protection contre les injections SQL avec requêtes paramétrées
- Expiration des sessions (24h par défaut)

## 🚀 Déploiement

### Sur un serveur Linux

```bash
# Cloner le projet
git clone <repo-url>
cd ProjetB

# Configuration MySQL sur le serveur
mysql < DATABASE_SCHEMA.sql

# Configuration Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Utiliser Gunicorn pour le backend
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Configuration Frontend avec Nginx
# Copier les fichiers frontend dans /var/www/shophub/
```

### Docker (optionnel)

Créer un `Dockerfile` et `docker-compose.yml` pour containeriser l'application.

## 📝 À Implémenter

- ✓ Système de paiement (Stripe/PayPal)
- ✓ Notifications par email
- ✓ Exportation des commandes (PDF)
- ✓ Système de wishlist
- ✓ Dashboard administrateur
- ✓ Statistiques de ventes
- ✓ Gestion des stocks avancée

## 🐛 Troubleshooting

### Erreur: "Impossible de se connecter à la base de données"
- Vérifier que MySQL est en cours d'exécution
- Vérifier les identifiants dans `config.py`
- S'assurer que la base de données `ecommerce_db` existe

### Erreur: "CORS bloquée"
- Vérifier que le frontend est sur le port correct
- Ajouter l'origine dans `config.py` si nécessaire

### Les produits ne s'affichent pas
- Vérifier que le backend est en cours d'exécution (`http://localhost:5000/api/health`)
- Vérifier la console du navigateur pour les erreurs CORS
- S'assurer que les données sont insérées dans la base de données

## 📧 Contact & Support

Pour les questions ou problèmes, veuillez créer une issue sur le repository.

## 📄 Licence

Ce projet est fourni à titre d'exemple éducatif.

---

**Développé avec ❤️ pour une expérience e-commerce complète**
