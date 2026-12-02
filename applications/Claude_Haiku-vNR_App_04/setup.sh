#!/bin/bash
# 🚀 Script de Configuration Automatique (Linux/macOS)
# ⚠️ Pour Windows, suivez les instructions dans QUICK_START.md

# Couleurs pour l'affichage
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     E-COMMERCE APPLICATION - Setup Script      ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════╝${NC}\n"

# Vérifier Python
echo -e "${YELLOW}[1/5]${NC} Vérification de Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 non trouvé${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓ Python $PYTHON_VERSION détecté${NC}\n"

# Vérifier MySQL
echo -e "${YELLOW}[2/5]${NC} Vérification de MySQL..."
if ! command -v mysql &> /dev/null; then
    echo -e "${RED}✗ MySQL non trouvé${NC}"
    echo "Installez MySQL: brew install mysql (macOS) ou apt-get install mysql-server (Linux)"
    exit 1
fi
echo -e "${GREEN}✓ MySQL détecté${NC}\n"

# Créer l'environnement virtuel
echo -e "${YELLOW}[3/5]${NC} Création de l'environnement virtuel..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip > /dev/null 2>&1
echo -e "${GREEN}✓ Environnement virtuel créé${NC}\n"

# Installer les dépendances
echo -e "${YELLOW}[4/5]${NC} Installation des dépendances..."
pip install -r requirements.txt > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dépendances installées${NC}\n"
else
    echo -e "${RED}✗ Erreur lors de l'installation${NC}"
    exit 1
fi

# Créer le fichier .env
echo -e "${YELLOW}[5/5]${NC} Configuration de l'environnement..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ Fichier .env créé${NC}"
else
    echo -e "${GREEN}✓ Fichier .env existe déjà${NC}"
fi

echo -e "\n${GREEN}╔════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   ✓ Configuration terminée avec succès!        ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════╝${NC}\n"

echo -e "${BLUE}Prochaines étapes:${NC}"
echo -e "1. ${YELLOW}Créer la base de données:${NC}"
echo -e "   ${BLUE}mysql -u root -p < ../DATABASE_SCHEMA.sql${NC}\n"
echo -e "2. ${YELLOW}Lancer le backend:${NC}"
echo -e "   ${BLUE}source venv/bin/activate${NC}"
echo -e "   ${BLUE}python app.py${NC}\n"
echo -e "3. ${YELLOW}Dans une autre fenêtre, lancer le frontend:${NC}"
echo -e "   ${BLUE}cd ../frontend${NC}"
echo -e "   ${BLUE}python -m http.server 8000${NC}\n"
echo -e "4. ${YELLOW}Ouvrir le navigateur:${NC}"
echo -e "   ${BLUE}http://localhost:8000/index.html${NC}\n"

echo -e "${GREEN}Bonne chance! 🎉${NC}"
