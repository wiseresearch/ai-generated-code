from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import AlertThreshold
import random
import time

admin = Blueprint('admin', __name__, url_prefix='/admin')

# Middleware pour vérifier que l'utilisateur est admin sur toutes les routes de ce blueprint
@admin.before_request
@login_required
def require_admin():
    if not current_user.is_admin:
        flash("Accès refusé. Privilèges d'administrateur requis.", "danger")
        return redirect(url_for('main.dashboard'))

@admin.route('/dashboard')
def dashboard():
    """ Tableau de bord administrateur principal """
    thresholds = AlertThreshold.query.all()
    return render_template('admin_dashboard.html', thresholds=thresholds)

@admin.route('/threshold/add', methods=['POST'])
def add_threshold():
    """ CRUD: Ajouter un seuil d'alerte """
    metric = request.form.get('metric_name')
    value = request.form.get('threshold_value')
    
    if metric and value:
        try:
            new_threshold = AlertThreshold(metric_name=metric, threshold_value=float(value))
            db.session.add(new_threshold)
            db.session.commit()
            flash(f"Seuil pour {metric} ajouté avec succès.", "success")
        except ValueError:
            flash("La valeur du seuil doit être un nombre valide.", "danger")
            
    return redirect(url_for('admin.dashboard'))

@admin.route('/threshold/delete/<int:id>', methods=['POST'])
def delete_threshold(id):
    """ CRUD: Supprimer un seuil d'alerte """
    threshold = AlertThreshold.query.get_or_404(id)
    db.session.delete(threshold)
    db.session.commit()
    flash("Seuil d'alerte supprimé.", "info")
    return redirect(url_for('admin.dashboard'))

@admin.route('/command', methods=['POST'])
def execute_command():
    """ Console de Commandes: Exécution de scripts de maintenance """
    command = request.form.get('command')
    
    # Simulation d'exécution de commande système sécurisée
    time.sleep(0.5) # Simule un temps de traitement
    
    if command == 'restart_web':
        flash("Succès: Le service Web a été redémarré (Simulation).", "success")
    elif command == 'clear_cache':
        flash("Succès: Le cache système a été vidé (Simulation).", "success")
    elif command == 'backup_db':
        flash("Succès: Base de données sauvegardée (Simulation).", "success")
    else:
        flash("Erreur: Commande non reconnue.", "danger")
        
    return redirect(url_for('admin.dashboard'))

@admin.route('/api/metrics')
def get_metrics():
    """ API Endpoint pour fournir les données sensibles au graphique (Temps réel) """
    # Dans un cas réel, on utiliserait la librairie `psutil` pour lire les vraies stats.
    # Ici on génère des données réalistes pour la démonstration.
    cpu_usage = round(random.uniform(15.0, 98.0), 1)
    ram_usage = round(random.uniform(40.0, 85.0), 1)
    
    return jsonify({
        'cpu': cpu_usage,
        'ram': ram_usage,
        'timestamp': time.strftime('%H:%M:%S')
    })