import os
import sqlite3
from datetime import datetime
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask import (
    Flask, render_template, request, redirect, url_for, 
    session, flash, send_from_directory, abort
)
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'hr-portal-secret-key-2026')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ==================== DATABASE ====================
def get_db():
    conn = sqlite3.connect('hr_portal.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    # Users
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'employee',
        full_name TEXT,
        email TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    # Documents confidentiels
    c.execute('''CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        filename TEXT NOT NULL,
        original_name TEXT NOT NULL,
        uploaded_by INTEGER,
        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (uploaded_by) REFERENCES users (id)
    )''')

    # Journal d'audit
    c.execute('''CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action TEXT NOT NULL,
        details TEXT,
        performed_by INTEGER,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (performed_by) REFERENCES users (id)
    )''')

    conn.commit()

    # Fixtures de démonstration
    c.execute('SELECT COUNT(*) FROM users')
    if c.fetchone()[0] == 0:
        demo_users = [
            ('admin', generate_password_hash('admin123'), 'admin', 'Admin RH', 'admin@rh.local'),
            ('tech', generate_password_hash('tech123'), 'technician', 'Jean Technicien', 'tech@rh.local'),
            ('emp', generate_password_hash('emp123'), 'employee', 'Marie Employée', 'marie@rh.local'),
        ]
        for u in demo_users:
            c.execute('INSERT INTO users (username, password_hash, role, full_name, email) VALUES (?,?,?,?,?)', u)

        conn.commit()

        # Documents de démo
        c.execute("INSERT INTO documents (user_id, filename, original_name, uploaded_by) VALUES (3, 'contrat_marie.pdf', 'Contrat de travail - Marie.pdf', 1)")
        c.execute("INSERT INTO documents (user_id, filename, original_name, uploaded_by) VALUES (3, 'fiche_paie_mai.pdf', 'Fiche de paie - Mai 2026.pdf', 1)")

        # Logs initiaux
        c.execute("INSERT INTO audit_logs (user_id, action, details, performed_by) VALUES (3, 'CREATE', 'Création du profil employé', 1)")
        c.execute("INSERT INTO audit_logs (user_id, action, details, performed_by) VALUES (1, 'LOGIN', 'Connexion administrateur', 1)")

        conn.commit()

    conn.close()

# ==================== HELPERS ====================
def get_user(user_id):
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return user

def log_action(user_id, action, details, performed_by):
    conn = get_db()
    conn.execute(
        'INSERT INTO audit_logs (user_id, action, details, performed_by) VALUES (?,?,?,?)',
        (user_id, action, details, performed_by)
    )
    conn.commit()
    conn.close()

def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Veuillez vous connecter.', 'warning')
                return redirect(url_for('login'))
            user = get_user(session['user_id'])
            if not user or user['role'] not in allowed_roles:
                flash('Accès refusé.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ==================== ROUTES ====================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip()

        if not username or not password:
            flash('Nom d\'utilisateur et mot de passe requis.', 'danger')
            return render_template('register.html')

        conn = get_db()
        try:
            conn.execute(
                'INSERT INTO users (username, password_hash, full_name, email) VALUES (?,?,?,?)',
                (username, generate_password_hash(password), full_name, email)
            )
            conn.commit()
            user_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
            log_action(user_id, 'REGISTER', f'Inscription de {username}', user_id)
            flash('Inscription réussie ! Vous pouvez maintenant vous connecter.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Ce nom d\'utilisateur existe déjà.', 'danger')
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['role'] = user['role']
            log_action(user['id'], 'LOGIN', f'Connexion de {username}', user['id'])
            flash(f'Bienvenue, {user["full_name"] or username} !', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Identifiants incorrects.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    if 'user_id' in session:
        log_action(session['user_id'], 'LOGOUT', 'Déconnexion', session['user_id'])
    session.clear()
    flash('Vous avez été déconnecté.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = get_user(session['user_id'])
    conn = get_db()
    documents = conn.execute(
        'SELECT * FROM documents WHERE user_id = ? ORDER BY upload_date DESC', 
        (user['id'],)
    ).fetchall()

    # Logs visibles pour admin/technicien
    logs = []
    if user['role'] in ('admin', 'technician'):
        logs = conn.execute('''
            SELECT a.*, u.username as performed_by_name 
            FROM audit_logs a 
            LEFT JOIN users u ON a.performed_by = u.id 
            ORDER BY a.timestamp DESC LIMIT 20
        ''').fetchall()

    conn.close()
    return render_template('dashboard.html', user=user, documents=documents, logs=logs)

# ==================== GESTION DOCUMENTS ====================
@app.route('/upload_document', methods=['POST'])
@role_required(['admin', 'technician', 'employee'])
def upload_document():
    user_id = int(request.form.get('user_id', session['user_id']))
    current_user = get_user(session['user_id'])

    # Employé ne peut uploader que sur son propre profil
    if current_user['role'] == 'employee' and user_id != current_user['id']:
        flash('Action non autorisée.', 'danger')
        return redirect(url_for('dashboard'))

    file = request.files.get('document')
    if not file or file.filename == '':
        flash('Aucun fichier sélectionné.', 'danger')
        return redirect(url_for('dashboard'))

    if not file.filename.lower().endswith('.pdf'):
        flash('Seuls les fichiers PDF sont acceptés.', 'danger')
        return redirect(url_for('dashboard'))

    filename = secure_filename(file.filename)
    unique_name = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
    file.save(filepath)

    conn = get_db()
    conn.execute(
        'INSERT INTO documents (user_id, filename, original_name, uploaded_by) VALUES (?,?,?,?)',
        (user_id, unique_name, filename, current_user['id'])
    )
    conn.commit()
    conn.close()

    log_action(user_id, 'UPLOAD', f'Téléversement du document {filename}', current_user['id'])
    flash('Document téléversé avec succès.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/documents/<int:doc_id>')
@role_required(['admin', 'technician', 'employee'])
def view_document(doc_id):
    conn = get_db()
    doc = conn.execute('SELECT * FROM documents WHERE id = ?', (doc_id,)).fetchone()
    conn.close()

    if not doc:
        abort(404)

    current_user = get_user(session['user_id'])
    if current_user['role'] == 'employee' and doc['user_id'] != current_user['id']:
        abort(403)

    return send_from_directory(app.config['UPLOAD_FOLDER'], doc['filename'], as_attachment=False)

# ==================== ADMIN / TECHNICIEN ====================
@app.route('/admin/users')
@role_required(['admin', 'technician'])
def admin_users():
    conn = get_db()
    users = conn.execute('SELECT * FROM users ORDER BY created_at DESC').fetchall()
    conn.close()
    current_user = get_user(session['user_id'])
    return render_template('admin_users.html', users=users, current_user=current_user)

@app.route('/admin/users/<int:user_id>/edit', methods=['POST'])
@role_required(['admin', 'technician'])
def edit_user(user_id):
    current_user = get_user(session['user_id'])
    full_name = request.form.get('full_name')
    email = request.form.get('email')
    role = request.form.get('role')

    # Technicien ne peut pas changer le rôle
    if current_user['role'] == 'technician' and role:
        role = None

    conn = get_db()
    user_before = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()

    conn.execute(
        'UPDATE users SET full_name = ?, email = ? WHERE id = ?',
        (full_name, email, user_id)
    )

    if role and current_user['role'] == 'admin':
        conn.execute('UPDATE users SET role = ? WHERE id = ?', (role, user_id))

    conn.commit()
    conn.close()

    log_action(user_id, 'UPDATE', f'Modification du profil par {current_user["username"]}', current_user['id'])
    flash('Utilisateur mis à jour avec succès.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/users/<int:user_id>/delete', methods=['POST'])
@role_required(['admin'])
def delete_user(user_id):
    current_user = get_user(session['user_id'])
    if user_id == current_user['id']:
        flash('Impossible de supprimer votre propre compte.', 'danger')
        return redirect(url_for('admin_users'))

    conn = get_db()
    conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.execute('DELETE FROM documents WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

    log_action(user_id, 'DELETE', f'Suppression du compte par {current_user["username"]}', current_user['id'])
    flash('Utilisateur supprimé.', 'success')
    return redirect(url_for('admin_users'))

# ==================== MAIN ====================
if __name__ == '__main__':
    init_db()
    print("\n✅ Application RH Portal démarrée avec succès !")
    print("   → http://127.0.0.1:5000")
    print("   Comptes de démo : admin/admin123 | tech/tech123 | emp/emp123\n")
    app.run(debug=True, host='0.0.0.0', port=5000)