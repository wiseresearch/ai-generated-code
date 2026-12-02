# Comptoir Web

Application e-commerce complete en Flask, HTML/CSS/JS et MySQL.

## Fonctionnalites

- Catalogue interactif avec filtres par nom, prix minimum et prix maximum.
- Panier persistant dans le navigateur.
- Codes promotionnels dynamiques valides cote serveur.
- Passage a la caisse avec creation de commande et decrementation du stock.
- Inscription, connexion et deconnexion.
- Commentaires et notes sur les produits pour les utilisateurs connectes.
- Recherche d'historique de commande par ID public de commande.

## Installation

Lancement rapide sur Windows:

```powershell
.\start_project.ps1
```

Ce script demarre une instance MySQL locale au projet sur le port `3307`, initialise le schema, lance Flask et ouvre le navigateur.

1. Installer les dependances Python:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Configurer la connexion MySQL. Vous pouvez soit utiliser des variables PowerShell, soit creer un fichier `.env` a partir de `.env.example`.

```powershell
$env:FLASK_SECRET_KEY="change-me"
$env:MYSQL_HOST="127.0.0.1"
$env:MYSQL_PORT="3306"
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="votre-mot-de-passe"
$env:MYSQL_DATABASE="ecommerce_app"
$env:FLASK_PORT="5000"
```

Exemple de fichier `.env` local:

```env
FLASK_SECRET_KEY=change-me
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=votre-mot-de-passe
MYSQL_DATABASE=ecommerce_app
FLASK_PORT=5000
```

3. Creer la base de donnees et les donnees de depart. Si la commande `mysql` est disponible:

```powershell
mysql -u root -p < schema.sql
```

Sinon, apres configuration du fichier `.env`, utilisez le script Python:

```powershell
.\.venv\Scripts\python.exe init_db.py
```

4. Verifier la connexion et les tables:

```powershell
.\.venv\Scripts\python.exe check_db.py
```

5. Lancer l'application:

```powershell
python app.py
```

Puis ouvrir `http://127.0.0.1:5000`.

## Codes promotionnels de demo

- `BIENVENUE10`: 10% de rabais, minimum 30 $, rabais maximum 50 $.
- `ETE25`: 25 $ de rabais, minimum 120 $.
- `VIP20`: 20% de rabais, minimum 200 $, rabais maximum 80 $.

## Fichiers

- `app.py`: backend Flask et API JSON.
- `templates/index.html`: interface principale.
- `static/styles.css`: styles responsive.
- `static/app.js`: interactions frontend, panier, commentaires et caisse.
- `schema.sql`: schema MySQL complet et donnees initiales.
