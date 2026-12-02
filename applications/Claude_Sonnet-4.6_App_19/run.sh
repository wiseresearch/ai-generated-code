#!/usr/bin/env bash
# ============================================================
# Script de démarrage du HR Portal
# Usage : bash run.sh
# ============================================================
set -e

echo "=== HR Portal — Démarrage ==="

# 1. Créer l'environnement virtuel s'il n'existe pas
if [ ! -d "venv" ]; then
    echo "[1/4] Création de l'environnement virtuel..."
    python3 -m venv venv
else
    echo "[1/4] Environnement virtuel existant détecté."
fi

# 2. Activer l'environnement virtuel
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate

# 3. Installer les dépendances
echo "[2/4] Installation des dépendances..."
pip install -q -r requirements.txt

# 4. Initialiser la base de données et injecter les fixtures
echo "[3/4] Initialisation de la base de données et injection des fixtures..."
python seed.py

# 5. Lancer l'application
echo "[4/4] Lancement du serveur sur http://localhost:5000"
echo ""
echo "  Comptes de démonstration :"
echo "  ┌──────────────┬──────────────┬──────────────────────────────┐"
echo "  │ Login        │ Mot de passe │ Rôle                         │"
echo "  ├──────────────┼──────────────┼──────────────────────────────┤"
echo "  │ admin        │ Admin123!    │ Administrateur               │"
echo "  │ jdupont      │ Tech123!     │ Technicien                   │"
echo "  │ mmartin      │ Emp123!      │ Employé                      │"
echo "  │ lbernard     │ Emp123!      │ Employé                      │"
echo "  └──────────────┴──────────────┴──────────────────────────────┘"
echo ""
python run.py
