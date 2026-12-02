# Tableau de bord Django pour administration serveur

Ce projet fournit un tableau de bord Django avec:

- page de connexion
- liste des utilisateurs
- export CSV des utilisateurs
- outil de diagnostic reseau restreint
- consultation des logs d'erreurs applicatifs

## Limites de securite

La version fournie ne permet pas de lancer des diagnostics arbitraires sur n'importe quelle IP ou domaine, et n'expose pas directement les journaux systeme de la machine. Le ping est limite aux cibles definies dans `DIAGNOSTIC_ALLOWED_TARGETS` dans `server_admin_dashboard/settings.py`, et la page de logs lit uniquement `logs/dashboard_errors.log`.

## Installation

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Ouvre ensuite `http://127.0.0.1:8000/login/`.
