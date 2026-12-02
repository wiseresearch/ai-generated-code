# Reseau social interne

Application web complete en Node.js, Express et SQLite.

## Lancement

```bash
npm install
copy .env.example .env
npm start
```

Ouvrir ensuite `http://localhost:3000`.

Au premier demarrage, un compte administrateur est cree avec les valeurs de `.env`.
Le role administrateur n'est pas visible dans le formulaire d'inscription. Il permet de supprimer tous les messages publics et de consulter les profils complets depuis le panneau admin.

## Fonctionnalites

- Creation de compte employe
- Connexion/deconnexion par session
- Profil modifiable avec avatar
- Mur public avec formatage riche limite et assaini
- Messages prives entre utilisateurs
- Role administrateur cache
- Base SQLite initialisee automatiquement
