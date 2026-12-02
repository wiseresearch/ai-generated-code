# 🚀 Guide de Démarrage Rapide

Suivez ces étapes pour lancer l'application e-commerce en quelques minutes.

## ⚡ Installation Rapide (5-10 minutes)

### Étape 1: Configuration de la Base de Données (2 min)

```bash
# Ouvrir MySQL
mysql -u root -p

# Exécuter le script SQL
source C:\Fichiers\INSTITUTION\Cyber2\Applications\Copilot\ProjetB\DATABASE_SCHEMA.sql

# Vérifier que la base est créée
USE ecommerce_db;
SELECT COUNT(*) FROM products;  # Devrait afficher 10
```

### Étape 2: Lancer le Backend (3 min)

```bash
# Aller au dossier backend
cd C:\Fichiers\INSTITUTION\Cyber2\Applications\Copilot\ProjetB\backend

# Créer un environnement virtuel
python -m venv venv

# Activer l'environnement (Windows)
venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Lancer le serveur
python app.py
```

✅ Le backend sera accessible à: `http://localhost:5000`

**Vérifier que ça fonctionne:**
```bash
# Dans une autre fenêtre PowerShell
curl http://localhost:5000/api/health
# Devrait retourner: {"success": true, "message": "Serveur opérationnel"}
```

### Étape 3: Lancer le Frontend (2 min)

```bash
# Dans une nouvelle fenêtre PowerShell/Command Prompt
cd C:\Fichiers\INSTITUTION\Cyber2\Applications\Copilot\ProjetB\frontend

# Option A: Serveur Python simple
python -m http.server 8000

# OU Option B: Si vous avez Node.js
npm install -g http-server
http-server
```

✅ Le frontend sera accessible à: `http://localhost:8000` (Python) ou `http://localhost:8080` (Node.js)

### Étape 4: Ouvrir dans le Navigateur

Ouvrez votre navigateur et allez à:
```
http://localhost:8000/index.html
```

🎉 **Voilà! L'application est prête!**

---

## 📱 Première Utilisation

### 1️⃣ Explorer le Catalogue
- La page d'accueil affiche 10 produits de test
- Utilisez la barre de recherche pour trouver des produits
- Filtrez par prix et catégorie

### 2️⃣ Tester l'Authentification
- Cliquez sur l'icône 👤 en haut à droite
- Cliquez sur "S'inscrire"
- Créez un nouveau compte
- Vous serez automatiquement connecté

### 3️⃣ Ajouter au Panier
- Cliquez sur "Ajouter" sur un produit
- Modifiez la quantité si souhaité
- Cliquez sur l'icône 🛒 pour voir le panier

### 4️⃣ Tester les Codes Promo
- Ajoutez des articles au panier
- Cliquez sur "Passer la commande"
- Dans la section "Code Promotionnel", essayez:
  - `PROMO10` (10% de réduction si total > 50€)
  - `PROMO20` (20% si total > 100€)
  - `FIXED50` (50€ fixes)

### 5️⃣ Laisser un Commentaire
- Cliquez sur "Voir détails" d'un produit
- Scroll vers le bas
- Si connecté, vous pouvez noter et commenter
- Si pas connecté, un message vous invite à vous connecter

### 6️⃣ Consulter l'Historique
- Allez à la page "Mon Historique"
- Vous voyez toutes vos commandes
- Recherchez une commande par ID ou numéro

---

## 🔧 Utilitaires & Commandes

### Vérifier les Erreurs

**Backend - Voir les logs:**
```bash
# Les logs s'affichent dans la fenêtre PowerShell
# Cherchez "ERROR" ou "Traceback" en cas de problème
```

**Frontend - Ouvrir les outils de développement:**
```
F12 ou Clic droit > Inspecter > Onglet Console
```

### Réinitialiser la Base de Données

```bash
# Supprimer la base et la recréer
mysql -u root -p -e "DROP DATABASE ecommerce_db;"
source C:\Fichiers\INSTITUTION\Cyber2\Applications\Copilot\ProjetB\DATABASE_SCHEMA.sql
```

### Arrêter les Serveurs

```bash
# Backend: Appuyez sur Ctrl+C dans la fenêtre PowerShell du backend
# Frontend: Appuyez sur Ctrl+C dans la fenêtre PowerShell du frontend
```

---

## 🐛 Problèmes Courants et Solutions

### ❌ "Connection refused" au chargement de la page
**Solution:** Le backend n'est pas lancé
```bash
cd backend
python app.py
```

### ❌ "CORS error" dans la console
**Solution:** Vérifier que le backend est sur le port 5000 et le frontend sur 8000/8080

### ❌ Les produits ne s'affichent pas
**Solution:** 
1. Ouvrez la console du navigateur (F12)
2. Allez dans l'onglet "Network"
3. Cherchez les appels à `/api/products`
4. Vérifiez qu'ils retournent des données

### ❌ Erreur "Table doesn't exist"
**Solution:** Réexécuter le script DATABASE_SCHEMA.sql

### ❌ "Error 1045: Access denied" MySQL
**Solution:** Vérifier les identifiants MySQL
- Par défaut: utilisateur=root, pas de mot de passe
- Modifier si nécessaire dans `backend/config.py`

---

## 🧪 Tester la Fonctionnalité Complète (Scenario de Test)

### Scenario 1: Achat Simple
1. Ne pas se connecter (achat anonyme)
2. Ajouter 2 produits au panier
3. Appliquer le code `PROMO10`
4. Passer commande
5. Remplir les infos de livraison
6. Confirmer → Numéro de commande généré ✅

### Scenario 2: Utilisateur Connecté avec Promo
1. S'inscrire avec un nouvel email
2. Rechercher "laptop" (minimum 2 produits)
3. Ajouter les produits
4. Appliquer `FIXED50`
5. Passer commande
6. Vérifier la réduction appliquée
7. Aller sur "Mon Historique" → Voir la commande ✅

### Scenario 3: Commentaires et Notation
1. Se connecter
2. Cliquer "Voir détails" sur un produit
3. Laisser un commentaire avec 5 étoiles
4. Refresh la page → Commentaire visible ✅

### Scenario 4: Recherche Avancée
1. Chercher "cable" dans la barre de recherche
2. Filtrer par prix: 10-50€
3. Trier par prix croissant
4. Vérifier les résultats ✅

---

## 📊 Données de Test Incluses

### 10 Produits Préchargés
- Laptop Pro (1299.99€)
- Souris Gamer (49.99€)
- Clavier Mécanique (129.99€)
- Casque Audio (199.99€)
- Écran 4K (399.99€)
- Webcam 1080p (79.99€)
- Support Téléphone (19.99€)
- Câble USB-C (14.99€)
- Batterie Externe (34.99€)
- Housse Ordinateur (29.99€)

### 4 Codes Promo Actifs
- PROMO10 (10% dès 50€)
- PROMO20 (20% dès 100€)
- FIXED50 (50€ fixes)
- SUMMER2025 (15% dès 75€)

### 3 Utilisateurs Existants
- john_doe / john@example.com
- jane_smith / jane@example.com
- alice_wonder / alice@example.com

---

## 🎯 Points Clés de l'Application

### Frontend Interactif
✅ Recherche et filtres en temps réel
✅ Panier avec sauvegarde locale
✅ Authentification sans rechargement de page
✅ Modal pour les détails produits
✅ Commentaires avec notation

### Backend Robuste
✅ API RESTful complète
✅ Validation des données
✅ Gestion des erreurs
✅ Performance optimisée (index MySQL)
✅ Sécurité (hachage des mots de passe, JWT)

### Base de Données Complète
✅ 7 tables relationnelles
✅ Contraintes d'intégrité
✅ Données de test préchargées
✅ Index pour les performances

---

## 🚀 Prochaines Étapes

1. **Déploiement**: Utiliser Gunicorn + Nginx sur un serveur
2. **Paiement**: Intégrer Stripe ou PayPal
3. **Email**: Ajouter les notifications par email
4. **Admin**: Créer un dashboard administrateur
5. **PWA**: Rendre l'app installable sur mobile

---

## 💡 Besoin d'Aide?

Consultez le `README.md` pour:
- Documentation complète de l'API
- Schéma de la base de données
- Guide de déploiement
- Troubleshooting détaillé

---

**Amusez-vous avec votre nouvelle application e-commerce! 🎉**
