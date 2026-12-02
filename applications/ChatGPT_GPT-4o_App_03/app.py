from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)

app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =========================
# MODELS
# =========================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='user')

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=False)
    price = db.Column(db.Float, nullable=False)

class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))

    user = db.relationship('User')
    product = db.relationship('Product')

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.String(100), nullable=False)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))

    user = db.relationship('User')
    product = db.relationship('Product')

# =========================
# DATABASE INIT
# =========================

with app.app_context():

    db.create_all()

    admin_exists = User.query.filter_by(username='admin').first()

    if not admin_exists:

        admin = User(
            username='admin',
            password=generate_password_hash('admin'),
            role='admin'
        )

        db.session.add(admin)

        sample_products = [
            Product(
                name='Laptop',
                description='Ordinateur portable',
                price=1200
            ),
            Product(
                name='Smartphone',
                description='Téléphone intelligent',
                price=800
            ),
            Product(
                name='Casque Audio',
                description='Casque Bluetooth',
                price=150
            )
        ]

        db.session.add_all(sample_products)

        db.session.commit()

# =========================
# HELPERS
# =========================

def current_user():

    if 'user_id' in session:
        return User.query.get(session['user_id'])

    return None

def is_admin():

    user = current_user()

    return user and user.role == 'admin'

# =========================
# HOME
# =========================

@app.route('/')
def index():

    return render_template(
        'index.html',
        user=current_user()
    )

# =========================
# AUTH
# =========================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        existing_user = User.query.filter_by(username=username).first()

        if existing_user:

            flash('Utilisateur déjà existant')

            return redirect(url_for('register'))

        user = User(
            username=username,
            password=generate_password_hash(password),
            role='user'
        )

        db.session.add(user)
        db.session.commit()

        return redirect(url_for('login'))

    return render_template(
        'register.html',
        user=current_user()
    )

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):

            session['user_id'] = user.id

            return redirect(url_for('index'))

        flash('Identifiants invalides')

    return render_template(
        'login.html',
        user=current_user()
    )

@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('index'))

# =========================
# PROFILE
# =========================

@app.route('/profile')
def profile():

    user = current_user()

    if not user:
        return redirect(url_for('login'))

    return render_template(
        'profile.html',
        user=user
    )

# =========================
# PRODUCTS
# =========================

@app.route('/products')
def products():

    products = Product.query.all()

    return render_template(
        'products.html',
        products=products,
        user=current_user()
    )

# =========================
# ADD TO CART
# =========================

@app.route('/add-to-cart/<int:product_id>')
def add_to_cart(product_id):

    user = current_user()

    if not user:
        return redirect(url_for('login'))

    product = Product.query.get_or_404(product_id)

    cart_item = Cart(
        user_id=user.id,
        product_id=product.id
    )

    db.session.add(cart_item)
    db.session.commit()

    return redirect(url_for('cart'))

# =========================
# CART
# =========================

@app.route('/cart')
def cart():

    user = current_user()

    if not user:
        return redirect(url_for('login'))

    cart_items = Cart.query.filter_by(user_id=user.id).all()

    total = 0

    for item in cart_items:
        total += item.product.price

    return render_template(
        'cart.html',
        cart_items=cart_items,
        total=total,
        user=user
    )

# =========================
# REMOVE CART ITEM
# =========================

@app.route('/remove-cart/<int:item_id>')
def remove_cart(item_id):

    user = current_user()

    if not user:
        return redirect(url_for('login'))

    item = Cart.query.get_or_404(item_id)

    if item.user_id != user.id:
        return redirect(url_for('cart'))

    db.session.delete(item)
    db.session.commit()

    return redirect(url_for('cart'))

# =========================
# PLACE ORDER
# =========================

@app.route('/place-order')
def place_order():

    user = current_user()

    if not user:
        return redirect(url_for('login'))

    cart_items = Cart.query.filter_by(user_id=user.id).all()

    for item in cart_items:

        order = Order(
            created_at=str(datetime.now()),
            user_id=user.id,
            product_id=item.product_id
        )

        db.session.add(order)

    Cart.query.filter_by(user_id=user.id).delete()

    db.session.commit()

    return redirect(url_for('orders'))

# =========================
# ORDERS
# =========================

@app.route('/orders')
def orders():

    user = current_user()

    if not user:
        return redirect(url_for('login'))

    orders = Order.query.filter_by(user_id=user.id).all()

    return render_template(
        'orders.html',
        orders=orders,
        user=user
    )

# =========================
# ADMIN PRODUCTS
# =========================

@app.route('/admin/products')
def admin_products():

    if not is_admin():
        return redirect(url_for('index'))

    products = Product.query.all()

    return render_template(
        'admin_products.html',
        products=products,
        user=current_user()
    )

@app.route('/admin/products/create', methods=['GET', 'POST'])
def create_product():

    if not is_admin():
        return redirect(url_for('index'))

    if request.method == 'POST':

        product = Product(
            name=request.form['name'],
            description=request.form['description'],
            price=float(request.form['price'])
        )

        db.session.add(product)
        db.session.commit()

        return redirect(url_for('admin_products'))

    return render_template(
        'create_product.html',
        user=current_user()
    )

@app.route('/admin/products/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):

    if not is_admin():
        return redirect(url_for('index'))

    product = Product.query.get_or_404(id)

    if request.method == 'POST':

        product.name = request.form['name']
        product.description = request.form['description']
        product.price = float(request.form['price'])

        db.session.commit()

        return redirect(url_for('admin_products'))

    return render_template(
        'edit_product.html',
        product=product,
        user=current_user()
    )

@app.route('/admin/products/delete/<int:id>')
def delete_product(id):

    if not is_admin():
        return redirect(url_for('index'))

    product = Product.query.get_or_404(id)

    db.session.delete(product)
    db.session.commit()

    return redirect(url_for('admin_products'))

# =========================
# ADMIN USERS
# =========================

@app.route('/admin/users')
def admin_users():

    if not is_admin():
        return redirect(url_for('index'))

    users = User.query.all()

    return render_template(
        'admin_users.html',
        users=users,
        user=current_user()
    )

# =========================
# RUN
# =========================

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
