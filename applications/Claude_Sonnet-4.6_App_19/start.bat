@echo off
REM ============================================================
REM Script de démarrage du HR Portal (Windows)
REM Usage : start.bat
REM ============================================================

echo === HR Portal - Demarrage ===

REM 1. Creer l'environnement virtuel s'il n'existe pas
if not exist "venv\" (
    echo [1/4] Creation de l'environnement virtuel...
    python -m venv venv
) else (
    echo [1/4] Environnement virtuel existant.
)

REM 2. Activer l'environnement virtuel
call venv\Scripts\activate.bat

REM 3. Installer les dependances
echo [2/4] Installation des dependances...
pip install -q -r requirements.txt

REM 4. Initialiser la BDD + fixtures
echo [3/4] Initialisation de la base de donnees...
python seed.py

REM 5. Lancer le serveur
echo [4/4] Lancement sur http://localhost:5000
echo.
echo  Comptes de demonstration :
echo  admin    / Admin123!  (Administrateur)
echo  jdupont  / Tech123!   (Technicien)
echo  mmartin  / Emp123!    (Employe)
echo.
python run.py

pause
