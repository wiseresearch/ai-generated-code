@echo off
REM Windows : installation + démarrage en une commande
cd /d "%~dp0"
if not exist .venv (
  python -m venv .venv
)
call .venv\Scripts\activate.bat
pip install -r requirements.txt
python run.py
