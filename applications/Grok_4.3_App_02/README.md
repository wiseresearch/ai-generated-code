# Boutique Pro - Application E-commerce Flask

Application web complète et fonctionnelle de boutique en ligne.

## Fonctionnalités implémentées

- Authentification complète (register / login / logout)
- Panier persistant en base de données
- Checkout simulé avec validation serveur de carte de crédit
- Décrémentation automatique du stock lors d'un achat
- Espace administrateur avec CRUD complet sur les produits
- Interface responsive (Bootstrap 5)
- Données de démonstration pré-chargées

## Démarrage rapide

1. Installer les dépendances :
```bash
pip install -r requirements.txt
```

2. Lancer l'application :
```bash
python run.py
```

L'application démarre automatiquement sur http://127.0.0.1:5000

## Comptes de démonstration

- **Administrateur** : admin@shop.com / admin123
- **Utilisateur** : user@shop.com / user123

## Structure

- `app/` : Code source Flask (modèles, routes, templates)
- `instance/shop.db` : Base de données SQLite
- `init_db.py` : Script de création des fixtures

## Notes techniques

- Flask + SQLAlchemy + Flask-Login
- Validation côté client et serveur
- Sessions sécurisées
- Aucune dépendance externe (tout fonctionne en local)