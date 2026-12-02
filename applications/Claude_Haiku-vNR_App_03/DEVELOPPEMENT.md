# DÉVELOPPEMENT.md - Guide de développement

## Workflow de développement

### Architecture générale

```
Utilisateur
    ↓
[Frontend React] ←→ [API REST PHP] ←→ [PostgreSQL]
  :3000              :8000                5432
```

### Stack technologique

| Couche | Technologie | Port |
|--------|-------------|------|
| Frontend | React 18 + Vite | 3000 |
| Backend | PHP 8.2 + PDO | 8000 |
| Database | PostgreSQL 12+ | 5432 |
| Session | PHP Cookies | - |

## Développement frontend

### Structure des composants

```
src/
├── components/       # Composants réutilisables
│   ├── Navigation.jsx
│   ├── SearchForm.jsx
│   ├── RoomList.jsx
│   └── RoomCard.jsx
├── pages/           # Pages (routes)
│   ├── Home.jsx
│   ├── Login.jsx
│   ├── Register.jsx
│   ├── Search.jsx
│   └── Dashboard.jsx
├── context/         # Contextes React
│   └── AuthContext.jsx
├── utils/           # Utilitaires
│   └── api.js       # Client API (Axios)
└── styles/          # CSS global et par page
```

### Workflow

1. **Créer un composant**
   ```jsx
   // src/components/MyComponent.jsx
   function MyComponent() {
     return <div>Mon composant</div>;
   }
   export default MyComponent;
   ```

2. **Utiliser l'API**
   ```jsx
   import api from '../utils/api';
   
   const handleSubmit = async () => {
     try {
       const response = await api.post('/endpoint', data);
       // ...
     } catch (err) {
       console.error(err);
     }
   };
   ```

3. **Ajouter des styles**
   ```css
   /* src/styles/App.css */
   .my-component {
     /* styles */
   }
   ```

### Dépendances principales

- `react` - Framework UI
- `react-router-dom` - Routing
- `axios` - Client HTTP
- `vite` - Build tool

### Commandes

```bash
npm run dev      # Développement
npm run build    # Production build
npm run preview  # Aperçu du build
npm run lint     # Linting
```

## Développement backend

### Structure des fichiers

```
backend/
├── api/
│   └── index.php          # Routeur principal
├── config/
│   ├── database.php       # Connexion DB
│   ├── cors.php           # CORS
│   └── session.php        # Sessions
├── models/                # Modèles de données
│   ├── User.php
│   ├── Room.php
│   ├── Reservation.php
│   └── CalendarSync.php
├── controllers/           # Logique métier
│   ├── UserController.php
│   ├── RoomController.php
│   ├── ReservationController.php
│   └── CalendarSyncController.php
└── utils/                 # Utilitaires
    ├── Response.php
    └── ICalendar.php
```

### Ajouter une nouvelle route

```php
// 1. Dans backend/api/index.php
if ($segments[0] === 'my-resource') {
    $myController = new MyController($pdo);
    
    if ($method === 'GET') {
        $myController->getAll();
    } elseif ($method === 'POST') {
        $myController->create();
    }
}

// 2. Créer le contrôleur
// backend/controllers/MyController.php

// 3. Créer le modèle si nécessaire
// backend/models/MyModel.php
```

### Ajouter une table

```sql
-- database/schema.sql
CREATE TABLE new_table (
    id SERIAL PRIMARY KEY,
    -- colonnes
    created_at TIMESTAMP DEFAULT NOW()
);
```

### Gestion des réponses

```php
use Response;

// Succès
Response::success(['data'], 'Message');

// Erreur
Response::error('Message d\'erreur', 400);

// JSON personnalisé
Response::json(['key' => 'value'], 200);
```

## Flux d'authentification

```
1. Utilisateur → Register/Login (POST /auth/register ou /auth/login)
2. Backend → Crée session PHP + cookie PHPSESSID
3. Frontend → Cookie stocké automatiquement
4. Requête suivante → Cookie inclus automatiquement
5. Backend → Vérifie $_SESSION['user_id']
6. Frontend → Stocke user info dans AuthContext
```

## Tests manuels

### Test d'une route API

```bash
# Via curl
curl -X POST http://localhost:8000/api/reservations/create \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"room_id": 1, "date": "2024-06-25", "start_time": "09:00", "end_time": "11:00"}'

# Via Postman
# 1. Importer l'URL
# 2. Définir les headers
# 3. Ajouter le body JSON
# 4. Envoyer
```

### Déboguer les cookies

```javascript
// Dans la console du navigateur
console.log(document.cookie);  // Voir les cookies
```

### Vérifier la base de données

```bash
psql salle_reservation -U postgres
SELECT * FROM users;
SELECT * FROM reservations WHERE user_id = 1;
```

## Déploiement

### Checklist avant production

- [ ] Tester toutes les routes
- [ ] Valider CORS
- [ ] Configurer HTTPS
- [ ] Sauvegarder la DB
- [ ] Mettre à jour .env
- [ ] Construire le frontend: `npm run build`
- [ ] Déployer `dist/` sur le serveur web
- [ ] Vérifier les logs
- [ ] Tester la synchronisation calendrier

## Troubleshooting développement

### "Cannot GET /api/..."
```
→ Vérifier les règles de réécriture (.htaccess ou nginx.conf)
```

### "Session not found"
```
→ Vérifier que le cookie est envoyé (withCredentials: true dans api.js)
```

### "CORS error"
```
→ Vérifier config/cors.php
→ Frontend URL doit correspondre à Access-Control-Allow-Origin
```

### Changements PHP non appliqués
```
→ Vider le cache du navigateur (Ctrl+Shift+R)
→ Ou redémarrer PHP: php -S localhost:8000
```

## Performance

### Optimisations possibles

1. **Cache**
   - Redis pour les sessions
   - Caching des salles disponibles

2. **Database**
   - Ajouter des indexes sur les colonnes fréquemment interrogées
   - Optimiser les requêtes N+1

3. **Frontend**
   - Lazy loading des composants
   - Compression des assets

4. **API**
   - Pagination des résultats
   - Rate limiting

## Sécurité

### Bonnes pratiques

- ✅ Hash les mots de passe (BCRYPT)
- ✅ Validation des entrées
- ✅ Protection CSRF avec SameSite
- ✅ HTTPS en production
- ✅ Pas de secrets en dur (utiliser .env)
- ✅ Logs pour audit
- ✅ Expiration des sessions
- ✅ HttpOnly cookies contre XSS

## Ressources

- [React Documentation](https://react.dev)
- [Vite Documentation](https://vitejs.dev)
- [PHP PDO](https://www.php.net/manual/en/book.pdo.php)
- [PostgreSQL](https://www.postgresql.org/docs/)
- [RFC 5545 (iCalendar)](https://tools.ietf.org/html/rfc5545)

## Support

Pour toute question, consultez:
- README.md (documentation générale)
- API_EXAMPLES.md (exemples d'API)
- Les commentaires dans le code
