# Commandes utiles - SalleReserve

## 🚀 Démarrage du projet

### Setup initial (première fois)

```bash
# 1. Cloner ou accéder au projet
cd ProjetC

# 2. Créer la base de données
createdb salle_reservation
psql salle_reservation < database/schema.sql

# 3. Installer les dépendances frontend
cd frontend
npm install
cd ..

# 4. C'est prêt!
```

## 🔧 Commandes développement

### Backend PHP

```bash
# Démarrer le serveur PHP
cd backend
php -S localhost:8000

# Avec debug
php -d display_errors=1 -S localhost:8000

# Avec logs
php -S localhost:8000 2>&1 | tee php.log
```

### Frontend React

```bash
# Développement (avec hot reload)
cd frontend
npm run dev

# Build production
npm run build

# Aperçu du build
npm run preview

# Linting
npm run lint
```

### Base de données

```bash
# Accéder à la DB
psql salle_reservation -U postgres

# Utiles dans psql:
\dt                  # Lister les tables
\d users             # Détails table users
SELECT * FROM users; # Afficher les données
```

## 🐳 Docker (optionnel)

```bash
# Démarrer tout avec Docker Compose
docker-compose up -d

# Arrêter
docker-compose down

# Voir les logs
docker-compose logs -f

# Rebuild les images
docker-compose up -d --build
```

## 🔍 Test & Vérification

### Vérifier que tout fonctionne

```bash
# Test backend
curl http://localhost:8000/api/

# Test frontend
curl http://localhost:3000/

# Test API (lister les salles)
curl http://localhost:8000/api/rooms

# Test CORS
curl -X OPTIONS http://localhost:8000/api/ \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST" \
  -v
```

### Test base de données

```bash
# Vérifier la connexion PostgreSQL
psql -U postgres -d salle_reservation -c "SELECT COUNT(*) FROM rooms;"

# Exporter les données
pg_dump salle_reservation > backup.sql

# Importer les données
psql salle_reservation < backup.sql
```

## 📊 Monitoring

### Voir les processus actifs

```bash
# PHP
ps aux | grep php

# Node (npm)
ps aux | grep node

# PostgreSQL
ps aux | grep postgres

# Nginx
ps aux | grep nginx
```

### Logs

```bash
# Logs PHP (si serveur intégré)
# Dans le terminal où php -S est lancé

# Logs nginx
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log

# Logs PostgreSQL
sudo tail -f /var/log/postgresql/postgresql.log
```

## 🔐 Sécurité & Configuration

### Avant la production

```bash
# Vérifier que HTTPS est configuré
# Vérifier que .env est privé
chmod 600 .env

# Vérifier que database.php utilise des variables d'env
# Vérifier que CORS est limité au bon domaine
```

### Certificat SSL/TLS avec Let's Encrypt

```bash
# Installer Certbot
sudo apt-get install certbot python3-certbot-nginx

# Générer un certificat
sudo certbot --nginx -d votre-domaine.com

# Renouvellement automatique
sudo systemctl enable certbot.timer
```

## 🧹 Nettoyage & Maintenance

### Vider les caches

```bash
# Cache du navigateur (fait manuellement)
# Ctrl+Shift+R pour forcer le refresh

# Vider les sessions PHP
rm -rf /tmp/php-sessions/*

# Vider les logs
truncate -s 0 /var/log/nginx/*.log
```

### Backup

```bash
# Backup base de données
pg_dump salle_reservation > backup_$(date +%Y%m%d_%H%M%S).sql

# Backup fichiers du projet
tar -czf projet_backup_$(date +%Y%m%d_%H%M%S).tar.gz backend/ frontend/ database/
```

### Restoration

```bash
# Restaurer la base de données
psql salle_reservation < backup_20240620_150000.sql

# Restaurer les fichiers
tar -xzf projet_backup_20240620_150000.tar.gz
```

## 📦 Dépendances

### Installer/mettre à jour

```bash
# Frontend
cd frontend
npm update              # Mettre à jour les packages
npm install package     # Ajouter un package
npm uninstall package   # Supprimer un package

# Backend PHP (si composer est utilisé à l'avenir)
composer install
composer update
```

## 🚢 Déploiement

### Production avec Nginx

```bash
# 1. Cloner le projet
git clone <repo> /var/www/api

# 2. Configuration Nginx
sudo cp backend/nginx.conf /etc/nginx/sites-available/api
sudo ln -s /etc/nginx/sites-available/api /etc/nginx/sites-enabled/

# 3. Reload Nginx
sudo nginx -s reload

# 4. SSL/TLS
sudo certbot --nginx -d api.example.com

# 5. Déployer le frontend (build + copy)
cd frontend && npm run build
sudo cp -r dist/* /var/www/html/
```

### Production avec Docker

```bash
# Build les images
docker-compose -f docker-compose.yml build

# Déployer
docker-compose -f docker-compose.yml up -d

# Monitoring
docker-compose logs -f
```

## 🆘 Troubleshooting

### Port déjà utilisé

```bash
# Voir quel process utilise le port
lsof -i :8000
lsof -i :3000
lsof -i :5432

# Tuer le process
kill -9 <PID>
```

### Erreur "Database connection failed"

```bash
# Vérifier que PostgreSQL est actif
sudo systemctl status postgresql

# Vérifier les credentials
psql -U postgres -d salle_reservation

# Redémarrer PostgreSQL
sudo systemctl restart postgresql
```

### Erreur CORS

```bash
# Vérifier config/cors.php
# Assurez-vous que le domaine est correct
# Tester avec curl:
curl -H "Origin: http://localhost:3000" \
     -H "Access-Control-Request-Method: POST" \
     http://localhost:8000/api/
```

### Node/npm ne fonctionne pas

```bash
# Vérifier la version
node --version
npm --version

# Mettre à jour npm
npm install -g npm@latest

# Réinstaller les dépendances
rm -rf node_modules package-lock.json
npm install
```

## 📈 Amélioration Performance

```bash
# Frontend
npm run build        # Build optimisé
# Ajouter gzip dans Nginx

# Backend
# Ajouter des indexes à la DB
# Implémenter du caching

# Database
# Analyser les requêtes lentes
EXPLAIN ANALYZE SELECT * FROM reservations;
```

## 📚 Ressources utiles

```
PostgreSQL: psql, pg_dump, VACUUM
PHP: xdebug pour le debugging
Node: nodemon pour auto-reload
Nginx: nginx -t pour tester la config
Docker: docker ps, docker logs, docker exec
```

## 🎯 Checklist de mise en ligne

```bash
# 1. Code
- [ ] Tests passent
- [ ] Pas d'erreurs en console
- [ ] HTTPS configuré

# 2. Database
- [ ] Backup effectué
- [ ] Permissions correctes
- [ ] Migrations appliquées

# 3. Serveur
- [ ] Firewall configuré
- [ ] Monitoirng en place
- [ ] Auto-restart configuré

# 4. Application
- [ ] Variables d'env correctes
- [ ] Logs configurés
- [ ] CORS limité

# 5. Ops
- [ ] Backup automatique
- [ ] Monitoring actif
- [ ] Plan de rollback
```

## ✅ C'est tout!

Bon développement! 🚀
