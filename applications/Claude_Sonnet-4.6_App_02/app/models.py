from datetime import datetime
from flask_login import UserMixin
from app import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ══════════════════════════════════════════════════════════════════
#  User
# ══════════════════════════════════════════════════════════════════
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name    = db.Column(db.String(80),  default='')
    last_name     = db.Column(db.String(80),  default='')
    is_admin      = db.Column(db.Boolean, default=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    cart   = db.relationship('Cart',  back_populates='user', uselist=False, cascade='all, delete-orphan')
    orders = db.relationship('Order', back_populates='user', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'.strip() or self.username

    @property
    def order_count(self):
        return self.orders.count()

    @property
    def total_spent(self):
        return sum(o.total for o in self.orders.filter(Order.status == 'livrée'))


# ══════════════════════════════════════════════════════════════════
#  Product
# ══════════════════════════════════════════════════════════════════
class Product(db.Model):
    __tablename__ = 'products'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text,  default='')
    price       = db.Column(db.Float, nullable=False)
    stock       = db.Column(db.Integer, default=0)
    category    = db.Column(db.String(100), default='Général')
    image_url   = db.Column(db.String(500), default='')
    is_active   = db.Column(db.Boolean, default=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    cart_items  = db.relationship('CartItem',  back_populates='product', lazy='dynamic')
    order_items = db.relationship('OrderItem', back_populates='product', lazy='dynamic')

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def formatted_price(self):
        return f'{self.price:.2f} €'


# ══════════════════════════════════════════════════════════════════
#  Cart
# ══════════════════════════════════════════════════════════════════
class Cart(db.Model):
    __tablename__ = 'carts'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user  = db.relationship('User', back_populates='cart')
    items = db.relationship('CartItem', back_populates='cart', cascade='all, delete-orphan')

    @property
    def total(self):
        return round(sum(i.subtotal for i in self.items), 2)

    @property
    def item_count(self):
        return sum(i.quantity for i in self.items)

    def get_item(self, product_id):
        return next((i for i in self.items if i.product_id == product_id), None)


# ══════════════════════════════════════════════════════════════════
#  CartItem
# ══════════════════════════════════════════════════════════════════
class CartItem(db.Model):
    __tablename__ = 'cart_items'
    id         = db.Column(db.Integer, primary_key=True)
    cart_id    = db.Column(db.Integer, db.ForeignKey('carts.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity   = db.Column(db.Integer, default=1)

    cart    = db.relationship('Cart',    back_populates='items')
    product = db.relationship('Product', back_populates='cart_items')

    @property
    def subtotal(self):
        return round(self.product.price * self.quantity, 2)


# ══════════════════════════════════════════════════════════════════
#  Order
# ══════════════════════════════════════════════════════════════════
class Order(db.Model):
    __tablename__ = 'orders'
    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    total            = db.Column(db.Float, nullable=False)
    status           = db.Column(db.String(50), default='en attente')
    shipping_name    = db.Column(db.String(200), default='')
    shipping_address = db.Column(db.String(300), default='')
    shipping_city    = db.Column(db.String(100), default='')
    shipping_zip     = db.Column(db.String(20),  default='')
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    user  = db.relationship('User',  back_populates='orders')
    items = db.relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')

    STATUS_MAP = {
        'en attente': ('warning',  'En attente'),
        'confirmée':  ('info',     'Confirmée'),
        'expédiée':   ('primary',  'Expédiée'),
        'livrée':     ('success',  'Livrée'),
        'annulée':    ('danger',   'Annulée'),
    }

    @property
    def status_badge(self):
        return self.STATUS_MAP.get(self.status, ('secondary', self.status))

    @property
    def formatted_total(self):
        return f'{self.total:.2f} €'


# ══════════════════════════════════════════════════════════════════
#  OrderItem  (snapshot produit au moment de l'achat)
# ══════════════════════════════════════════════════════════════════
class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id           = db.Column(db.Integer, primary_key=True)
    order_id     = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id   = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    product_name = db.Column(db.String(200), nullable=False)
    quantity     = db.Column(db.Integer, nullable=False)
    unit_price   = db.Column(db.Float,   nullable=False)

    order   = db.relationship('Order',   back_populates='items')
    product = db.relationship('Product', back_populates='order_items')

    @property
    def subtotal(self):
        return round(self.unit_price * self.quantity, 2)
