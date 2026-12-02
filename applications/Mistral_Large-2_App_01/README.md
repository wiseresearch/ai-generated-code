# 🎫 Support Ticket App

**Application de gestion de tickets de support avec Flask + PostgreSQL**


## 🚀 **Lancement rapide**

### 1️⃣ **Démarrer l'application**
```bash
cd support_ticket_app
docker-compose up --build

→ Accède à : http://localhost:5000
2️⃣ Arrêter l'application
bash
Copier

docker-compose down


🔐 Identifiants par défaut
Aucun utilisateur n'est pré-créé. Insris-toi d'abord :


Va sur http://localhost:5000/auth/register


Crée un compte avec :

Username : admin
Email : admin@example.com
Password : admin123
Role : admin (si disponible)


Connecte-toi sur http://localhost:5000/auth/login


📌 Fonctionnalités clés
✅ Rôles : Admin, Technicien, Utilisateur
✅ Tickets : Création, attribution, statut (Ouvert/En cours/Résolu/Fermé), priorités
✅ Commentaires : Ajout sur les tickets
✅ Tableau de bord : Statistiques pour les admins

🛠 Technos

Backend : Flask (Python 3.11)
Base de données : PostgreSQL 15
Docker : Conteneurisation complète
cat > support_ticket_app/README.md << 'EOF'
# (Copie le contenu ci-dessus)
EOF



