#!/usr/bin/env bash
# =====================================================
#  RéservaSalle — Script de démarrage
#  Usage : bash run.sh
# =====================================================
set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║        RéservaSalle — Démarrage          ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# 1. Vérifie Python 3
if ! command -v python3 &>/dev/null; then
  echo "❌  Python 3 est requis. Installez-le depuis https://python.org"
  exit 1
fi

# 2. Crée l'environnement virtuel si absent
if [ ! -d ".venv" ]; then
  echo "📦  Création de l'environnement virtuel…"
  python3 -m venv .venv
fi

# 3. Active l'environnement
source .venv/bin/activate

# 4. Installe les dépendances
echo "📥  Installation des dépendances…"
pip install -q --upgrade pip
pip install -q -r requirements.txt

# 5. Résoudre le chemin de la DB (évite les problèmes d'espaces dans le path sous WSL)
DB_DIR="$HOME/.reservasalle"
DB_PATH="$DB_DIR/reservations.db"
mkdir -p "$DB_DIR"
export DATABASE_URL="sqlite:///$DB_PATH"

# 6. Peuple la base de données si elle n'existe pas
if [ ! -f "$DB_PATH" ]; then
  echo "🌱  Initialisation de la base de données avec les données démo…"
  python seed.py
else
  echo "✅  Base de données existante détectée."
fi

# 7. Lance le serveur
echo ""
echo "🚀  Démarrage du serveur Flask…"
echo "🌐  Ouvrez votre navigateur sur : http://localhost:5000"
echo "     (Ctrl+C pour arrêter)"
echo ""

python run.py
