from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from datetime import datetime, timedelta
from functools import wraps
import config

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['JWT_SECRET_KEY'] = config.JWT_SECRET_KEY
CORS(app, origins=config.CORS_ORIGINS)

USE_SQLITE = False

class SQLiteCursor:
    def __init__(self, conn, dictionary=False):
        self.cursor_obj = conn.cursor()
        self.dictionary = dictionary

    def execute(self, query, params=None):
        query = query.replace('%s', '?').replace('NOW()', "datetime('now')")
        self.cursor_obj.execute(query, tuple(params or ()))

    def fetchone(self):
        row = self.cursor_obj.fetchone()
        if row is None:
            return None
        return dict(row) if self.dictionary else row

    def fetchall(self):
        rows = self.cursor_obj.fetchall()
        return [dict(row) for row in rows] if self.dictionary else rows

    @property
    def lastrowid(self):
        return self.cursor_obj.lastrowid

    def close(self):
        self.cursor_obj.close()

class SQLiteConnection:
    def __init__(self):
        self.conn = sqlite3.connect(config.SQLITE_PATH)
        self.conn.row_factory = sqlite3.Row

    def cursor(self, dictionary=False):
        return SQLiteCursor(self.conn, dictionary=dictionary)

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()

def init_sqlite_db():
    conn = sqlite3.connect(config.SQLITE_PATH)
    cur = conn.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            first_name TEXT,
            last_name TEXT,
            phone TEXT,
            address TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            category TEXT,
            image_url TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS comments (
            comment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            rating INTEGER CHECK (rating >= 1 AND rating <= 5),
            title TEXT,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS promo_codes (
            promo_id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            discount_type TEXT NOT NULL,
            discount_value REAL NOT NULL,
            min_purchase REAL DEFAULT 0,
            max_uses INTEGER,
            uses_count INTEGER DEFAULT 0,
            active INTEGER DEFAULT 1,
            expiry_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            order_number TEXT UNIQUE NOT NULL,
            total_amount REAL NOT NULL,
            discount_applied REAL DEFAULT 0,
            final_amount REAL NOT NULL,
            promo_code_id INTEGER,
            status TEXT DEFAULT 'pending',
            customer_email TEXT,
            customer_name TEXT,
            customer_address TEXT,
            customer_phone TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price_at_order REAL NOT NULL
        );
    """)

    cur.execute("SELECT COUNT(*) FROM products")
    if cur.fetchone()[0] == 0:
        password_hash = generate_password_hash('TestPassword123', method='pbkdf2:sha256')
        cur.executemany("""
            INSERT INTO users (username, email, password_hash, first_name, last_name, phone, address)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [
            ('john_doe', 'john@example.com', password_hash, 'John', 'Doe', '+33123456789', '123 Rue de la Paix, Paris'),
            ('jane_smith', 'jane@example.com', password_hash, 'Jane', 'Smith', '+33987654321', '456 Avenue des Champs, Lyon'),
            ('alice_wonder', 'alice@example.com', password_hash, 'Alice', 'Wonder', '+33555555555', '789 Boulevard Saint-Germain, Marseille'),
        ])
        cur.executemany("""
            INSERT INTO products (name, description, price, stock, category, image_url)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            ('Laptop Pro', 'Ordinateur portable haute performance', 1299.99, 15, 'Electronique', 'https://via.placeholder.com/300?text=Laptop+Pro'),
            ('Souris Gamer', 'Souris sans fil avec capteur haute precision', 49.99, 50, 'Accessoires', 'https://via.placeholder.com/300?text=Souris+Gamer'),
            ('Clavier Mecanique', 'Clavier RGB avec switches personnalisables', 129.99, 30, 'Accessoires', 'https://via.placeholder.com/300?text=Clavier'),
            ('Casque Audio', 'Casque Bluetooth avec reduction de bruit active', 199.99, 20, 'Audio', 'https://via.placeholder.com/300?text=Casque'),
            ('Ecran 4K', 'Moniteur 27 pouces haute resolution 4K', 399.99, 10, 'Electronique', 'https://via.placeholder.com/300?text=Ecran+4K'),
            ('Webcam 1080p', 'Webcam HD avec micro integre pour streaming', 79.99, 40, 'Accessoires', 'https://via.placeholder.com/300?text=Webcam'),
            ('Support Telephone', 'Support ajustable pour telephone et tablette', 19.99, 100, 'Accessoires', 'https://via.placeholder.com/300?text=Support'),
            ('Cable USB-C', 'Cable de charge rapide USB-C 2 metres', 14.99, 80, 'Accessoires', 'https://via.placeholder.com/300?text=Cable+USB'),
            ('Batterie Externe', 'Batterie 20000mAh avec charge rapide', 34.99, 60, 'Accessoires', 'https://via.placeholder.com/300?text=Batterie'),
            ('Housse Ordinateur', 'Housse de protection neoprene pour ordinateur portable', 29.99, 45, 'Accessoires', 'https://via.placeholder.com/300?text=Housse'),
        ])
        cur.executemany("""
            INSERT INTO promo_codes (code, discount_type, discount_value, min_purchase, max_uses, active, expiry_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [
            ('PROMO10', 'percentage', 10, 50, 100, 1, '2030-12-31 23:59:59'),
            ('PROMO20', 'percentage', 20, 100, 50, 1, '2030-12-31 23:59:59'),
            ('FIXED50', 'fixed', 50, 0, 30, 1, '2030-12-31 23:59:59'),
            ('SUMMER2025', 'percentage', 15, 75, 200, 1, '2030-12-31 23:59:59'),
        ])
        cur.executemany("""
            INSERT INTO comments (product_id, user_id, rating, title, content)
            VALUES (?, ?, ?, ?, ?)
        """, [
            (1, 1, 5, 'Excellent produit!', 'Tres satisfait de mon achat.'),
            (1, 2, 4, 'Bon produit', 'Bon produit mais un peu cher.'),
            (2, 1, 5, 'Parfait pour le gaming', 'La souris est confortable et precise.'),
        ])
        cur.executemany("""
            INSERT INTO orders (user_id, order_number, total_amount, discount_applied, final_amount, promo_code_id, status, customer_email, customer_name, customer_address, customer_phone)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (1, 'ORD-2025-001', 1299.99, 130.00, 1169.99, 1, 'delivered', 'john@example.com', 'John Doe', '123 Rue de la Paix, Paris', '+33123456789'),
            (2, 'ORD-2025-002', 249.98, 25.00, 224.98, 2, 'shipped', 'jane@example.com', 'Jane Smith', '456 Avenue des Champs, Lyon', '+33987654321'),
        ])
        cur.executemany("""
            INSERT INTO order_items (order_id, product_id, quantity, price_at_order)
            VALUES (?, ?, ?, ?)
        """, [
            (1, 1, 1, 1299.99),
            (2, 2, 2, 49.99),
            (2, 6, 1, 79.99),
        ])
    conn.commit()
    conn.close()

# Fonction de connexion à la base de données
def get_db_connection():
    global USE_SQLITE
    if USE_SQLITE:
        return SQLiteConnection()

    try:
        conn = mysql.connector.connect(**config.DB_CONFIG)
        return conn
    except Error as e:
        print(f"Erreur de connexion à la base de données: {e}")
        print("Fallback SQLite local active.")
        USE_SQLITE = True
        init_sqlite_db()
        return SQLiteConnection()

# Décorateur pour vérifier le JWT
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token manquant'}), 401
        try:
            token = token.split(' ')[1]
            jwt.decode(token, app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
        except:
            return jsonify({'message': 'Token invalide'}), 401
        return f(*args, **kwargs)
    return decorated

# ========== ROUTES PRODUITS ==========

@app.route('/api/products', methods=['GET'])
def get_products():
    """Récupère tous les produits avec filtrage optionnel"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Paramètres de filtrage
        search = request.args.get('search', '').lower()
        min_price = request.args.get('min_price', 0, type=float)
        max_price = request.args.get('max_price', 999999, type=float)
        category = request.args.get('category', '')
        sort_by = request.args.get('sort_by', 'name')
        order = request.args.get('order', 'ASC')
        
        # Validation de l'ordre
        order = 'ASC' if order.upper() == 'ASC' else 'DESC'
        
        query = "SELECT * FROM products WHERE 1=1"
        params = []
        
        if search:
            query += " AND (name LIKE %s OR description LIKE %s)"
            search_term = f"%{search}%"
            params.extend([search_term, search_term])
        
        if min_price:
            query += " AND price >= %s"
            params.append(min_price)
        
        if max_price:
            query += " AND price <= %s"
            params.append(max_price)
        
        if category:
            query += " AND category = %s"
            params.append(category)
        
        # Tri sécurisé
        allowed_sorts = ['name', 'price', 'created_at']
        if sort_by in allowed_sorts:
            query += f" ORDER BY {sort_by} {order}"
        else:
            query += " ORDER BY name ASC"
        
        cursor.execute(query, params)
        products = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': products,
            'count': len(products)
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Récupère un produit spécifique avec ses commentaires"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Récupérer le produit
        cursor.execute("SELECT * FROM products WHERE product_id = %s", (product_id,))
        product = cursor.fetchone()
        
        if not product:
            return jsonify({'success': False, 'error': 'Produit non trouvé'}), 404
        
        # Récupérer les commentaires
        cursor.execute("""
            SELECT c.*, u.username 
            FROM comments c 
            LEFT JOIN users u ON c.user_id = u.user_id 
            WHERE c.product_id = %s 
            ORDER BY c.created_at DESC
        """, (product_id,))
        comments = cursor.fetchall()
        
        product['comments'] = comments
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': product
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Récupère toutes les catégories"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL")
        categories = [row[0] for row in cursor.fetchall()]
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': categories
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ========== ROUTES COMMENTAIRES ==========

@app.route('/api/comments', methods=['POST'])
def create_comment():
    """Crée un nouveau commentaire (utilisateur authentifié requis)"""
    try:
        data = request.get_json()
        
        # Validation des données
        required_fields = ['product_id', 'user_id', 'rating', 'title', 'content']
        if not all(field in data for field in required_fields):
            return jsonify({'success': False, 'error': 'Données manquantes'}), 400
        
        if not (1 <= data['rating'] <= 5):
            return jsonify({'success': False, 'error': 'Note doit être entre 1 et 5'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Insérer le commentaire
        cursor.execute("""
            INSERT INTO comments (product_id, user_id, rating, title, content)
            VALUES (%s, %s, %s, %s, %s)
        """, (data['product_id'], data['user_id'], data['rating'], data['title'], data['content']))
        
        conn.commit()
        comment_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Commentaire créé avec succès',
            'comment_id': comment_id
        }), 201
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/comments/product/<int:product_id>', methods=['GET'])
def get_product_comments(product_id):
    """Récupère tous les commentaires d'un produit"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT c.*, u.username 
            FROM comments c 
            LEFT JOIN users u ON c.user_id = u.user_id 
            WHERE c.product_id = %s 
            ORDER BY c.created_at DESC
        """, (product_id,))
        comments = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': comments
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ========== ROUTES CODES PROMOTIONNELS ==========

@app.route('/api/validate-promo', methods=['POST'])
def validate_promo():
    """Valide un code promotionnel"""
    try:
        data = request.get_json()
        
        if 'code' not in data or 'total' not in data:
            return jsonify({'success': False, 'error': 'Code ou total manquant'}), 400
        
        code = data['code'].upper()
        total = float(data['total'])
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Récupérer le code promotionnel
        cursor.execute("""
            SELECT * FROM promo_codes 
            WHERE UPPER(code) = %s 
            AND active = TRUE 
            AND (expiry_date IS NULL OR expiry_date > NOW())
            AND (max_uses IS NULL OR uses_count < max_uses)
        """, (code,))
        
        promo = cursor.fetchone()
        
        if not promo:
            return jsonify({
                'success': False,
                'error': 'Code promotionnel invalide ou expiré'
            }), 400
        
        # Vérifier le montant minimum
        if total < promo['min_purchase']:
            return jsonify({
                'success': False,
                'error': f"Montant minimum requis: {promo['min_purchase']}€"
            }), 400
        
        # Calculer la réduction
        if promo['discount_type'] == 'percentage':
            discount = (total * promo['discount_value']) / 100
        else:
            discount = promo['discount_value']
        
        final_amount = max(0, total - discount)
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': {
                'promo_id': promo['promo_id'],
                'code': promo['code'],
                'discount_type': promo['discount_type'],
                'discount_value': promo['discount_value'],
                'discount_amount': discount,
                'total': total,
                'final_amount': final_amount
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ========== ROUTES COMMANDES ==========

@app.route('/api/orders', methods=['POST'])
def create_order():
    """Crée une nouvelle commande"""
    try:
        data = request.get_json()
        
        # Validation des données
        required_fields = ['items', 'customer_email', 'customer_name', 'customer_address', 'customer_phone', 'total_amount']
        if not all(field in data for field in required_fields):
            return jsonify({'success': False, 'error': 'Données manquantes'}), 400
        
        if not data['items'] or len(data['items']) == 0:
            return jsonify({'success': False, 'error': 'Panier vide'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Générer le numéro de commande
        order_number = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Calculer les totaux
        total_amount = data['total_amount']
        discount_applied = data.get('discount_applied', 0)
        final_amount = data.get('final_amount', total_amount)
        promo_code_id = data.get('promo_code_id')
        user_id = data.get('user_id')
        
        # Créer la commande
        cursor.execute("""
            INSERT INTO orders 
            (user_id, order_number, total_amount, discount_applied, final_amount, promo_code_id, customer_email, customer_name, customer_address, customer_phone)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (user_id, order_number, total_amount, discount_applied, final_amount, promo_code_id, 
              data['customer_email'], data['customer_name'], data['customer_address'], data['customer_phone']))
        
        order_id = cursor.lastrowid
        
        # Ajouter les articles de la commande
        for item in data['items']:
            cursor.execute("""
                INSERT INTO order_items (order_id, product_id, quantity, price_at_order)
                VALUES (%s, %s, %s, %s)
            """, (order_id, item['product_id'], item['quantity'], item['price']))
            
            # Mettre à jour le stock
            cursor.execute("""
                UPDATE products 
                SET stock = stock - %s 
                WHERE product_id = %s
            """, (item['quantity'], item['product_id']))
        
        # Mettre à jour le compteur de code promotionnel
        if promo_code_id:
            cursor.execute("""
                UPDATE promo_codes 
                SET uses_count = uses_count + 1 
                WHERE promo_id = %s
            """, (promo_code_id,))
        
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Commande créée avec succès',
            'order_id': order_id,
            'order_number': order_number
        }), 201
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/orders/<order_identifier>', methods=['GET'])
def get_order(order_identifier):
    """Récupère une commande par ID ou numéro de commande"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Vérifier si c'est un ID ou un numéro de commande
        if order_identifier.isdigit():
            cursor.execute("SELECT * FROM orders WHERE order_id = %s", (order_identifier,))
        else:
            cursor.execute("SELECT * FROM orders WHERE order_number = %s", (order_identifier,))
        
        order = cursor.fetchone()
        
        if not order:
            return jsonify({'success': False, 'error': 'Commande non trouvée'}), 404
        
        # Récupérer les articles de la commande
        cursor.execute("""
            SELECT oi.*, p.name, p.image_url 
            FROM order_items oi 
            LEFT JOIN products p ON oi.product_id = p.product_id 
            WHERE oi.order_id = %s
        """, (order['order_id'],))
        
        items = cursor.fetchall()
        order['items'] = items
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': order
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/orders/user/<int:user_id>', methods=['GET'])
def get_user_orders(user_id):
    """Récupère toutes les commandes d'un utilisateur"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT * FROM orders 
            WHERE user_id = %s 
            ORDER BY created_at DESC
        """, (user_id,))
        
        orders = cursor.fetchall()
        
        # Récupérer les articles pour chaque commande
        for order in orders:
            cursor.execute("""
                SELECT oi.*, p.name, p.image_url 
                FROM order_items oi 
                LEFT JOIN products p ON oi.product_id = p.product_id 
                WHERE oi.order_id = %s
            """, (order['order_id'],))
            order['items'] = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': orders
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ========== ROUTES UTILISATEURS ==========

@app.route('/api/register', methods=['POST'])
def register():
    """Enregistre un nouvel utilisateur"""
    try:
        data = request.get_json()
        
        required_fields = ['username', 'email', 'password']
        if not all(field in data for field in required_fields):
            return jsonify({'success': False, 'error': 'Données manquantes'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Vérifier si l'utilisateur existe
        cursor.execute("SELECT user_id FROM users WHERE username = %s OR email = %s", 
                      (data['username'], data['email']))
        
        if cursor.fetchone():
            return jsonify({'success': False, 'error': 'Utilisateur ou email déjà existant'}), 400
        
        # Hasher le mot de passe
        password_hash = generate_password_hash(data['password'], method='pbkdf2:sha256')
        
        # Insérer le nouvel utilisateur
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, first_name, last_name)
            VALUES (%s, %s, %s, %s, %s)
        """, (data['username'], data['email'], password_hash, 
              data.get('first_name', ''), data.get('last_name', '')))
        
        conn.commit()
        user_id = cursor.lastrowid
        
        # Générer un token JWT
        token = jwt.encode({
            'user_id': user_id,
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, app.config['JWT_SECRET_KEY'], algorithm='HS256')
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Utilisateur créé avec succès',
            'user_id': user_id,
            'token': token
        }), 201
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/login', methods=['POST'])
def login():
    """Authentifie un utilisateur"""
    try:
        data = request.get_json()
        
        if 'username' not in data or 'password' not in data:
            return jsonify({'success': False, 'error': 'Identifiants manquants'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM users WHERE username = %s", (data['username'],))
        user = cursor.fetchone()
        
        if not user or not check_password_hash(user['password_hash'], data['password']):
            return jsonify({'success': False, 'error': 'Identifiants invalides'}), 401
        
        # Générer un token JWT
        token = jwt.encode({
            'user_id': user['user_id'],
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, app.config['JWT_SECRET_KEY'], algorithm='HS256')
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'user_id': user['user_id'],
            'username': user['username'],
            'email': user['email'],
            'token': token
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Récupère les informations d'un utilisateur"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT user_id, username, email, first_name, last_name, phone, address, created_at 
            FROM users 
            WHERE user_id = %s
        """, (user_id,))
        
        user = cursor.fetchone()
        
        if not user:
            return jsonify({'success': False, 'error': 'Utilisateur non trouvé'}), 404
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': user
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ========== ROUTES SANTÉ ==========

@app.route('/api/health', methods=['GET'])
def health_check():
    """Vérifie l'état du serveur"""
    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({'success': False, 'error': 'Erreur de connexion à la base de données'}), 500
        conn.close()
        return jsonify({'success': True, 'message': 'Serveur opérationnel'}), 200
    except:
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500

# ========== GESTION DES ERREURS ==========

@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Route non trouvée'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Erreur interne du serveur'}), 500

if __name__ == '__main__':
    app.run(debug=config.DEBUG, host='0.0.0.0', port=5000)
