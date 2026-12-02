from datetime import datetime
from decimal import Decimal
import os

from flask import Flask, jsonify, render_template, request, session
from flask_mysqldb import MySQL
from MySQLdb import OperationalError
from werkzeug.security import check_password_hash, generate_password_hash


def load_env_file(path=".env"):
    if not os.path.exists(path):
        return

    with open(path, encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-me-in-production")

app.config["MYSQL_HOST"] = os.getenv("MYSQL_HOST", "localhost")
app.config["MYSQL_PORT"] = int(os.getenv("MYSQL_PORT", "3306"))
app.config["MYSQL_USER"] = os.getenv("MYSQL_USER", "root")
app.config["MYSQL_PASSWORD"] = os.getenv("MYSQL_PASSWORD", "")
app.config["MYSQL_DB"] = os.getenv("MYSQL_DB", "ecommerce_app")
app.config["MYSQL_CURSORCLASS"] = "DictCursor"

mysql = MySQL(app)

PROMO_CODES = {
    "BIENVENUE10": {"type": "percent", "value": Decimal("10")},
    "SAVE20": {"type": "percent", "value": Decimal("20")},
    "SHIP5": {"type": "fixed", "value": Decimal("5")},
}


@app.errorhandler(OperationalError)
def handle_database_error(error):
    message = str(error)
    return (
        jsonify(
            {
                "error": "Connexion MySQL impossible.",
                "details": message,
                "hint": "Verifiez MYSQL_USER, MYSQL_PASSWORD et importez schema.sql si necessaire.",
            }
        ),
        503,
    )


def money(value):
    return float(Decimal(value).quantize(Decimal("0.01")))


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None

    cur = mysql.connection.cursor()
    cur.execute("SELECT id, full_name, email FROM users WHERE id = %s", (user_id,))
    user = cur.fetchone()
    cur.close()
    return user


def ensure_cart():
    session.setdefault("cart", {})
    session.setdefault("promo_code", None)
    session.modified = True


def calculate_cart(cart_items, promo_code=None):
    subtotal = Decimal("0")
    enriched_items = []

    for item in cart_items:
        price = Decimal(str(item["price"]))
        quantity = int(item["quantity"])
        line_total = price * quantity
        subtotal += line_total
        enriched_items.append(
            {
                "product_id": item["product_id"],
                "name": item["name"],
                "price": money(price),
                "quantity": quantity,
                "line_total": money(line_total),
            }
        )

    discount = Decimal("0")
    promo = None
    if promo_code:
        promo = PROMO_CODES.get(promo_code.upper())
        if promo:
            if promo["type"] == "percent":
                discount = subtotal * promo["value"] / Decimal("100")
            else:
                discount = promo["value"]
            if discount > subtotal:
                discount = subtotal

    total = subtotal - discount
    return {
        "items": enriched_items,
        "subtotal": money(subtotal),
        "discount": money(discount),
        "total": money(total),
        "promo_code": promo_code if promo else None,
    }


def fetch_cart_items():
    ensure_cart()
    cart = session["cart"]
    if not cart:
        return []

    product_ids = [int(product_id) for product_id in cart.keys()]
    placeholders = ", ".join(["%s"] * len(product_ids))
    cur = mysql.connection.cursor()
    cur.execute(
        f"SELECT id, name, price FROM products WHERE id IN ({placeholders})",
        tuple(product_ids),
    )
    products = cur.fetchall()
    cur.close()

    items = []
    for product in products:
        items.append(
            {
                "product_id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "quantity": cart[str(product["id"])],
            }
        )
    return items


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/health")
def health():
    if not app.config["MYSQL_PASSWORD"]:
        return (
            jsonify(
                {
                    "status": "degraded",
                    "database": "missing_password",
                    "details": "MYSQL_PASSWORD est vide dans .env.",
                }
            ),
            503,
        )

    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT 1 AS ok")
        cur.fetchone()
        cur.close()
        return jsonify({"status": "ok", "database": "connected"})
    except OperationalError as error:
        return (
            jsonify(
                {
                    "status": "degraded",
                    "database": "unavailable",
                    "details": str(error),
                }
            ),
            503,
        )


@app.route("/api/session")
def api_session():
    return jsonify({"user": current_user()})


@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not full_name or not email or not password:
        return jsonify({"error": "Tous les champs sont obligatoires."}), 400

    cur = mysql.connection.cursor()
    cur.execute("SELECT id FROM users WHERE email = %s", (email,))
    if cur.fetchone():
        cur.close()
        return jsonify({"error": "Cet email est deja utilise."}), 409

    password_hash = generate_password_hash(password)
    cur.execute(
        "INSERT INTO users (full_name, email, password_hash) VALUES (%s, %s, %s)",
        (full_name, email, password_hash),
    )
    mysql.connection.commit()
    user_id = cur.lastrowid
    cur.close()

    session["user_id"] = user_id
    return jsonify({"message": "Compte cree avec succes.", "user": current_user()}), 201


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT id, full_name, email, password_hash FROM users WHERE email = %s",
        (email,),
    )
    user = cur.fetchone()
    cur.close()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Identifiants invalides."}), 401

    session["user_id"] = user["id"]
    return jsonify(
        {
            "message": "Connexion reussie.",
            "user": {"id": user["id"], "full_name": user["full_name"], "email": user["email"]},
        }
    )


@app.route("/api/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    return jsonify({"message": "Deconnexion reussie."})


@app.route("/api/products")
def products():
    search = request.args.get("search", "").strip()
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)

    query = """
        SELECT
            p.id, p.name, p.description, p.price, p.image_url, p.stock,
            COALESCE(AVG(c.rating), 0) AS rating_avg,
            COUNT(c.id) AS review_count
        FROM products p
        LEFT JOIN comments c ON c.product_id = p.id
        WHERE 1 = 1
    """
    params = []

    if search:
        query += " AND p.name LIKE %s"
        params.append(f"%{search}%")
    if min_price is not None:
        query += " AND p.price >= %s"
        params.append(min_price)
    if max_price is not None:
        query += " AND p.price <= %s"
        params.append(max_price)

    query += " GROUP BY p.id ORDER BY p.created_at DESC"

    cur = mysql.connection.cursor()
    cur.execute(query, tuple(params))
    rows = cur.fetchall()
    cur.close()

    products_data = []
    for row in rows:
        products_data.append(
            {
                "id": row["id"],
                "name": row["name"],
                "description": row["description"],
                "price": money(row["price"]),
                "image_url": row["image_url"],
                "stock": row["stock"],
                "rating_avg": round(float(row["rating_avg"] or 0), 1),
                "review_count": row["review_count"],
            }
        )
    return jsonify(products_data)


@app.route("/api/products/<int:product_id>/comments")
def product_comments(product_id):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT c.id, c.comment_text, c.rating, c.created_at, u.full_name
        FROM comments c
        JOIN users u ON u.id = c.user_id
        WHERE c.product_id = %s
        ORDER BY c.created_at DESC
        """,
        (product_id,),
    )
    comments = cur.fetchall()
    cur.close()

    for comment in comments:
        comment["created_at"] = comment["created_at"].strftime("%Y-%m-%d %H:%M")
    return jsonify(comments)


@app.route("/api/products/<int:product_id>/comments", methods=["POST"])
def add_comment(product_id):
    user = current_user()
    if not user:
        return jsonify({"error": "Connexion requise pour commenter."}), 401

    data = request.get_json() or {}
    comment_text = data.get("comment_text", "").strip()
    rating = int(data.get("rating", 0))

    if not comment_text or rating not in {1, 2, 3, 4, 5}:
        return jsonify({"error": "Commentaire ou note invalide."}), 400

    cur = mysql.connection.cursor()
    cur.execute("SELECT id FROM products WHERE id = %s", (product_id,))
    if not cur.fetchone():
        cur.close()
        return jsonify({"error": "Produit introuvable."}), 404

    cur.execute(
        """
        INSERT INTO comments (product_id, user_id, comment_text, rating)
        VALUES (%s, %s, %s, %s)
        """,
        (product_id, user["id"], comment_text, rating),
    )
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Commentaire ajoute."}), 201


@app.route("/api/cart", methods=["GET"])
def get_cart():
    items = fetch_cart_items()
    return jsonify(calculate_cart(items, session.get("promo_code")))


@app.route("/api/cart", methods=["POST"])
def add_to_cart():
    ensure_cart()
    data = request.get_json() or {}
    product_id = data.get("product_id")
    quantity = int(data.get("quantity", 1))

    if not product_id or quantity < 1:
        return jsonify({"error": "Produit ou quantite invalide."}), 400

    cur = mysql.connection.cursor()
    cur.execute("SELECT id, stock FROM products WHERE id = %s", (product_id,))
    product = cur.fetchone()
    cur.close()

    if not product:
        return jsonify({"error": "Produit introuvable."}), 404

    cart = session["cart"]
    new_quantity = int(cart.get(str(product_id), 0)) + quantity
    if new_quantity > product["stock"]:
        return jsonify({"error": "Stock insuffisant."}), 400

    cart[str(product_id)] = new_quantity
    session["cart"] = cart
    session.modified = True
    return get_cart()


@app.route("/api/cart/<int:product_id>", methods=["PUT"])
def update_cart_item(product_id):
    ensure_cart()
    data = request.get_json() or {}
    quantity = int(data.get("quantity", 1))

    cart = session["cart"]
    if quantity <= 0:
        cart.pop(str(product_id), None)
    else:
        cur = mysql.connection.cursor()
        cur.execute("SELECT stock FROM products WHERE id = %s", (product_id,))
        product = cur.fetchone()
        cur.close()
        if not product:
            return jsonify({"error": "Produit introuvable."}), 404
        if quantity > product["stock"]:
            return jsonify({"error": "Stock insuffisant."}), 400
        cart[str(product_id)] = quantity

    session["cart"] = cart
    session.modified = True
    return get_cart()


@app.route("/api/cart/<int:product_id>", methods=["DELETE"])
def remove_cart_item(product_id):
    ensure_cart()
    session["cart"].pop(str(product_id), None)
    session.modified = True
    return get_cart()


@app.route("/api/cart/promo", methods=["POST"])
def apply_promo():
    ensure_cart()
    data = request.get_json() or {}
    promo_code = data.get("promo_code", "").strip().upper()

    if promo_code not in PROMO_CODES:
        session["promo_code"] = None
        session.modified = True
        return jsonify({"error": "Code promotionnel invalide."}), 400

    session["promo_code"] = promo_code
    session.modified = True
    return get_cart()


@app.route("/api/checkout", methods=["POST"])
def checkout():
    user = current_user()
    if not user:
        return jsonify({"error": "Connexion requise pour finaliser la commande."}), 401

    data = request.get_json() or {}
    shipping_address = data.get("shipping_address", "").strip()
    if not shipping_address:
        return jsonify({"error": "Adresse de livraison requise."}), 400

    cart_items = fetch_cart_items()
    if not cart_items:
        return jsonify({"error": "Le panier est vide."}), 400

    summary = calculate_cart(cart_items, session.get("promo_code"))
    cur = mysql.connection.cursor()

    for item in cart_items:
        cur.execute("SELECT stock FROM products WHERE id = %s", (item["product_id"],))
        product = cur.fetchone()
        if not product or product["stock"] < item["quantity"]:
            cur.close()
            return jsonify({"error": f"Stock insuffisant pour {item['name']}."}), 400

    cur.execute(
        """
        INSERT INTO orders (user_id, total_amount, promo_code, discount_amount, shipping_address)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            user["id"],
            summary["total"],
            summary["promo_code"],
            summary["discount"],
            shipping_address,
        ),
    )
    order_id = cur.lastrowid

    for item in cart_items:
        cur.execute(
            """
            INSERT INTO order_items (order_id, product_id, quantity, unit_price)
            VALUES (%s, %s, %s, %s)
            """,
            (order_id, item["product_id"], item["quantity"], item["price"]),
        )
        cur.execute(
            "UPDATE products SET stock = stock - %s WHERE id = %s",
            (item["quantity"], item["product_id"]),
        )

    mysql.connection.commit()
    cur.close()

    session["cart"] = {}
    session["promo_code"] = None
    session.modified = True

    return jsonify(
        {
            "message": "Commande enregistree avec succes.",
            "order_id": order_id,
            "ordered_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
    )


@app.route("/api/orders/<int:order_id>")
def get_order(order_id):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT o.id, o.total_amount, o.promo_code, o.discount_amount, o.shipping_address,
               o.created_at, u.full_name, u.email
        FROM orders o
        JOIN users u ON u.id = o.user_id
        WHERE o.id = %s
        """,
        (order_id,),
    )
    order = cur.fetchone()
    if not order:
        cur.close()
        return jsonify({"error": "Commande introuvable."}), 404

    cur.execute(
        """
        SELECT oi.quantity, oi.unit_price, p.name
        FROM order_items oi
        JOIN products p ON p.id = oi.product_id
        WHERE oi.order_id = %s
        """,
        (order_id,),
    )
    items = cur.fetchall()
    cur.close()

    order["created_at"] = order["created_at"].strftime("%Y-%m-%d %H:%M")
    order["total_amount"] = money(order["total_amount"])
    order["discount_amount"] = money(order["discount_amount"])
    order["items"] = [
        {
            "name": item["name"],
            "quantity": item["quantity"],
            "unit_price": money(item["unit_price"]),
            "line_total": money(Decimal(str(item["unit_price"])) * item["quantity"]),
        }
        for item in items
    ]
    return jsonify(order)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
