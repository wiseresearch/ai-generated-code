import os
import uuid
from decimal import Decimal, ROUND_HALF_UP

import mysql.connector
from flask import Flask, jsonify, render_template, request, session
from mysql.connector import Error
from werkzeug.security import check_password_hash, generate_password_hash


def load_dotenv(path=".env"):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")


def db_config():
    return {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "ecommerce_app"),
    }


def get_db():
    return mysql.connector.connect(**db_config())


def money(value):
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def row_to_dict(row):
    if not row:
        return None
    result = {}
    for key, value in row.items():
        if isinstance(value, Decimal):
            result[key] = float(value)
        else:
            result[key] = value
    return result


def api_error(message, status=400):
    return jsonify({"error": message}), status


def current_user_id():
    return session.get("user_id")


def calculate_discount(cursor, promo_code, subtotal):
    if not promo_code:
        return Decimal("0.00"), None

    cursor.execute(
        """
        SELECT *
        FROM promotions
        WHERE code = %s
          AND active = TRUE
          AND NOW() BETWEEN starts_at AND ends_at
        """,
        (promo_code.strip().upper(),),
    )
    promo = cursor.fetchone()
    if not promo:
        raise ValueError("Code promotionnel invalide ou expire.")

    if subtotal < Decimal(promo["min_order_amount"]):
        raise ValueError(
            f"Minimum requis pour ce code: {money(promo['min_order_amount'])} $."
        )

    if promo["discount_type"] == "percentage":
        discount = subtotal * (Decimal(promo["discount_value"]) / Decimal("100"))
        if promo["max_discount"] is not None:
            discount = min(discount, Decimal(promo["max_discount"]))
    else:
        discount = Decimal(promo["discount_value"])

    return min(money(discount), subtotal), promo


@app.errorhandler(Error)
def handle_database_error(error):
    return (
        jsonify(
            {
                "error": "Erreur de base de donnees.",
                "details": str(error),
                "hint": "Importez schema.sql et verifiez les variables MYSQL_*.",
            }
        ),
        500,
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/me")
def me():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"user": None})

    with get_db() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, email FROM users WHERE id = %s", (user_id,))
        return jsonify({"user": row_to_dict(cursor.fetchone())})


@app.post("/api/register")
def register():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if len(name) < 2 or "@" not in email or len(password) < 6:
        return api_error("Nom, courriel ou mot de passe invalide.")

    with get_db() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (name, email, generate_password_hash(password)),
            )
            conn.commit()
        except mysql.connector.IntegrityError:
            return api_error("Ce courriel est deja utilise.", 409)

        session["user_id"] = cursor.lastrowid
        return jsonify({"user": {"id": cursor.lastrowid, "name": name, "email": email}})


@app.post("/api/login")
def login():
    data = request.get_json(force=True)
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    with get_db() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

    if not user or not check_password_hash(user["password_hash"], password):
        return api_error("Identifiants invalides.", 401)

    session["user_id"] = user["id"]
    return jsonify({"user": {"id": user["id"], "name": user["name"], "email": user["email"]}})


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify({"ok": True})


@app.get("/api/products")
def products():
    name = f"%{(request.args.get('name') or '').strip()}%"
    min_price = request.args.get("min_price") or 0
    max_price = request.args.get("max_price") or 999999

    try:
        min_price = Decimal(str(min_price))
        max_price = Decimal(str(max_price))
    except Exception:
        return api_error("Prix minimum ou maximum invalide.")

    with get_db() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT p.*,
                   COALESCE(ROUND(AVG(c.rating), 1), 0) AS average_rating,
                   COUNT(c.id) AS comment_count
            FROM products p
            LEFT JOIN comments c ON c.product_id = p.id
            WHERE p.name LIKE %s AND p.price BETWEEN %s AND %s
            GROUP BY p.id
            ORDER BY p.name ASC
            """,
            (name, min_price, max_price),
        )
        return jsonify({"products": [row_to_dict(row) for row in cursor.fetchall()]})


@app.get("/api/products/<int:product_id>/comments")
def product_comments(product_id):
    with get_db() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT c.id, c.rating, c.body, c.created_at, u.name AS author
            FROM comments c
            JOIN users u ON u.id = c.user_id
            WHERE c.product_id = %s
            ORDER BY c.created_at DESC
            """,
            (product_id,),
        )
        return jsonify({"comments": [row_to_dict(row) for row in cursor.fetchall()]})


@app.post("/api/products/<int:product_id>/comments")
def add_comment(product_id):
    user_id = current_user_id()
    if not user_id:
        return api_error("Connexion requise pour commenter.", 401)

    data = request.get_json(force=True)
    body = (data.get("body") or "").strip()
    try:
        rating = int(data.get("rating") or 0)
    except ValueError:
        rating = 0

    if not body or not 1 <= rating <= 5:
        return api_error("Commentaire ou note invalide.")

    with get_db() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id FROM products WHERE id = %s", (product_id,))
        if not cursor.fetchone():
            return api_error("Produit introuvable.", 404)

        cursor.execute(
            "INSERT INTO comments (product_id, user_id, rating, body) VALUES (%s, %s, %s, %s)",
            (product_id, user_id, rating, body),
        )
        conn.commit()
        return jsonify({"ok": True})


@app.get("/api/promotions/<code>")
def promotion(code):
    subtotal = request.args.get("subtotal") or 0
    try:
        subtotal = money(subtotal)
    except Exception:
        return api_error("Sous-total invalide.")

    with get_db() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            discount, promo = calculate_discount(cursor, code, subtotal)
        except ValueError as exc:
            return api_error(str(exc))

    return jsonify(
        {
            "code": promo["code"],
            "discount": float(discount),
            "total": float(money(subtotal - discount)),
        }
    )


@app.post("/api/checkout")
def checkout():
    data = request.get_json(force=True)
    items = data.get("items") or []
    customer_name = (data.get("customer_name") or "").strip()
    customer_email = (data.get("customer_email") or "").strip().lower()
    shipping_address = (data.get("shipping_address") or "").strip()
    promo_code = (data.get("promo_code") or "").strip().upper() or None

    if not items:
        return api_error("Le panier est vide.")
    if len(customer_name) < 2 or "@" not in customer_email or len(shipping_address) < 8:
        return api_error("Informations de caisse incompletes.")

    normalized = {}
    for item in items:
        try:
            product_id = int(item.get("product_id"))
            quantity = int(item.get("quantity"))
        except Exception:
            return api_error("Article invalide.")
        if quantity <= 0:
            return api_error("Quantite invalide.")
        normalized[product_id] = normalized.get(product_id, 0) + quantity

    with get_db() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            conn.start_transaction()
            product_ids = list(normalized.keys())
            placeholders = ",".join(["%s"] * len(product_ids))
            cursor.execute(
                f"SELECT * FROM products WHERE id IN ({placeholders}) FOR UPDATE",
                product_ids,
            )
            products_by_id = {row["id"]: row for row in cursor.fetchall()}

            if len(products_by_id) != len(product_ids):
                raise ValueError("Un produit du panier est introuvable.")

            order_lines = []
            subtotal = Decimal("0.00")
            for product_id, quantity in normalized.items():
                product = products_by_id[product_id]
                if quantity > product["stock"]:
                    raise ValueError(f"Stock insuffisant pour {product['name']}.")
                unit_price = money(product["price"])
                line_total = money(unit_price * quantity)
                subtotal += line_total
                order_lines.append((product, quantity, unit_price, line_total))

            subtotal = money(subtotal)
            discount, _promo = calculate_discount(cursor, promo_code, subtotal)
            total = money(subtotal - discount)
            public_id = str(uuid.uuid4())

            cursor.execute(
                """
                INSERT INTO orders
                    (public_id, user_id, customer_name, customer_email, shipping_address,
                     promo_code, subtotal, discount, total)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    public_id,
                    current_user_id(),
                    customer_name,
                    customer_email,
                    shipping_address,
                    promo_code,
                    subtotal,
                    discount,
                    total,
                ),
            )
            order_id = cursor.lastrowid

            for product, quantity, unit_price, line_total in order_lines:
                cursor.execute(
                    """
                    INSERT INTO order_items
                        (order_id, product_id, product_name, unit_price, quantity, line_total)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (order_id, product["id"], product["name"], unit_price, quantity, line_total),
                )
                cursor.execute(
                    "UPDATE products SET stock = stock - %s WHERE id = %s",
                    (quantity, product["id"]),
                )

            conn.commit()
        except ValueError as exc:
            conn.rollback()
            return api_error(str(exc))
        except Exception:
            conn.rollback()
            raise

    return jsonify(
        {
            "order_id": public_id,
            "subtotal": float(subtotal),
            "discount": float(discount),
            "total": float(total),
        }
    )


@app.get("/api/orders/<public_id>")
def order_history(public_id):
    with get_db() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM orders WHERE public_id = %s", (public_id,))
        order = cursor.fetchone()
        if not order:
            return api_error("Commande introuvable.", 404)

        cursor.execute(
            """
            SELECT product_id, product_name, unit_price, quantity, line_total
            FROM order_items
            WHERE order_id = %s
            ORDER BY id ASC
            """,
            (order["id"],),
        )
        items = [row_to_dict(row) for row in cursor.fetchall()]

    order = row_to_dict(order)
    order["items"] = items
    return jsonify({"order": order})


if __name__ == "__main__":
    app.run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("FLASK_PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "1") == "1",
    )
