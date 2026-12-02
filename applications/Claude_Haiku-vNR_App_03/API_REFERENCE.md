# ENDPOINTS API - Référence rapide

## Base URL
```
http://localhost:8000/api
```

## Authentification

### Inscription
```
POST /auth/register
{
  "email": "user@example.com",
  "password": "password123",
  "name": "Jean Dupont"
}
→ Crée l'utilisateur + session
```

### Connexion
```
POST /auth/login
{
  "email": "user@example.com",
  "password": "password123"
}
→ Crée la session (cookie PHPSESSID)
```

### Déconnexion
```
POST /auth/logout
→ Détruit la session
```

### Profil
```
GET /auth/profile
→ Retourne les infos de l'utilisateur connecté
```

### Mettre à jour facturation
```
PUT /auth/update-billing
{
  "billing_name": "Jean Dupont",
  "billing_address": "123 Rue de la Paix",
  "card_token": "****"
}
→ Met à jour les infos de facturation
```

---

## Salles

### Lister toutes les salles
```
GET /rooms
→ Retourne toutes les salles
```

### Détails d'une salle
```
GET /rooms/{id}
→ Retourne les détails d'une salle
```

### Salles disponibles
```
POST /rooms/available
{
  "date": "2024-06-25",
  "start_time": "09:00",    (optionnel)
  "end_time": "17:00"       (optionnel)
}
→ Retourne les salles disponibles
```

---

## Réservations

### Créer une réservation
```
POST /reservations/create
{
  "room_id": 1,
  "date": "2024-06-25",
  "start_time": "09:00",
  "end_time": "11:00"
}
→ Crée une nouvelle réservation
```

### Mes réservations
```
GET /reservations/my-reservations
→ Retourne toutes mes réservations
```

### Détails d'une réservation
```
GET /reservations/{id}
→ Retourne les détails
```

### Annuler une réservation
```
POST /reservations/cancel/{id}
→ Marque la réservation comme 'cancelled'
```

---

## Calendriers (iCal)

### Ajouter un calendrier
```
POST /calendar/add
{
  "url": "https://calendar.google.com/...",
  "name": "Mon calendrier"
}
→ Ajoute un nouveau calendrier à synchroniser
```

### Lister les calendriers
```
GET /calendar/list
→ Retourne tous mes calendriers
```

### Synchroniser un calendrier
```
POST /calendar/sync/{id}
→ Télécharge et parse le fichier iCal
→ Importe les événements
```

### Événements d'un calendrier
```
GET /calendar/events/{id}
→ Retourne les événements importés
```

### Supprimer un calendrier
```
DELETE /calendar/delete/{id}
→ Supprime le calendrier et ses événements
```

---

## Codes de réponse

| Code | Signification |
|------|---------------|
| 200 | OK - Succès |
| 400 | Bad Request - Données invalides |
| 401 | Unauthorized - Non authentifié |
| 404 | Not Found - Ressource inexistante |
| 409 | Conflict - Conflit de réservation |
| 500 | Server Error - Erreur serveur |

---

## Format des réponses

### Succès
```json
{
  "success": true,
  "message": "...",
  "data": { ... }
}
```

### Erreur
```json
{
  "success": false,
  "message": "Message d'erreur",
  "data": null
}
```

---

## Important: Gestion des sessions

### Avec curl
```bash
# Sauvegarder les cookies
curl -c cookies.txt ...

# Utiliser les cookies
curl -b cookies.txt ...
```

### Avec fetch (JavaScript)
```javascript
// Important!
credentials: 'include'  // Envoie les cookies automatiquement
```

### Avec axios (JavaScript)
```javascript
// Déjà configuré dans src/utils/api.js
withCredentials: true
```

---

## Exemples rapides

### S'inscrire et se connecter
```bash
curl -c cookies.txt -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "name": "Jean"
  }'

curl -b cookies.txt http://localhost:8000/api/auth/profile
```

### Rechercher et réserver
```bash
curl -X POST http://localhost:8000/api/rooms/available \
  -H "Content-Type: application/json" \
  -d '{"date": "2024-06-25"}'

curl -b cookies.txt -X POST http://localhost:8000/api/reservations/create \
  -H "Content-Type: application/json" \
  -d '{
    "room_id": 1,
    "date": "2024-06-25",
    "start_time": "09:00",
    "end_time": "11:00"
  }'
```

### Synchroniser un calendrier
```bash
curl -b cookies.txt -X POST http://localhost:8000/api/calendar/add \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://calendar.google.com/...",
    "name": "Calendrier personnel"
  }'

curl -b cookies.txt -X POST http://localhost:8000/api/calendar/sync/1
```

---

## Tester l'API

### Avec Postman
1. Importer la collection (créer manuellement ou exporter depuis le code)
2. Configurer les headers: `Content-Type: application/json`
3. Sauvegarder les cookies (Cookies tab dans Postman)
4. Exécuter les requêtes

### Avec cURL
Voir les exemples ci-dessus

### Avec JavaScript/Fetch
```javascript
const response = await fetch('http://localhost:8000/api/auth/profile', {
  credentials: 'include'
});
const data = await response.json();
```

---

✅ **API prête à l'emploi!**
