from flask import Blueprint, render_template
from flask_login import login_required, current_user

main = Blueprint('main', __name__)

@main.route('/')
def index():
    """ Page d'accueil publique """
    return render_template('index.html')

@main.route('/dashboard')
@login_required
def dashboard():
    """ Espace utilisateur authentifié (Dashboard personnel) """
    return render_template('dashboard.html')