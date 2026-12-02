@echo off
echo ===================================================
echo Initialisation de la Plateforme de Reservation
echo ===================================================

echo [1/3] Creation de l'environnement virtuel...
python -m venv venv
call venv\Scripts\activate

echo [2/3] Installation des dependances...
pip install -r requirements.txt

echo [3/3] Lancement de l'application Flask...
python app.py

pause
