"""
Modèles de données - Utilisation de SQLite natif pour simplicité et performance locale
"""
import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

def get_db():
    """Connexion à la base de données SQLite"""
    db_path = os.environ.get('DATABASE', 'panel_adm.db')
    if not os.path.isabs(db_path):
        # Chemin relatif depuis la racine du projet
        db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), db_path)
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialise les tables de la base de données"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Table utilisateurs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user' CHECK(role IN ('user', 'admin')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table statistiques serveur (pour graphiques)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS server_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            cpu_usage REAL NOT NULL,
            memory_usage REAL NOT NULL,
            disk_usage REAL NOT NULL,
            active_users INTEGER DEFAULT 0
        )
    ''')
    
    # Table alertes / seuils configurables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            metric TEXT NOT NULL,
            threshold REAL NOT NULL,
            enabled INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table logs de commandes (console admin)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS command_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            command TEXT NOT NULL,
            executed_by TEXT NOT NULL,
            status TEXT DEFAULT 'success',
            output TEXT,
            executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print("[OK] Base de données initialisée")

def seed_demo_data():
    """Pré-remplit la base avec des données de démonstration"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Vérifier si données déjà présentes
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return
    
    # Utilisateur admin
    admin_pass = os.getenv('ADMIN_PASSWORD', 'admin123')
    cursor.execute('''
        INSERT INTO users (username, email, password_hash, role)
        VALUES (?, ?, ?, ?)
    ''', ('admin', 'admin@panel-adm.local', generate_password_hash(admin_pass), 'admin'))
    
    # Utilisateur normal
    user_pass = os.getenv('DEMO_USER_PASSWORD', 'user123')
    cursor.execute('''
        INSERT INTO users (username, email, password_hash, role)
        VALUES (?, ?, ?, ?)
    ''', ('user1', 'user1@panel-adm.local', generate_password_hash(user_pass), 'user'))
    
    # Statistiques serveur de démo (dernières 24h simulées)
    import random
    base_time = datetime.now()
    for i in range(24):
        ts = base_time.replace(hour=i, minute=0, second=0)
        cursor.execute('''
            INSERT INTO server_stats (timestamp, cpu_usage, memory_usage, disk_usage, active_users)
            VALUES (?, ?, ?, ?, ?)
        ''', (ts, round(random.uniform(20, 85), 1), round(random.uniform(30, 75), 1), 
              round(random.uniform(45, 92), 1), random.randint(12, 48)))
    
    # Alertes par défaut
    cursor.execute('INSERT INTO alerts (metric, threshold) VALUES (?, ?)', ('cpu', 90.0))
    cursor.execute('INSERT INTO alerts (metric, threshold) VALUES (?, ?)', ('memory', 85.0))
    cursor.execute('INSERT INTO alerts (metric, threshold) VALUES (?, ?)', ('disk', 95.0))
    
    conn.commit()
    conn.close()
    print("[OK] Données de démonstration insérées")