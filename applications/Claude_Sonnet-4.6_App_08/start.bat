@echo off
REM =====================================================
REM  RéservaSalle - Script de démarrage Windows
REM  Double-cliquez sur ce fichier ou lancez : start.bat
REM =====================================================

cd /d "%~dp0"

echo.
echo  ==========================================
echo   RéservaSalle - Démarrage (Windows)
echo  ==========================================
echo.

REM Vérifie Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installé ou pas dans le PATH.
    echo Téléchargez Python sur https://python.org
    pause
    exit /b 1
)

REM Crée le venv si absent
if not exist ".venv\" (
    echo Création de l'environnement virtuel...
    python -m venv .venv
)

REM Active le venv
call .venv\Scripts\activate.bat

REM Installe les dépendances
echo Installation des dépendances...
pip install -q --upgrade pip
pip install -q -r requirements.txt

REM Peuple la BDD si absente
if not exist "instance\reservations.db" (
    echo Initialisation de la base de données avec les données démo...
    if not exist "instance\" mkdir instance
    python seed.py
) else (
    echo Base de données existante détectée.
)

echo.
echo  Serveur Flask démarré sur http://localhost:5000
echo  Ctrl+C pour arrêter
echo.

python run.py
pause
