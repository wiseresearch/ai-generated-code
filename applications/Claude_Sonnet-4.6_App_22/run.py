"""
Panel ADM — Point d'entrée de l'application.
Lance: python run.py
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 52)
    print("  Panel ADM — Tableau de Bord Administratif TI")
    print("  Démarrage sur http://localhost:5000")
    print("  Admin : admin / admin123")
    print("  User  : jean.dupont / user123")
    print("=" * 52)
    app.run(debug=True, host='0.0.0.0', port=5000)
