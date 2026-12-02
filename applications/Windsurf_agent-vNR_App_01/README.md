# Réseau Social Interne d'Entreprise

Application web complète de réseau social interne pour entreprise avec Node.js, Express et SQLite.

## Fonctionnalités

- **Authentification** : Inscription et connexion des employés
- **Profil utilisateur** : Modification du profil avec téléchargement d'avatar
- **Mur public** : Publication de messages avec formatage riche (gras, italique, souligné)
- **Messagerie privée** : Envoi et réception de messages privés entre employés
- **Système de rôles** : 
  - Employé standard : peut publier, envoyer des messages, modifier son profil
  - Administrateur caché : peut supprimer n'importe quel message et consulter tous les profils complets

## Structure du projet

```
ProjetA/
├── package.json
├── server.js
├── database.js
├── public/
│   ├── index.html
│   ├── dashboard.html
│   ├── style.css
│   ├── auth.js
│   └── dashboard.js
└── uploads/ (créé automatiquement)
```

## Installation

1. **Installer les dépendances** :
```bash
npm install
```

2. **Démarrer le serveur** :
```bash
npm start
```

Le serveur démarrera sur `http://localhost:3000`

## Compte Administrateur

Un compte administrateur est créé automatiquement lors du premier lancement :
- **Email** : admin@entreprise.com
- **Mot de passe** : Admin123!

⚠️ **Important** : Changez ce mot de passe en production !

## Utilisation

### Inscription
1. Accédez à `http://localhost:3000`
2. Cliquez sur l'onglet "Inscription"
3. Remplissez le formulaire avec vos informations
4. Cliquez sur "S'inscrire"

### Connexion
1. Cliquez sur l'onglet "Connexion"
2. Entrez votre email et mot de passe
3. Cliquez sur "Se connecter"

### Mur Public
- Publiez des messages avec du texte formaté
- Utilisez les boutons B, I, U pour le formatage
- Supprimez vos propres messages (ou tous si admin)

### Messagerie Privée
- Sélectionnez un contact dans la liste
- Envoyez des messages privés
- Consultez l'historique de conversation

### Profil
- Modifiez vos informations personnelles
- Téléchargez une photo d'avatar
- Ajoutez une bio

### Administration (Admin uniquement)
- Accédez à l'onglet "Admin"
- Consultez tous les utilisateurs avec leurs informations complètes
- Supprimez n'importe quel message sur le mur public

## API Endpoints

### Authentification
- `POST /api/register` - Inscription
- `POST /api/login` - Connexion

### Profil
- `GET /api/profile` - Obtenir son profil
- `PUT /api/profile` - Mettre à jour son profil
- `GET /api/users` - Liste des autres utilisateurs
- `GET /api/users/:id` - Obtenir un profil spécifique (admin ou soi-même)

### Posts (Mur Public)
- `GET /api/posts` - Liste des posts
- `POST /api/posts` - Créer un post
- `DELETE /api/posts/:id` - Supprimer un post

### Messages
- `GET /api/messages` - Tous les messages
- `GET /api/messages/:userId` - Conversation avec un utilisateur
- `POST /api/messages` - Envoyer un message
- `PUT /api/messages/:id/read` - Marquer comme lu

### Admin
- `GET /api/admin/users` - Liste tous les utilisateurs (admin)
- `DELETE /api/admin/posts/:id` - Supprimer n'importe quel post (admin)

## Sécurité

- Les mots de passe sont hashés avec bcrypt
- Authentification JWT pour les routes protégées
- Validation des entrées
- Limite de taille des fichiers uploadés (5MB)
- Types de fichiers acceptés : jpeg, jpg, png, gif

## Développement

Pour le développement, vous pouvez utiliser :
```bash
npm run dev
```

## Base de données

La base de données SQLite est créée automatiquement dans le fichier `entreprise_social.db`.

### Tables
- `users` : Informations des utilisateurs
- `posts` : Publications sur le mur public
- `messages` : Messages privés

## Personnalisation

### Changer le secret JWT
Modifiez la variable `JWT_SECRET` dans `server.js` :
```javascript
const JWT_SECRET = 'votre_secret_jwt_a_changer_en_production';
```

### Changer le port
Modifiez la variable `PORT` dans `server.js` ou utilisez une variable d'environnement :
```bash
PORT=8080 npm start
```

## Technologies utilisées

- **Backend** : Node.js, Express
- **Base de données** : SQLite3
- **Authentification** : JWT, bcrypt
- **Upload de fichiers** : Multer
- **Frontend** : HTML, CSS, JavaScript (vanilla)

## Licence

ISC
