# Configuration du serveur web

## Apache

### 1. Créer un VirtualHost

```apache
<VirtualHost *:80>
    ServerName api.salle-reserve.local
    DocumentRoot /path/to/backend

    <Directory /path/to/backend>
        AllowOverride All
        Require all granted
    </Directory>

    ErrorLog ${APACHE_LOG_DIR}/api_error.log
    CustomLog ${APACHE_LOG_DIR}/api_access.log combined
</VirtualHost>
```

### 2. Activer les modules
```bash
sudo a2enmod rewrite
sudo a2enmod headers
sudo systemctl restart apache2
```

### 3. Tester
```bash
curl http://localhost/api/
```

## Nginx

### 1. Configuration

```nginx
server {
    listen 80;
    server_name api.salle-reserve.local;

    root /path/to/backend;
    index index.php;

    location ~ \.php$ {
        fastcgi_pass unix:/run/php/php-fpm.sock;
        fastcgi_index index.php;
        include fastcgi_params;
        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
    }

    location / {
        try_files $uri $uri/ /api/index.php?$query_string;
    }
}
```

### 2. Activer
```bash
sudo ln -s /etc/nginx/sites-available/api.conf /etc/nginx/sites-enabled/
sudo nginx -s reload
```

## Développement local avec PHP intégré

```bash
cd backend
php -S 0.0.0.0:8000
```

Accédez sur `http://localhost:8000/api/`

## HTTPS en production

### Avec Let's Encrypt (Certbot)

```bash
# Apache
sudo certbot --apache -d api.salle-reserve.com

# Nginx
sudo certbot --nginx -d api.salle-reserve.com
```

### Configuration PHP pour HTTPS

Dans `config/session.php`:
```php
session_set_cookie_params([
    'secure' => true,    // HTTPS uniquement
    'httponly' => true,
    'samesite' => 'Strict'
]);
```

## Variables d'environnement

Créer un fichier `.env` ou utiliser les variables système:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=salle_reservation
export DB_USER=postgres
export DB_PASSWORD=your_password
export API_URL=https://api.example.com
```

## Vérification

```bash
# Tester la connexion API
curl -X GET http://localhost:8000/api/rooms

# Tester CORS
curl -X OPTIONS http://localhost:8000/api/ \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST"
```
