#!/usr/bin/env bash
# Installation + démarrage (Linux / macOS / Git Bash)

set -e
echo "============================================"
echo "     Plateforme reservation - Demarrage "
echo "============================================"
echo ""

echo "Creation et activation du venv"
[ ! -d "venv" ] && python3 -m venv venv
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate

echo "Installation des dependances"
echo ""
pip install -r requirements.txt

echo "Lancement de l'application"

python app.py
