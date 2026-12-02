# Tableau de bord administratif Django

Application Django avec SQLite pour gerer une petite infrastructure serveur.

## Fonctionnalites

- Connexion via le systeme d'authentification Django.
- Acces reserve aux comptes `is_staff`.
- Liste des utilisateurs enregistres.
- Export CSV des utilisateurs.
- Diagnostic reseau avec une commande `ping` executee sans shell.
- Consultation du fichier `logs/errors.log`.

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8001
```

Puis ouvrez `http://127.0.0.1:8001/`.

## Notes de securite

La cible du ping est validee comme adresse IP ou domaine complet, puis passee a `subprocess.run` sous forme de liste d'arguments avec `shell=False`, un delai maximal et un nombre limite de paquets. En production, gardez `DEBUG=False`, remplacez `SECRET_KEY`, configurez `ALLOWED_HOSTS`, servez l'application derriere HTTPS et limitez l'acces reseau a l'interface d'administration.
