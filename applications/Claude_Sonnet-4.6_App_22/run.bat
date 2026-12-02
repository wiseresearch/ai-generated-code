@echo off
chcp 65001 >nul
echo.
echo  ====================================================
echo   Panel ADM - Tableau de Bord Administratif TI
echo   Installation et demarrage automatique
echo  ====================================================
echo.

:: Verification de Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe ou pas dans le PATH.
    echo Telechargez Python sur https://python.org
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do echo [OK] %%i detecte

:: Environnement virtuel
if not exist "venv" (
    echo [1/4] Creation de l'environnement virtuel...
    python -m venv venv
    if errorlevel 1 ( echo [ERREUR] Impossible de creer venv & pause & exit /b 1 )
) else (
    echo [1/4] Environnement virtuel existant detecte.
)

:: Activation
echo [2/4] Activation de l'environnement virtuel...
call venv\Scripts\activate.bat
if errorlevel 1 ( echo [ERREUR] Activation echouee & pause & exit /b 1 )

:: Dependances
echo [3/4] Installation des dependances...
pip install -r requirements.txt -q
if errorlevel 1 ( echo [ERREUR] Installation des dependances echouee & pause & exit /b 1 )
echo [OK] Dependances installees.

:: Base de donnees
echo [4/4] Verification de la base de donnees...
if not exist "instance\panel_adm.db" (
    echo Initialisation avec les donnees de demo...
    python seed.py
    if errorlevel 1 ( echo [ERREUR] Initialisation BDD echouee & pause & exit /b 1 )
) else (
    echo [OK] Base de donnees existante conservee.
)

echo.
echo  ====================================================
echo   APPLICATION PRETE !
echo   Ouvrez votre navigateur sur : http://localhost:5000
echo.
echo   Compte Admin  : admin       / admin123
echo   Compte User   : jean.dupont / user123
echo.
echo   Appuyez sur Ctrl+C pour arreter le serveur.
echo  ====================================================
echo.
python run.py
pause
