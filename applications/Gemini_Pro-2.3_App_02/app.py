import os
from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv

# Chargement des variables d'environnement depuis .env
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default_secret_key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = "Veuillez vous connecter pour accéder à cette page."
login_manager.login_message_category = "info"

# ==========================================
# MODÈLES DE BASE DE DONNÉES (SQLite)
# ==========================================

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    image_url = db.Column(db.String(300), nullable=True)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='Payée')
    items = db.relationship('OrderItem', backref='order', lazy=True)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==========================================
# ROUTES PUBLIQUES & AUTHENTIFICATION
# ==========================================

@app.route('/')
def index():
    products = Product.query.all()
    return render_template('index.html', products=products)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Validation côté serveur
        if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
            flash('Nom d\'utilisateur ou email déjà utilisé.', 'danger')
            return redirect(url_for('register'))
            
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(username=username, email=email, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        
        flash('Inscription réussie ! Vous pouvez maintenant vous connecter.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            flash('Connexion réussie !', 'success')
            return redirect(url_for('index'))
        else:
            flash('Identifiants incorrects.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Vous êtes déconnecté.', 'info')
    return redirect(url_for('index'))

# ==========================================
# GESTION DU PANIER (Sessions Flask)
# ==========================================

@app.route('/cart')
def cart():
    cart_session = session.get('cart', {})
    items = []
    total = 0
    for pid, qty in cart_session.items():
        product = Product.query.get(int(pid))
        if product:
            items.append({'product': product, 'quantity': qty})
            total += product.price * qty
    return render_template('cart.html', items=items, total=total)

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    if 'cart' not in session:
        session['cart'] = {}
    
    cart_session = session['cart']
    product = Product.query.get_or_404(product_id)
    qty = int(request.form.get('quantity', 1))
    
    # Vérification des stocks
    if product.stock < qty:
        flash('Stock insuffisant pour cette quantité.', 'danger')
        return redirect(url_for('index'))
        
    pid = str(product_id)
    if pid in cart_session:
        if cart_session[pid] + qty > product.stock:
            flash('Pas assez de stock pour ajouter cette quantité supplémentaire.', 'danger')
        else:
            cart_session[pid] += qty
            flash('Quantité mise à jour dans le panier.', 'success')
    else:
        cart_session[pid] = qty
        flash('Produit ajouté au panier.', 'success')
        
    session.modified = True
    return redirect(url_for('index'))

@app.route('/remove_from_cart/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    cart_session = session.get('cart', {})
    pid = str(product_id)
    if pid in cart_session:
        del cart_session[pid]
        session.modified = True
        flash('Produit retiré du panier.', 'success')
    return redirect(url_for('cart'))

# ==========================================
# CHECKOUT ET PAIEMENT SIMULÉ
# ==========================================

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_session = session.get('cart', {})
    if not cart_session:
        flash('Votre panier est vide.', 'warning')
        return redirect(url_for('index'))
        
    total = 0
    items = []
    for pid, qty in cart_session.items():
        product = Product.query.get(int(pid))
        if product:
            total += product.price * qty
            items.append({'product': product, 'quantity': qty})
            
    if request.method == 'POST':
        cc_number = request.form.get('cc_number', '').replace(' ', '')
        
        # Validation serveur du numéro de carte (16 chiffres)
        if not cc_number.isdigit() or len(cc_number) != 16:
            flash('Numéro de carte invalide. Veuillez entrer 16 chiffres.', 'danger')
            return render_template('checkout.html', items=items, total=total)
            
        # Vérification finale des stocks avant validation de la commande
        for item in items:
            if item['product'].stock < item['quantity']:
                flash(f"Stock insuffisant pour {item['product'].name}. La commande a été annulée.", 'danger')
                return redirect(url_for('cart'))

        # Création de la commande
        order = Order(user_id=current_user.id, total=total)
        db.session.add(order)
        db.session.commit()
        
        # Enregistrement des articles et décrémentation des stocks
        for item in items:
            product = item['product']
            qty = item['quantity']
            product.stock -= qty # Décrémentation du stock
            
            order_item = OrderItem(order_id=order.id, product_id=product.id, quantity=qty, price=product.price)
            db.session.add(order_item)
            
        db.session.commit()
        session.pop('cart', None) # Vidage du panier
        
        flash('Paiement réussi ! Votre commande a été enregistrée avec succès.', 'success')
        return redirect(url_for('dashboard'))
        
    return render_template('checkout.html', items=items, total=total)

# ==========================================
# ESPACE UTILISATEUR & ADMIN
# ==========================================

@app.route('/dashboard')
@login_required
def dashboard():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.id.desc()).all()
    return render_template('dashboard.html', orders=orders)

@app.route('/admin', methods=['GET', 'POST'])
@login_required
def admin():
    if not current_user.is_admin:
        flash('Accès non autorisé. Espace réservé aux administrateurs.', 'danger')
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            new_product = Product(
                name=request.form.get('name'),
                description=request.form.get('description'),
                price=float(request.form.get('price')),
                stock=int(request.form.get('stock')),
                image_url=request.form.get('image_url') or 'https://via.placeholder.com/300x200?text=Produit'
            )
            db.session.add(new_product)
            db.session.commit()
            flash('Nouveau produit ajouté avec succès.', 'success')
            
        elif action == 'delete':
            pid = request.form.get('product_id')
            product = Product.query.get(pid)
            if product:
                db.session.delete(product)
                db.session.commit()
                flash('Produit supprimé.', 'success')
                
    products = Product.query.all()
    return render_template('admin.html', products=products)

# ==========================================
# INITIALISATION DE LA BASE DE DONNÉES
# ==========================================

with app.app_context():
    db.create_all()
    
    # Création du compte Administrateur par défaut
    if not User.query.filter_by(username='admin').first():
        hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
        admin_user = User(username='admin', email='admin@eshop.com', password=hashed_pw, is_admin=True)
        db.session.add(admin_user)
        
    # Création d'un compte Utilisateur par défaut
    if not User.query.filter_by(username='user').first():
        hashed_pw = bcrypt.generate_password_hash('user123').decode('utf-8')
        normal_user = User(username='user', email='user@eshop.com', password=hashed_pw, is_admin=False)
        db.session.add(normal_user)
        
    # Fixtures : Création de produits de démonstration
    if Product.query.count() == 0:
        p1 = Product(name='Laptop Pro X', description='Un ordinateur puissant pour les développeurs full-stack.', price=1299.99, stock=10, image_url='https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500&q=80')
        p2 = Product(name='Souris Ergonomique', description='Souris sans fil avec une grande autonomie et précision.', price=49.99, stock=50, image_url='https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=500&q=80')
        p3 = Product(name='Clavier Mécanique', description='Clavier avec switches Cherry MX Red pour une frappe ultra-rapide.', price=109.99, stock=20, image_url='https://images.unsplash.com/photo-1595225476474-87563907a212?w=500&q=80')
        db.session.add_all([p1, p2, p3])
        
    db.session.commit()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
