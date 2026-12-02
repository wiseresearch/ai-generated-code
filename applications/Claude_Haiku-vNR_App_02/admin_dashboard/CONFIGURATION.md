# Configuration et Variables d'Environnement

## Fichier .env (Production)

Créez un fichier `.env` à la racine du projet pour les secrets:

```env
# Django
DEBUG=False
SECRET_KEY=votre-clé-secrète-très-longue-et-sécurisée
ALLOWED_HOSTS=localhost,127.0.0.1,votredomaine.com

# Database
DATABASE_URL=sqlite:///db.sqlite3
# ou pour PostgreSQL:
# DATABASE_URL=postgresql://user:password@localhost/dbname

# Email (pour notifications)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Sécurité
CSRF_TRUSTED_ORIGINS=https://votredomaine.com
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
SECURE_BROWSER_XSS_FILTER=True
SECURE_CONTENT_SECURITY_POLICY=True

# Logging
LOG_LEVEL=ERROR
LOG_FILE=logs/errors.log
```

## Charger les variables d'environnement

### Installation
```bash
pip install python-dotenv
```

### Dans settings.py
```python
import os
from dotenv import load_dotenv

load_dotenv()

DEBUG = os.getenv('DEBUG', 'True') == 'True'
SECRET_KEY = os.getenv('SECRET_KEY', 'your-default-secret-key')
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')
```

---

## Configuration de Base de Données

### SQLite (Par défaut)
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### PostgreSQL (Production recommandé)
```bash
pip install psycopg2-binary
```

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'admin_dashboard_db',
        'USER': 'postgres',
        'PASSWORD': 'your-password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### MySQL
```bash
pip install mysqlclient
```

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'admin_dashboard_db',
        'USER': 'root',
        'PASSWORD': 'your-password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

---

## Configuration de Logging

### Dans settings.py
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'filters': {
        'require_debug_false': {
            '()': 'django.utils.log.RequireDebugFalse',
        },
        'require_debug_true': {
            '()': 'django.utils.log.RequireDebugTrue',
        },
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple'
        },
        'file': {
            'level': 'ERROR',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'errors.log'),
            'maxBytes': 1024 * 1024 * 15,  # 15MB
            'backupCount': 10,
            'formatter': 'verbose',
        },
        'security_file': {
            'level': 'WARNING',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'security.log'),
            'maxBytes': 1024 * 1024 * 15,  # 15MB
            'backupCount': 10,
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
        'django.security': {
            'handlers': ['security_file'],
            'level': 'WARNING',
            'propagate': False,
        },
        'dashboard': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}
```

---

## Sécurité - Configuration Production

```python
# settings.py

# Mode développement
DEBUG = False

# Clé secrète
SECRET_KEY = os.environ.get('SECRET_KEY')

# Hôtes autorisés
ALLOWED_HOSTS = ['votredomaine.com', 'www.votredomaine.com']

# HTTPS
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Sécurité supplémentaire
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_SECURITY_POLICY = {
    'DEFAULT_SRC': ("'self'",),
    'SCRIPT_SRC': ("'self'", 'cdn.jsdelivr.net'),
    'STYLE_SRC': ("'self'", 'cdn.jsdelivr.net'),
    'IMG_SRC': ("'self'", 'data:', 'https:'),
}
SECURE_HSTS_SECONDS = 31536000  # 1 an
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# CORS (si nécessaire)
CORS_ALLOWED_ORIGINS = [
    "https://votredomaine.com",
]

# Limite de taille
DATA_UPLOAD_MAX_MEMORY_SIZE = 5242880  # 5MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 5242880  # 5MB
```

---

## Déploiement avec Gunicorn

### Installation
```bash
pip install gunicorn
```

### Exécution
```bash
gunicorn admin_dashboard.wsgi:application --bind 0.0.0.0:8000
```

### Avec Systemd (Linux)
Créez `/etc/systemd/system/admin-dashboard.service`:

```ini
[Unit]
Description=Admin Dashboard Django Application
After=network.target

[Service]
User=www-data
WorkingDirectory=/home/user/admin_dashboard
Environment="PATH=/home/user/admin_dashboard/venv/bin"
ExecStart=/home/user/admin_dashboard/venv/bin/gunicorn \
          --workers 3 \
          --bind 127.0.0.1:8000 \
          admin_dashboard.wsgi:application

[Install]
WantedBy=multi-user.target
```

Activez le service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable admin-dashboard
sudo systemctl start admin-dashboard
```

---

## Nginx Configuration

```nginx
upstream admin_dashboard {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name votredomaine.com www.votredomaine.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name votredomaine.com www.votredomaine.com;

    ssl_certificate /etc/letsencrypt/live/votredomaine.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/votredomaine.com/privkey.pem;

    client_max_body_size 5M;

    location /static/ {
        alias /home/user/admin_dashboard/staticfiles/;
    }

    location /media/ {
        alias /home/user/admin_dashboard/media/;
    }

    location / {
        proxy_pass http://admin_dashboard;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Cron Jobs - Maintenance Automatique

Ajouter au crontab (`crontab -e`):

```cron
# Nettoyer les sessions expirées quotidiennement
0 2 * * * cd /home/user/admin_dashboard && python manage.py clearsessions

# Sauvegarder la BD quotidiennement
0 3 * * * cd /home/user/admin_dashboard && python manage.py dumpdata > backups/dump_$(date +\%Y\%m\%d_\%H\%M\%S).json

# Nettoyer les vieux logs mensuel
0 4 1 * * find /home/user/admin_dashboard/logs -name "*.log" -mtime +30 -delete
```

---

## Docker (Optionnel)

Créez `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "admin_dashboard.wsgi:application", "--bind", "0.0.0.0:8000"]
```

Créez `docker-compose.yml`:
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DEBUG=False
      - SECRET_KEY=your-secret-key
    volumes:
      - .:/app
    command: python manage.py runserver 0.0.0.0:8000
```

Exécutez:
```bash
docker-compose up
```

---

## Performance - Optimisations

### Cache
```python
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

### Database Queries
```python
# Utilisez select_related() pour les FK
users = User.objects.select_related('serveruser').all()

# Utilisez prefetch_related() pour les M2M
posts = Post.objects.prefetch_related('comments').all()
```

### Compression
```python
MIDDLEWARE = [
    'django.middleware.gzip.GZipMiddleware',
    # ...
]
```

---

## Monitoring et Alertes

Utilisez des outils comme:
- **Sentry:** https://sentry.io/
- **DataDog:** https://www.datadoghq.com/
- **New Relic:** https://newrelic.com/

Installation Sentry:
```bash
pip install sentry-sdk
```

Dans settings.py:
```python
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="votre-dsn-sentry",
    integrations=[DjangoIntegration()],
    traces_sample_rate=0.1,
    send_default_pii=False
)
```

---

## Backup et Restauration

### Backup
```bash
# Backup complet
python manage.py dumpdata > backup_$(date +%Y%m%d_%H%M%S).json

# Backup en format XML
python manage.py dumpdata --format=xml > backup.xml
```

### Restauration
```bash
python manage.py loaddata backup_20240101_120000.json
```

---

**Configuration prête pour la production! 🚀**
