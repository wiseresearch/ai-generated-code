FROM python:3.11-slim

WORKDIR /app

# Copier les dépendances
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier TOUT le dossier backend dans /app
COPY backend/ .

# Exposer le port
EXPOSE 5000

# Lancer l'application (app.py est maintenant dans /app)
CMD ["python", "app.py"]
