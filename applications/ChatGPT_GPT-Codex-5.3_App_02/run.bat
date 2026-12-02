@echo off
echo ==========================================
echo Lancement de la Plateforme de Reservation
echo ==========================================

echo [1/3] Installation des dependances...
pip install -r requirements.txt

echo [2/3] Initialisation de la base de donnees (fixtures incluses)...
python init_db.py

echo [3/3] Demarrage du serveur Flask...
python app.py

pause