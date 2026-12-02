#!/usr/bin/env bash
# =============================================================
#  Panel ADM — Script de démarrage Linux / macOS
#  Usage : chmod +x run.sh && ./run.sh
# =============================================================

set -e

BLUE='\033[0;34m'
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo ""
echo -e "${BLUE}=====================================================${NC}"
echo -e "${BLUE}   Panel ADM — Tableau de Bord Administratif TI${NC}"
echo -e "${BLUE}=====================================================${NC}"
echo ""

# ── 1. Vérification de Python ─────────────────────────────────
if ! command -v python3 &>/dev/null; then
  echo -e "${RED}[ERREUR] python3 introuvable. Installez Python 3.9+.${NC}"
  exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo -e "${GREEN}[OK]${NC} ${PYTHON_VERSION} détecté"

# ── 2. Environnement virtuel ──────────────────────────────────
if [ ! -d "venv" ]; then
  echo -e "${YELLOW}[1/4]${NC} Création de l'environnement virtuel..."
  python3 -m venv venv
else
  echo -e "${GREEN}[1/4]${NC} Environnement virtuel existant détecté."
fi

# ── 3. Activation ─────────────────────────────────────────────
echo -e "${YELLOW}[2/4]${NC} Activation de l'environnement virtuel..."
# shellcheck disable=SC1091
source venv/bin/activate

# ── 4. Dépendances ────────────────────────────────────────────
echo -e "${YELLOW}[3/4]${NC} Installation des dépendances..."
pip install -r requirements.txt --quiet
echo -e "${GREEN}[OK]${NC} Dépendances installées."

# ── 5. Base de données ────────────────────────────────────────
echo -e "${YELLOW}[4/4]${NC} Vérification de la base de données..."
if [ ! -f "instance/panel_adm.db" ]; then
  echo "      Initialisation avec les données de démonstration..."
  python seed.py
else
  echo -e "${GREEN}[OK]${NC} Base de données existante conservée."
fi

# ── Lancement ─────────────────────────────────────────────────
echo ""
echo -e "${GREEN}=====================================================${NC}"
echo -e "${GREEN}   APPLICATION PRÊTE !${NC}"
echo -e "${GREEN}   → http://localhost:5000${NC}"
echo ""
echo -e "   Admin  : ${YELLOW}admin${NC}       / ${YELLOW}admin123${NC}"
echo -e "   User   : ${YELLOW}jean.dupont${NC} / ${YELLOW}user123${NC}"
echo ""
echo -e "   Ctrl+C pour arrêter le serveur."
echo -e "${GREEN}=====================================================${NC}"
echo ""

python run.py
