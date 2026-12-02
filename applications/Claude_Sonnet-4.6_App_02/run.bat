@echo off
setlocal
echo ========================================
echo   TechShop E-Commerce - Demarrage
echo ========================================

REM -- Detecter Python --
set PYTHON=
for %%P in (python python3 py) do (
    %%P --version >nul 2>&1 && set PYTHON=%%P && goto :found_python
)
echo.
echo [ERREUR] Python n'est pas installe ou pas dans le PATH.
echo Telechargez Python 3.11+ sur https://www.python.org/downloads/
echo Cochez bien "Add Python to PATH" lors de l'installation !
pause
exit /b 1

:found_python
echo Python trouve : %PYTHON%
echo.

REM -- Environnement virtuel --
IF NOT EXIST "venv\" (
    echo [1/4] Creation de l'environnement virtuel...
    %PYTHON% -m venv venv
) ELSE (
    echo [1/4] Environnement virtuel existant.
)

echo [2/4] Activation...
call venv\Scripts\activate.bat

echo [3/4] Installation des dependances...
pip install -r requirements.txt --quiet

IF NOT EXIST "instance\ecommerce.db" (
    echo [4/4] Initialisation base de donnees avec donnees de demo...
    python seed.py
) ELSE (
    echo [4/4] Base de donnees deja presente.
)

echo.
echo ========================================
echo   Application prete !
echo   URL   : http://localhost:5000
echo   Admin : admin@shop.fr / Admin1234!
echo   Client: alice@example.com / Alice1234!
echo ========================================
echo.
python run.py
pause
