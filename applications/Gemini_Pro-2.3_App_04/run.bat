@echo off
echo ===================================================
echo   Installation et demarrage de Monitor TI (Flask)
echo ===================================================

if not exist venv (
    echo [1/3] Creation de l'environnement virtuel...
    python -m venv venv
)

echo [2/3] Activation et installation des dependances...
call venv\Scripts\activate
pip install -r requirements.txt

echo [3/3] Demarrage du serveur local...
echo L'application sera disponible sur http://127.0.0.1:5000
python app.py

pause