from app import create_app

# Point d'entrée principal de l'application
app = create_app()

if __name__ == '__main__':
    # Démarrage du serveur de développement Flask
    app.run(debug=True, port=8000)
