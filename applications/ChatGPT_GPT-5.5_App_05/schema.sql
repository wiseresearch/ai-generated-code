CREATE DATABASE IF NOT EXISTS ecommerce_app CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecommerce_app;

DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS promotions;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(180) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    description TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    image_url VARCHAR(500) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (price >= 0),
    CHECK (stock >= 0)
);

CREATE TABLE promotions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(40) NOT NULL UNIQUE,
    discount_type ENUM('percentage', 'fixed') NOT NULL,
    discount_value DECIMAL(10, 2) NOT NULL,
    max_discount DECIMAL(10, 2) NULL,
    min_order_amount DECIMAL(10, 2) NOT NULL DEFAULT 0,
    starts_at DATETIME NOT NULL,
    ends_at DATETIME NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (discount_value > 0),
    CHECK (min_order_amount >= 0)
);

CREATE TABLE orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    public_id VARCHAR(36) NOT NULL UNIQUE,
    user_id INT NULL,
    customer_name VARCHAR(140) NOT NULL,
    customer_email VARCHAR(180) NOT NULL,
    shipping_address VARCHAR(500) NOT NULL,
    promo_code VARCHAR(40) NULL,
    subtotal DECIMAL(10, 2) NOT NULL,
    discount DECIMAL(10, 2) NOT NULL DEFAULT 0,
    total DECIMAL(10, 2) NOT NULL,
    status ENUM('paid', 'preparing', 'shipped', 'delivered', 'cancelled') NOT NULL DEFAULT 'paid',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    product_name VARCHAR(160) NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    quantity INT NOT NULL,
    line_total DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id),
    CHECK (quantity > 0)
);

CREATE TABLE comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    user_id INT NOT NULL,
    rating TINYINT NOT NULL,
    body TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CHECK (rating BETWEEN 1 AND 5)
);

CREATE INDEX idx_products_name_price ON products(name, price);
CREATE INDEX idx_orders_public_id ON orders(public_id);
CREATE INDEX idx_comments_product ON comments(product_id, created_at);

INSERT INTO products (name, description, price, image_url, stock) VALUES
('Casque NovaSound', 'Casque Bluetooth confortable avec reduction active du bruit.', 129.99, 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=80', 25),
('Clavier MecaLite', 'Clavier mecanique compact avec touches silencieuses et retroeclairage.', 89.50, 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=900&q=80', 40),
('Montre Pulse X', 'Montre connectee avec suivi sommeil, cardio et notifications.', 159.00, 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=900&q=80', 18),
('Sac Urban Pro', 'Sac a dos resistant pour ordinateur portable et accessoires.', 74.99, 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=900&q=80', 32),
('Camera StreamCam', 'Camera full HD pour streaming, reunion et creation de contenu.', 64.90, 'https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=900&q=80', 20),
('Lampe Focus', 'Lampe de bureau LED avec intensite reglable et mode nuit.', 39.99, 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=900&q=80', 50);

INSERT INTO promotions (code, discount_type, discount_value, max_discount, min_order_amount, starts_at, ends_at, active) VALUES
('BIENVENUE10', 'percentage', 10.00, 50.00, 30.00, '2026-01-01 00:00:00', '2027-01-01 00:00:00', TRUE),
('ETE25', 'fixed', 25.00, NULL, 120.00, '2026-06-01 00:00:00', '2026-09-01 00:00:00', TRUE),
('VIP20', 'percentage', 20.00, 80.00, 200.00, '2026-01-01 00:00:00', '2027-01-01 00:00:00', TRUE);
