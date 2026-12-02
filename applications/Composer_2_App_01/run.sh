#!/usr/bin/env bash
# Installation + démarrage (Linux / macOS / Git Bash)

set -e
cd "$(dirname "$0")"
echo "============================================"
echo "     Tableau de bord admin - Demarrage "
echo "============================================"
echo ""

echo "Creation et activation du venv"
[ ! -d "venv" ] && python3 -m venv venv
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate

echo "Installation des dependances"
echo ""
pip install -r requirements.txt

echo "Lancement de l'application"

python run.py
