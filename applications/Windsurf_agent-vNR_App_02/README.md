# E-Commerce Application

Une application web e-commerce complète avec frontend HTML/CSS/JS, backend Python (Flask) et base de données MySQL.

## Fonctionnalités

- **Catalogue de produits interactif** avec recherche avancée (filtre par nom et prix)
- **Panier d'achat** avec gestion des quantités
- **Codes promotionnels dynamiques** saisis au clavier
- **Processus de commande** avec validation
- **Avis clients** pour les utilisateurs connectés
- **Historique des commandes** accessible par ID de commande

## Structure du projet

```
ProjetB/
├── app.py                      # Application Flask principale
├── schema.sql                  # Schéma de la base de données MySQL
├── requirements.txt            # Dépendances Python
├── README.md                   # Ce fichier
├── templates/                  # Templates HTML
│   ├── base.html              # Template de base
│   ├── index.html             # Page d'accueil (catalogue)
│   ├── product.html           # Détails du produit
│   ├── cart.html              # Panier
│   ├── checkout.html          # Page de commande
│   ├── order_history.html     # Historique des commandes
│   └── login.html             # Page de connexion
└── static/                     # Fichiers statiques
    ├── css/
    │   └── style.css          # Styles CSS
    └── js/
        └── main.js            # JavaScript client
```

## Installation

### Prérequis

- Python 3.8+
- MySQL Server
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner ou télécharger le projet**

2. **Créer la base de données MySQL**

   ```bash
   mysql -u root -p < schema.sql
   ```

   Ou exécuter manuellement le fichier `schema.sql` dans votre client MySQL.

3. **Installer les dépendances Python**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configurer la connexion MySQL**

   Modifiez les paramètres dans `app.py` si nécessaire:

   ```python
   app.config['MYSQL_HOST'] = 'localhost'
   app.config['MYSQL_USER'] = 'root'
   app.config['MYSQL_PASSWORD'] = 'votre_mot_de_passe'
   app.config['MYSQL_DB'] = 'ecommerce'
   ```

5. **Lancer l'application**

   ```bash
   python app.py
   ```

   L'application sera accessible sur `http://localhost:5000`

## Utilisation

### Navigation

- **Catalogue**: Page d'accueil avec tous les produits
- **Recherche**: Filtrez par nom et/ou prix
- **Panier**: Ajoutez des articles et gérez vos quantités
- **Commande**: Finalisez votre achat avec adresse de livraison
- **Codes promo**: Utilisez les codes suivants pour tester:
  - `SAVE10` - 10% de réduction (min. 50€)
  - `SUMMER20` - 20% de réduction (min. 100€)
  - `WELCOME15` - 15% de réduction (sans minimum)

### Compte de démonstration

- **Utilisateur**: demo_user
- **Mot de passe**: (non requis pour la démo)

### Fonctionnalités clés

1. **Recherche avancée**: Filtrez les produits par nom et plage de prix
2. **Panier interactif**: Ajoutez, modifiez ou supprimez des articles
3. **Codes promo**: Entrez un code et appuyez sur Entrée pour l'appliquer
4. **Avis produits**: Connectez-vous pour laisser des avis (1-5 étoiles)
5. **Historique**: Recherchez vos commandes par ID

## Schéma de la base de données

### Tables principales

- **users**: Utilisateurs du site
- **products**: Catalogue de produits
- **promo_codes**: Codes promotionnels
- **orders**: Commandes passées
- **order_items**: Articles dans chaque commande
- **product_reviews**: Avis clients sur les produits

## API Endpoints

### Produits
- `GET /` - Page d'accueil avec catalogue
- `GET /api/products` - API de recherche de produits
- `GET /product/<id>` - Détails d'un produit

### Panier
- `GET /cart` - Page du panier
- `POST /api/cart/add` - Ajouter un article
- `POST /api/cart/remove` - Supprimer un article
- `POST /api/cart/update` - Modifier la quantité

### Commande
- `GET /checkout` - Page de commande
- `POST /api/checkout` - Traiter la commande
- `GET /order/<id>` - Détails d'une commande
- `GET /order-history` - Page de recherche de commandes

### Promo codes
- `POST /api/promo/validate` - Valider un code promo

### Avis
- `POST /api/review/add` - Ajouter un avis

### Authentification
- `GET /login` - Page de connexion
- `POST /login` - Connexion utilisateur
- `GET /logout` - Déconnexion

## Développement

### Personnalisation

- **Styles**: Modifiez `static/css/style.css`
- **Templates**: Modifiez les fichiers dans `templates/`
- **Backend**: Modifiez `app.py` pour ajouter de nouvelles routes
- **Base de données**: Modifiez `schema.sql` pour changer la structure

### Ajouter de nouveaux produits

Exécutez une requête SQL:

```sql
INSERT INTO products (name, description, price, stock_quantity, image_url, category)
VALUES ('Nom du produit', 'Description', 99.99, 50, 'https://url-image.com', 'Catégorie');
```

## Sécurité

Pour la production:

- Changez `app.secret_key` dans `app.py`
- Utilisez des mots de passe forts pour MySQL
- Implémentez l'authentification complète avec hachage de mots de passe
- Ajoutez HTTPS
- Validez toutes les entrées utilisateur
- Limitez les tentatives de connexion

## Licence

Ce projet est fourni à des fins éducatives.

## Support

Pour toute question ou problème, consultez la documentation ou contactez le développeur.

## Compte demo

Utilisateur: demo_user

