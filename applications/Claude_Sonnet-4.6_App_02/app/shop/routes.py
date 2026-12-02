from flask import Blueprint, render_template, request, abort, session
from flask_login import current_user
from app import db
from app.models import Product

shop_bp = Blueprint('shop', __name__)


def _cart_count():
    if current_user.is_authenticated and current_user.cart:
        return current_user.cart.item_count
    return sum(session.get('cart', {}).values())


@shop_bp.context_processor
def inject_cart_count():
    return dict(cart_count=_cart_count())


@shop_bp.route('/')
def index():
    featured   = Product.query.filter_by(is_active=True).order_by(Product.created_at.desc()).limit(8).all()
    categories = [c[0] for c in db.session.query(Product.category).filter_by(is_active=True).distinct().all()]
    return render_template('index.html', featured=featured, categories=categories)


@shop_bp.route('/products')
def products():
    page     = request.args.get('page', 1, type=int)
    category = request.args.get('category', '')
    search   = request.args.get('q', '').strip()
    sort     = request.args.get('sort', 'newest')

    query = Product.query.filter_by(is_active=True)
    if category:
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%') |
                             Product.description.ilike(f'%{search}%'))
    order_map = {
        'price_asc':  Product.price.asc(),
        'price_desc': Product.price.desc(),
        'name':       Product.name.asc(),
    }
    query = query.order_by(order_map.get(sort, Product.created_at.desc()))

    pagination = query.paginate(page=page, per_page=9, error_out=False)
    categories = [c[0] for c in db.session.query(Product.category).filter_by(is_active=True).distinct().all()]

    return render_template('shop/products.html',
                           products=pagination.items,
                           pagination=pagination,
                           categories=categories,
                           current_category=category,
                           current_sort=sort,
                           search=search)


@shop_bp.route('/products/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    if not product.is_active:
        abort(404)
    related = (Product.query
               .filter(Product.category == product.category,
                       Product.id != product.id,
                       Product.is_active == True)
               .limit(4).all())
    return render_template('shop/product_detail.html', product=product, related=related)
