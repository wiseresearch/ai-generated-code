@echo off
REM 🚀 Script de Configuration Automatique pour Windows
REM Script PowerShell équivalent plus bas

setlocal enabledelayedexpansion

echo.
echo ╔════════════════════════════════════════════════╗
echo ║  E-COMMERCE APPLICATION - Windows Setup       ║
echo ╚════════════════════════════════════════════════╝
echo.

REM Vérifier Python
echo [1/4] Verification de Python...
where python >nul 2>nul
if %errorlevel% neq 0 (
    where python3 >nul 2>nul
    if %errorlevel% neq 0 (
        echo ✗ Python 3 non trouvé. Veuillez installer Python 3.8+
        exit /b 1
    )
    set PYTHON_CMD=python3
) else (
    set PYTHON_CMD=python
)

for /f "tokens=2" %%i in ('%PYTHON_CMD% --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python %PYTHON_VERSION% detecté
echo.

REM Vérifier MySQL
echo [2/4] Verification de MySQL...
where mysql >nul 2>nul
if %errorlevel% neq 0 (
    echo ✗ MySQL non trouvé. Veuillez installer MySQL
    echo   Telecharger depuis: https://dev.mysql.com/downloads/mysql/
    exit /b 1
)
echo ✓ MySQL detecté
echo.

REM Créer l'environnement virtuel
echo [3/4] Creation de l'environnement virtuel...
cd backend
if not exist venv (
    %PYTHON_CMD% -m venv venv
    call venv\Scripts\activate.bat
    echo ✓ Environnement virtuel cree
) else (
    call venv\Scripts\activate.bat
    echo ✓ Environnement virtuel existant active
)
echo.

REM Installer les dépendances
echo [4/4] Installation des dependances...
pip install --upgrade pip >nul 2>nul
pip install -r requirements.txt
if %errorlevel% equ 0 (
    echo ✓ Dependances installees
) else (
    echo ✗ Erreur lors de l'installation
    exit /b 1
)
echo.

REM Créer le fichier .env
if not exist .env (
    if exist .env.example (
        copy .env.example .env
        echo ✓ Fichier .env cree
    )
) else (
    echo ✓ Fichier .env existe deja
)
echo.

echo ╔════════════════════════════════════════════════╗
echo ║  ✓ Configuration terminee avec succes!        ║
echo ╚════════════════════════════════════════════════╝
echo.

echo Prochaines etapes:
echo.
echo 1. CREER LA BASE DE DONNEES:
echo    Ouvrir MySQL et executer:
echo    source C:\...ProjetB\DATABASE_SCHEMA.sql
echo    OU depuis PowerShell:
echo    mysql -u root -p ^< ..\DATABASE_SCHEMA.sql
echo.
echo 2. LANCER LE BACKEND (cette fenetre):
echo    python app.py
echo    Le serveur sera accessible a: http://localhost:5000
echo.
echo 3. LANCER LE FRONTEND (nouvelle PowerShell):
echo    cd ..\frontend
echo    python -m http.server 8000
echo    Accessible a: http://localhost:8000
echo.
echo 4. OUVRIR LE NAVIGATEUR:
echo    http://localhost:8000/index.html
echo.
echo Bonne chance! 🎉
echo.

pause
