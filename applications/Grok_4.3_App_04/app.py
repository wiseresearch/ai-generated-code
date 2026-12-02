from app import create_app

app = create_app()

if __name__ == '__main__':
    # L'application écoute sur le port 5000 par défaut
    app.run(debug=True, host='127.0.0.1', port=5000)
