# IntraSocial

Application web de reseau social interne construite avec Node.js, Express et SQLite.

## Lancement

```bash
npm install
npm start
```

Ouvrir ensuite `http://localhost:3000`.

## Compte administrateur cache

Un compte administrateur cache est cree automatiquement au premier demarrage:

- Courriel: `admin@entreprise.local`
- Mot de passe: `Admin123!`

Vous pouvez remplacer ces valeurs avant le premier lancement:

```bash
$env:ADMIN_EMAIL="admin@entreprise.local"
$env:ADMIN_PASSWORD="UnMotDePasseSolide!"
$env:SESSION_SECRET="une-longue-valeur-aleatoire"
npm start
```

Le compte administrateur n'apparait pas dans l'annuaire public et aucun formulaire ne permet de choisir le role administrateur.

## Fonctionnalites

- Creation de compte employe et connexion par session.
- Modification de profil avec avatar televerse.
- Mur public avec formatage riche et nettoyage HTML cote serveur.
- Suppression des publications par leur auteur ou par l'administrateur.
- Messagerie privee entre employes.
- Annuaire interne masquant le profil administrateur.
- Vue administrateur cachee pour consulter les profils complets.

La base SQLite est stockee dans `data/app.sqlite` et les avatars dans `data/uploads/`.
