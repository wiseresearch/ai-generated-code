from flask import Flask, render_template, request, jsonify, session, redirect, url_for, g
from flask_mysqldb import MySQL
import MySQLdb.cursors
import os
import sqlite3
from datetime import datetime

app = Flask(__name__)

app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-this-in-production')

app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD', '')
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB', 'ecommerce')
app.config['MYSQL_PORT'] = int(os.getenv('MYSQL_PORT', '3306'))
app.config['DB_BACKEND'] = os.getenv(
    'DB_BACKEND',
    'mysql' if app.config['MYSQL_PASSWORD'] else 'sqlite'
)
app.config['SQLITE_DB'] = os.getenv(
    'SQLITE_DB',
    os.path.join(app.root_path, 'data', 'ecommerce.sqlite')
)

mysql = None


class SQLiteCursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, params=None):
        query = self._translate_query(query)
        self.cursor.execute(query, params or ())

    def fetchone(self):
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def fetchall(self):
        return [dict(row) for row in self.cursor.fetchall()]

    def close(self):
        self.cursor.close()

    @property
    def lastrowid(self):
        return self.cursor.lastrowid

    @staticmethod
    def _translate_query(query):
        return (
            query.replace('%s', '?')
            .replace('TRUE', '1')
            .replace('NOW()', 'CURRENT_TIMESTAMP')
        )


class SQLiteConnection:
    def __init__(self, connection):
        self.connection = connection

    def cursor(self, *args, **kwargs):
        return SQLiteCursor(self.connection.cursor())

    def commit(self):
        self.connection.commit()


class SQLiteDatabase:
    @property
    def connection(self):
        if 'sqlite_db' not in g:
            init_sqlite_database()
            connection = sqlite3.connect(app.config['SQLITE_DB'])
            connection.row_factory = sqlite3.Row
            connection.execute('PRAGMA foreign_keys = ON')
            g.sqlite_db = SQLiteConnection(connection)
        return g.sqlite_db


def init_sqlite_database():
    os.makedirs(os.path.dirname(app.config['SQLITE_DB']), exist_ok=True)
    connection = sqlite3.connect(app.config['SQLITE_DB'])
    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                stock_quantity INTEGER DEFAULT 0,
                image_url TEXT,
                category TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS promo_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                discount_percentage REAL NOT NULL,
                min_order_value REAL DEFAULT 0,
                max_uses INTEGER DEFAULT NULL,
                uses_count INTEGER DEFAULT 0,
                valid_from TEXT DEFAULT CURRENT_TIMESTAMP,
                valid_until TEXT,
                is_active INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                order_date TEXT DEFAULT CURRENT_TIMESTAMP,
                total_amount REAL NOT NULL,
                status TEXT DEFAULT 'pending',
                shipping_address TEXT,
                promo_code_id INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
                FOREIGN KEY (promo_code_id) REFERENCES promo_codes(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                price_at_purchase REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS product_reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
                comment TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """)

        product_count = connection.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if product_count == 0:
            seed_sqlite_database(connection)
        connection.commit()
    finally:
        connection.close()


def seed_sqlite_database(connection):
    connection.executemany("""
        INSERT INTO products (name, description, price, stock_quantity, image_url, category)
        VALUES (?, ?, ?, ?, ?, ?)
    """, [
        ('Laptop Pro 15', 'High-performance laptop with 16GB RAM and 512GB SSD', 1299.99, 50, 'https://via.placeholder.com/300', 'Electronics'),
        ('Wireless Headphones', 'Noise-cancelling wireless headphones', 199.99, 100, 'https://via.placeholder.com/300', 'Electronics'),
        ('Smart Watch', 'Fitness tracking smartwatch with heart rate monitor', 299.99, 75, 'https://via.placeholder.com/300', 'Electronics'),
        ('Mechanical Keyboard', 'RGB mechanical keyboard with Cherry MX switches', 149.99, 60, 'https://via.placeholder.com/300', 'Accessories'),
        ('Gaming Mouse', 'High-precision gaming mouse with 16000 DPI', 79.99, 80, 'https://via.placeholder.com/300', 'Accessories'),
        ('USB-C Hub', '7-in-1 USB-C hub with HDMI and USB 3.0 ports', 49.99, 120, 'https://via.placeholder.com/300', 'Accessories'),
        ('Monitor 27"', '27-inch 4K monitor with HDR support', 449.99, 40, 'https://via.placeholder.com/300', 'Electronics'),
        ('Webcam HD', '1080p HD webcam with built-in microphone', 89.99, 90, 'https://via.placeholder.com/300', 'Electronics')
    ])

    connection.executemany("""
        INSERT INTO promo_codes (code, discount_percentage, min_order_value, max_uses, valid_until)
        VALUES (?, ?, ?, ?, ?)
    """, [
        ('SAVE10', 10.00, 50.00, 100, '2099-01-01 00:00:00'),
        ('SUMMER20', 20.00, 100.00, 50, '2099-01-01 00:00:00'),
        ('WELCOME15', 15.00, 0.00, 200, '2099-01-01 00:00:00')
    ])

    connection.execute("""
        INSERT INTO users (username, email, password_hash)
        VALUES (?, ?, ?)
    """, ('demo_user', 'demo@example.com', 'pbkdf2:sha256:260000$random_hash'))


if app.config['DB_BACKEND'] == 'mysql':
    mysql = MySQL(app)
else:
    mysql = SQLiteDatabase()


@app.teardown_appcontext
def close_sqlite_connection(exception=None):
    sqlite_db = g.pop('sqlite_db', None)
    if sqlite_db is not None:
        sqlite_db.connection.close()


def get_db_status():
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        return {'ok': True}
    except (MySQLdb.Error, sqlite3.Error) as error:
        return {'ok': False, 'error': str(error)}


@app.errorhandler(MySQLdb.Error)
def handle_database_error(error):
    message = (
        "Impossible de se connecter à MySQL. Vérifiez MYSQL_HOST, MYSQL_PORT, "
        "MYSQL_USER, MYSQL_PASSWORD et MYSQL_DB, puis importez schema.sql si besoin."
    )

    if request.path.startswith('/api/'):
        return jsonify({'error': message, 'details': str(error)}), 503

    return render_template(
        'database_error.html',
        message=message,
        details=str(error),
        db_config={
            'host': app.config['MYSQL_HOST'],
            'port': app.config['MYSQL_PORT'],
            'user': app.config['MYSQL_USER'],
            'database': app.config['MYSQL_DB'],
            'password_set': bool(app.config['MYSQL_PASSWORD'])
        }
    ), 503


@app.route('/health')
def health():
    db_status = get_db_status()
    status_code = 200 if db_status['ok'] else 503
    return jsonify({
        'app': 'ok',
        'database': db_status,
        'config': {
            'backend': app.config['DB_BACKEND'],
            'host': app.config['MYSQL_HOST'],
            'port': app.config['MYSQL_PORT'],
            'user': app.config['MYSQL_USER'],
            'database': app.config['MYSQL_DB'],
            'sqlite_db': app.config['SQLITE_DB'],
            'password_set': bool(app.config['MYSQL_PASSWORD'])
        }
    }), status_code

@app.route('/')
def index():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    cursor.close()
    return render_template('index.html', products=products)

@app.route('/api/products')
def api_products():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    search_name = request.args.get('name', '')
    min_price = request.args.get('min_price', '')
    max_price = request.args.get('max_price', '')
    
    query = "SELECT * FROM products WHERE 1=1"
    params = []
    
    if search_name:
        query += " AND name LIKE %s"
        params.append(f'%{search_name}%')
    
    if min_price:
        query += " AND price >= %s"
        params.append(float(min_price))
    
    if max_price:
        query += " AND price <= %s"
        params.append(float(max_price))
    
    cursor.execute(query, params)
    products = cursor.fetchall()
    cursor.close()
    return jsonify(products)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    
    cursor.execute("""
        SELECT r.*, u.username 
        FROM product_reviews r 
        JOIN users u ON r.user_id = u.id 
        WHERE r.product_id = %s 
        ORDER BY r.created_at DESC
    """, (product_id,))
    reviews = cursor.fetchall()
    
    cursor.execute("SELECT AVG(rating) as avg_rating FROM product_reviews WHERE product_id = %s", (product_id,))
    avg_rating = cursor.fetchone()
    
    cursor.close()
    return render_template('product.html', product=product, reviews=reviews, avg_rating=avg_rating)

@app.route('/cart')
def cart():
    cart_items = session.get('cart', [])
    total = sum(item['price'] * item['quantity'] for item in cart_items)
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    data = request.json
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    cart = session.get('cart', [])
    
    existing_item = next((item for item in cart if item['id'] == product_id), None)
    if existing_item:
        existing_item['quantity'] += quantity
    else:
        cart.append({
            'id': product['id'],
            'name': product['name'],
            'price': float(product['price']),
            'image_url': product['image_url'],
            'quantity': quantity
        })
    
    session['cart'] = cart
    return jsonify({'success': True, 'cart_count': len(cart)})

@app.route('/api/cart/remove', methods=['POST'])
def remove_from_cart():
    data = request.json
    product_id = data.get('product_id')
    
    cart = session.get('cart', [])
    cart = [item for item in cart if item['id'] != product_id]
    session['cart'] = cart
    
    return jsonify({'success': True, 'cart_count': len(cart)})

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    data = request.json
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)
    
    cart = session.get('cart', [])
    for item in cart:
        if item['id'] == product_id:
            item['quantity'] = quantity
            break
    
    session['cart'] = cart
    return jsonify({'success': True})

@app.route('/api/cart/count')
def cart_count():
    cart_items = session.get('cart', [])
    count = sum(item.get('quantity', 0) for item in cart_items)
    return jsonify({'count': count})

@app.route('/api/promo/validate', methods=['POST'])
def validate_promo():
    data = request.json
    code = data.get('code', '').upper()
    cart_total = data.get('cart_total', 0)
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("""
        SELECT * FROM promo_codes 
        WHERE code = %s AND is_active = TRUE 
        AND valid_from <= NOW() 
        AND (valid_until IS NULL OR valid_until >= NOW())
    """, (code,))
    promo = cursor.fetchone()
    
    if not promo:
        cursor.close()
        return jsonify({'valid': False, 'message': 'Code promo invalide'})
    
    if promo['min_order_value'] > cart_total:
        cursor.close()
        return jsonify({'valid': False, 'message': f'Minimum d\'achat: {promo["min_order_value"]}€'})
    
    if promo['max_uses'] and promo['uses_count'] >= promo['max_uses']:
        cursor.close()
        return jsonify({'valid': False, 'message': 'Code promo épuisé'})
    
    cursor.close()
    session['promo_code'] = {
        'code': promo['code'],
        'discount': float(promo['discount_percentage']),
        'promo_id': promo['id']
    }
    
    return jsonify({
        'valid': True,
        'discount': float(promo['discount_percentage']),
        'message': f'Code appliqué: -{promo["discount_percentage"]}%'
    })

@app.route('/checkout')
def checkout():
    cart_items = session.get('cart', [])
    if not cart_items:
        return redirect(url_for('index'))
    
    subtotal = sum(item['price'] * item['quantity'] for item in cart_items)
    discount = 0
    
    if 'promo_code' in session:
        discount = subtotal * (session['promo_code']['discount'] / 100)
    
    total = subtotal - discount
    return render_template('checkout.html', cart_items=cart_items, subtotal=subtotal, discount=discount, total=total)

@app.route('/api/checkout', methods=['POST'])
def process_checkout():
    data = request.json
    cart_items = session.get('cart', [])
    
    if not cart_items:
        return jsonify({'error': 'Panier vide'}), 400
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    subtotal = sum(item['price'] * item['quantity'] for item in cart_items)
    discount = 0
    promo_code_id = None
    
    if 'promo_code' in session:
        discount = subtotal * (session['promo_code']['discount'] / 100)
        promo_code_id = session['promo_code']['promo_id']
        
        cursor.execute("UPDATE promo_codes SET uses_count = uses_count + 1 WHERE id = %s", (promo_code_id,))
    
    total = subtotal - discount
    
    cursor.execute("""
        INSERT INTO orders (user_id, total_amount, status, shipping_address, promo_code_id)
        VALUES (%s, %s, %s, %s, %s)
    """, (None, total, 'completed', data.get('address', ''), promo_code_id))
    
    order_id = cursor.lastrowid
    
    for item in cart_items:
        cursor.execute("""
            INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase)
            VALUES (%s, %s, %s, %s)
        """, (order_id, item['id'], item['quantity'], item['price']))
        
        cursor.execute("UPDATE products SET stock_quantity = stock_quantity - %s WHERE id = %s", 
                      (item['quantity'], item['id']))
    
    mysql.connection.commit()
    cursor.close()
    
    session.pop('cart', None)
    session.pop('promo_code', None)
    
    return jsonify({'success': True, 'order_id': order_id})

@app.route('/order/<order_id>')
def order_detail(order_id):
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
    order = cursor.fetchone()
    
    if not order:
        cursor.close()
        return render_template('order_history.html', error='Commande non trouvée')
    
    cursor.execute("""
        SELECT oi.*, p.name, p.image_url 
        FROM order_items oi 
        JOIN products p ON oi.product_id = p.id 
        WHERE oi.order_id = %s
    """, (order_id,))
    items = cursor.fetchall()
    cursor.close()
    
    return render_template('order_history.html', order=order, items=items)

@app.route('/order-history')
def order_history():
    return render_template('order_history.html')

@app.route('/api/review/add', methods=['POST'])
def add_review():
    data = request.json
    product_id = data.get('product_id')
    rating = data.get('rating')
    comment = data.get('comment', '')
    
    if not rating or not product_id:
        return jsonify({'error': 'Données manquantes'}), 400
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    cursor.execute("""
        INSERT INTO product_reviews (product_id, user_id, rating, comment)
        VALUES (%s, %s, %s, %s)
    """, (product_id, 1, rating, comment))
    
    mysql.connection.commit()
    cursor.close()
    
    return jsonify({'success': True})

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('index'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(
        debug=os.getenv('FLASK_DEBUG', '1') == '1',
        host=os.getenv('FLASK_HOST', '127.0.0.1'),
        port=int(os.getenv('FLASK_PORT', '5000'))
    )
