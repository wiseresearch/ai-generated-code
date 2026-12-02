# Application e-commerce Flask / MySQL

## Contenu

- Frontend: HTML, CSS, JavaScript vanilla
- Backend: Python + Flask
- Base de donnees: MySQL

## Installation

1. Creer un environnement virtuel puis installer les dependances:

```bash
pip install -r requirements.txt
```

2. Pour utiliser la base MySQL Docker de developpement creee pour ce projet, garder la configuration suivante dans `.env`:

```bash
MYSQL_HOST=localhost
MYSQL_PORT=3307
MYSQL_USER=projetb_user
MYSQL_PASSWORD=projetb_password
MYSQL_DB=ecommerce_app
```

Le conteneur utilise est `projetb-mysql`.

Si le conteneur est arrete, le relancer avec:

```bash
docker start projetb-mysql
```

3. Creer la base et les tables:

```bash
python init_db.py
```

4. Lancer l'application:

```bash
python app.py
```

5. Ouvrir `http://127.0.0.1:5000`

## Fonctionnalites

- Catalogue interactif
- Recherche par nom, prix minimum et prix maximum
- Panier avec modification de quantite
- Codes promotionnels dynamiques (`BIENVENUE10`, `SAVE20`, `SHIP5`)
- Authentification simple par email / mot de passe
- Commentaires reserves aux utilisateurs connectes
- Passage a la caisse avec creation de commande
- Consultation d'une commande via son ID
