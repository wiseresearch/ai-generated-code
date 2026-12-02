@echo off
echo ===================================================
echo   Installation des dependances de la Boutique...
echo ===================================================
pip install -r requirements.txt

echo.
echo ===================================================
echo   Demarrage du serveur Flask...
echo   L'application sera disponible sur http://127.0.0.1:5000
echo ===================================================
python app.py
pause