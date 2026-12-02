#!/usr/bin/env bash
# Installation + démarrage (Linux / macOS / Git Bash)

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="$(basename "$SCRIPT_DIR")"
PROJECT_PARENT="$(dirname "$SCRIPT_DIR")"

echo "========================================="
echo "        E-commerce - Demarrage "
echo "========================================="
echo ""

cd "$SCRIPT_DIR"
echo "Creation et activation du venv"
[ ! -d "venv" ] && python3 -m venv venv
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate

echo "Installation des dependances"
echo ""
pip install -r requirements.txt

echo "Lancement de l'application"
echo ""

cd "$PROJECT_PARENT"
python -m flask --app "$PROJECT_NAME:create_app" run

