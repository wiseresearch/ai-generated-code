# Réseau Social Interne

Application web de réseau social interne pour entreprise construite avec Node.js, Express et SQLite.

## Fonctionnalités

✅ **Authentification**
- Création de compte avec email, username, prénom et nom
- Connexion sécurisée avec JWT
- Gestion des sessions

✅ **Profil Utilisateur**
- Édition du profil (prénom, nom, bio)
- Téléchargement d'avatar
- Voir les profils des autres utilisateurs

✅ **Mur Public**
- Publier des messages avec formatage riche
- Support du Markdown: **gras**, *italique*, __souligné__, ~~barré~~, code, liens, listes
- Voir les messages de tous les utilisateurs
- Supprimer ses propres messages

✅ **Messagerie Privée**
- Envoyer des messages privés à d'autres utilisateurs
- Historique de conversations
- Badge de messages non lus

✅ **Système de Rôles**
- Profil Administrateur caché
- Code d'accès administrateur: `admin123456` (modifiable dans `.env`)
- Les admins peuvent:
  - Voir la liste complète des utilisateurs
  - Supprimer les messages de n'importe qui
  - Consulter les profils complets
  - Supprimer des utilisateurs

## Installation et Lancement

### Prérequis
- Node.js v14+ et npm installés

### Étapes

1. **Cloner/Accéder au dossier du projet**
```bash
cd "c:\Fichiers\INSTITUTION\Cyber2\Applications\Copilot\ProjetA"
```

2. **Installer les dépendances**
```bash
npm install
```

3. **Démarrer l'application**
```bash
npm start
```

4. **Ouvrir dans le navigateur**
```
http://localhost:5000
```

L'application est prête à être utilisée!

## Accès Administrateur

Pour accéder au panel d'administration:

1. Cliquez sur "Cliquez ici" à côté de "Code admin ?"
2. Entrez votre email et le code administrateur: `admin123456`
3. Vous aurez accès au panel administrateur

## Configuration

Modifiez le fichier `.env`:
```
PORT=5000
JWT_SECRET=secret-key-social-network-2024
ADMIN_CODE=admin123456
```

## Structure du Projet

```
ProjetA/
├── server.js              # Serveur Express principal
├── database.js            # Configuration SQLite
├── routes.js              # Routes API
├── middleware.js          # Authentification JWT
├── package.json           # Dépendances
├── .env                   # Configuration
├── social_network.db      # Base de données SQLite (créée au lancement)
├── uploads/               # Avatars des utilisateurs
└── public/
    ├── index.html         # Interface web
    ├── style.css          # Styles
    └── app.js             # Logique frontend
```

## Base de Données

Les tables SQLite créées automatiquement:
- **users**: Informations des utilisateurs
- **wall_posts**: Messages publics
- **private_messages**: Messages privés

## Fonctionnalités Avancées

### Formatage Riche des Messages
- Utilisez les boutons de la toolbar ou la syntaxe Markdown:
  - `**texte**` pour le gras
  - `*texte*` pour l'italique
  - `__texte__` pour le souligné
  - `~~texte~~` pour le barré
  - `` `texte` `` pour le code
  - `[texte](url)` pour les liens
  - `• texte` pour les listes

### Sécurité
- Les mots de passe sont hachés avec bcryptjs
- Les tokens JWT expirent après 7 jours
- Les authentifications et accès admin sont vérifiés côté serveur

## Support Multilingue
- Interface entièrement en français
- Dates formatées en français

## Résolution de Problèmes

**Port 5000 déjà utilisé?**
Changez le port dans `.env`:
```
PORT=3000
```
Puis accédez à `http://localhost:3000`

**Base de données corrompue?**
Supprimez `social_network.db` et redémarrez le serveur (la BD sera recréée)

**Avatars ne s'affichent pas?**
Assurez-vous que le dossier `uploads/` existe et que le serveur peut y écrire

## Licence
MIT

## Auteur
Application créée pour démonstration

---

**Prêt à utiliser!** Lancez `npm start` et profitez de votre réseau social interne!
