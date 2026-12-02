# Exemples d'utilisation de l'API

## 1. Authentification

### Inscription

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "name": "Jean Dupont"
  }'
```

Réponse:
```json
{
  "success": true,
  "message": "Utilisateur créé avec succès",
  "data": {
    "id": 1,
    "email": "user@example.com",
    "name": "Jean Dupont"
  }
}
```

### Connexion

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

### Récupérer le profil

```bash
curl -X GET http://localhost:8000/api/auth/profile \
  -H "Content-Type: application/json" \
  -b cookies.txt
```

### Mettre à jour la facturation

```bash
curl -X PUT http://localhost:8000/api/auth/update-billing \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "billing_name": "Jean Dupont",
    "billing_address": "123 Rue de la Paix, 75000 Paris",
    "card_token": "****-****-****-1234"
  }'
```

### Déconnexion

```bash
curl -X POST http://localhost:8000/api/auth/logout \
  -b cookies.txt
```

## 2. Salles

### Lister toutes les salles

```bash
curl http://localhost:8000/api/rooms
```

Réponse:
```json
{
  "success": true,
  "message": "Salles récupérées",
  "data": [
    {
      "id": 1,
      "name": "Salle Conférence A",
      "capacity": 20,
      "location": "Étage 1",
      "price_per_hour": 50.00
    },
    ...
  ]
}
```

### Obtenir les salles disponibles

```bash
curl -X POST http://localhost:8000/api/rooms/available \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2024-06-25",
    "start_time": "09:00",
    "end_time": "11:00"
  }'
```

### Détails d'une salle

```bash
curl http://localhost:8000/api/rooms/1
```

## 3. Réservations

### Créer une réservation

```bash
curl -X POST http://localhost:8000/api/reservations/create \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "room_id": 1,
    "date": "2024-06-25",
    "start_time": "09:00",
    "end_time": "11:00"
  }'
```

Réponse:
```json
{
  "success": true,
  "message": "Réservation créée avec succès",
  "data": {
    "id": 1
  }
}
```

### Lister mes réservations

```bash
curl http://localhost:8000/api/reservations/my-reservations \
  -b cookies.txt
```

Réponse:
```json
{
  "success": true,
  "message": "Réservations récupérées",
  "data": [
    {
      "id": 1,
      "room_id": 1,
      "room_name": "Salle Conférence A",
      "location": "Étage 1",
      "reservation_date": "2024-06-25",
      "start_time": "09:00",
      "end_time": "11:00",
      "status": "confirmed"
    }
  ]
}
```

### Annuler une réservation

```bash
curl -X POST http://localhost:8000/api/reservations/cancel/1 \
  -b cookies.txt
```

## 4. Calendriers synchronisés

### Ajouter un calendrier

```bash
curl -X POST http://localhost:8000/api/calendar/add \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "url": "https://calendar.google.com/calendar/ical/example%40gmail.com/public/basic.ics",
    "name": "Mon calendrier Google"
  }'
```

### Lister les calendriers

```bash
curl http://localhost:8000/api/calendar/list \
  -b cookies.txt
```

Réponse:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "user_id": 1,
      "url": "https://...",
      "name": "Mon calendrier Google",
      "created_at": "2024-06-20 10:30:00"
    }
  ]
}
```

### Synchroniser un calendrier

```bash
curl -X POST http://localhost:8000/api/calendar/sync/1 \
  -b cookies.txt
```

Réponse:
```json
{
  "success": true,
  "message": "Synchronisation réussie",
  "data": {
    "synced": 5
  }
}
```

### Obtenir les événements synchronisés

```bash
curl http://localhost:8000/api/calendar/events/1 \
  -b cookies.txt
```

Réponse:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "calendar_sync_id": 1,
      "title": "Réunion importante",
      "event_date": "2024-06-25",
      "start_time": "14:00",
      "end_time": "15:30"
    }
  ]
}
```

### Supprimer un calendrier

```bash
curl -X DELETE http://localhost:8000/api/calendar/delete/1 \
  -b cookies.txt
```

## 5. Gestion des cookies (sessions)

### Important: Utiliser -b et -c pour gérer les sessions

```bash
# Sauvegarder les cookies lors de la connexion
curl -c cookies.txt http://localhost:8000/api/auth/login ...

# Utiliser les cookies pour les requêtes authentifiées
curl -b cookies.txt http://localhost:8000/api/reservations/my-reservations
```

## Exemple avec JavaScript (fetch)

```javascript
// Connexion
const response = await fetch('http://localhost:8000/api/auth/login', {
  method: 'POST',
  credentials: 'include',  // Important pour les cookies
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    email: 'user@example.com',
    password: 'password123'
  })
});

const data = await response.json();

// Requête authentifiée
const reservations = await fetch('http://localhost:8000/api/reservations/my-reservations', {
  credentials: 'include'
});
```

## Codes d'erreur

- `400` - Requête invalide
- `401` - Non authentifié
- `404` - Ressource non trouvée
- `409` - Conflit (ex: réservation incompatible)
- `500` - Erreur serveur

## Notes de sécurité

1. Toujours utiliser HTTPS en production
2. Les mots de passe ne doivent jamais être stockés en clair
3. Les sessions expirent après 24 heures
4. Valider toutes les entrées utilisateur
5. Utiliser des variables d'environnement pour les secrets
