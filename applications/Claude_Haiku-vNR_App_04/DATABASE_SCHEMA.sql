-- Schéma de base de données pour l'application e-commerce
-- MySQL Database

-- Création de la base de données
CREATE DATABASE IF NOT EXISTS ecommerce_db;
USE ecommerce_db;

-- Table des utilisateurs
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    address VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Table des produits
CREATE TABLE products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    category VARCHAR(100),
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Table des commentaires
CREATE TABLE comments (
    comment_id INT PRIMARY KEY AUTO_INCREMENT,
    product_id INT NOT NULL,
    user_id INT NOT NULL,
    rating INT CHECK (rating >= 1 AND rating <= 5),
    title VARCHAR(255),
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- Table des codes promotionnels
CREATE TABLE promo_codes (
    promo_id INT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(50) UNIQUE NOT NULL,
    discount_type ENUM('percentage', 'fixed') NOT NULL,
    discount_value DECIMAL(10, 2) NOT NULL,
    min_purchase DECIMAL(10, 2) DEFAULT 0,
    max_uses INT,
    uses_count INT DEFAULT 0,
    active BOOLEAN DEFAULT TRUE,
    expiry_date DATETIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table des commandes
CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    order_number VARCHAR(50) UNIQUE NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    discount_applied DECIMAL(10, 2) DEFAULT 0,
    final_amount DECIMAL(10, 2) NOT NULL,
    promo_code_id INT,
    status ENUM('pending', 'confirmed', 'shipped', 'delivered', 'cancelled') DEFAULT 'pending',
    customer_email VARCHAR(100),
    customer_name VARCHAR(100),
    customer_address VARCHAR(255),
    customer_phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (promo_code_id) REFERENCES promo_codes(promo_id)
);

-- Table des articles de commande
CREATE TABLE order_items (
    order_item_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price_at_order DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Index pour améliorer les performances
CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_price ON products(price);
CREATE INDEX idx_comments_product ON comments(product_id);
CREATE INDEX idx_comments_user ON comments(user_id);
CREATE INDEX idx_orders_user ON orders(user_id);
CREATE INDEX idx_orders_order_number ON orders(order_number);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_promo_code ON promo_codes(code);

-- Insertion de données d'exemple

-- Utilisateurs
INSERT INTO users (username, email, password_hash, first_name, last_name, phone, address) VALUES
('john_doe', 'john@example.com', 'hashed_password_123', 'John', 'Doe', '+33123456789', '123 Rue de la Paix, Paris'),
('jane_smith', 'jane@example.com', 'hashed_password_456', 'Jane', 'Smith', '+33987654321', '456 Avenue des Champs, Lyon'),
('alice_wonder', 'alice@example.com', 'hashed_password_789', 'Alice', 'Wonder', '+33555555555', '789 Boulevard Saint-Germain, Marseille');

-- Produits
INSERT INTO products (name, description, price, stock, category, image_url) VALUES
('Laptop Pro', 'Ordinateur portable haute performance avec processeur dernière génération', 1299.99, 15, 'Électronique', 'https://via.placeholder.com/300?text=Laptop+Pro'),
('Souris Gamer', 'Souris sans fil avec capteur haute précision pour gaming', 49.99, 50, 'Accessoires', 'https://via.placeholder.com/300?text=Souris+Gamer'),
('Clavier Mécanique', 'Clavier RGB avec switches personnalisables', 129.99, 30, 'Accessoires', 'https://via.placeholder.com/300?text=Clavier'),
('Casque Audio', 'Casque Bluetooth avec réduction de bruit active', 199.99, 20, 'Audio', 'https://via.placeholder.com/300?text=Casque'),
('Écran 4K', 'Moniteur 27 pouces haute résolution 4K', 399.99, 10, 'Électronique', 'https://via.placeholder.com/300?text=Écran+4K'),
('Webcam 1080p', 'Webcam HD avec micro intégré pour streaming', 79.99, 40, 'Accessoires', 'https://via.placeholder.com/300?text=Webcam'),
('Support Téléphone', 'Support ajustable pour téléphone et tablette', 19.99, 100, 'Accessoires', 'https://via.placeholder.com/300?text=Support'),
('Câble USB-C', 'Câble de charge rapide USB-C 2 mètres', 14.99, 80, 'Accessoires', 'https://via.placeholder.com/300?text=Câble+USB'),
('Batterie Externe', 'Batterie 20000mAh avec charge rapide', 34.99, 60, 'Accessoires', 'https://via.placeholder.com/300?text=Batterie'),
('Housse Ordinateur', 'Housse de protection neoprène pour ordinateur portable', 29.99, 45, 'Accessoires', 'https://via.placeholder.com/300?text=Housse');

-- Codes promotionnels
INSERT INTO promo_codes (code, discount_type, discount_value, min_purchase, max_uses, active, expiry_date) VALUES
('PROMO10', 'percentage', 10, 50, 100, TRUE, '2025-12-31 23:59:59'),
('PROMO20', 'percentage', 20, 100, 50, TRUE, '2025-12-31 23:59:59'),
('FIXED50', 'fixed', 50, 0, 30, TRUE, '2025-12-31 23:59:59'),
('SUMMER2025', 'percentage', 15, 75, 200, TRUE, '2025-08-31 23:59:59');

-- Commentaires d'exemple
INSERT INTO comments (product_id, user_id, rating, title, content) VALUES
(1, 1, 5, 'Excellent produit!', 'Très satisfait de mon achat, livraison rapide et produit de qualité.'),
(1, 2, 4, 'Bon produit', 'Bon produit mais un peu cher'),
(2, 1, 5, 'Parfait pour le gaming', 'La souris est très confortable et précise'),
(3, 3, 5, 'Merveilleux clavier', 'Les touches sont très agréables à utiliser'),
(4, 2, 4, 'Casque de bonne qualité', 'La qualité sonore est bonne, léger bémol sur l''autonomie');

-- Commandes d'exemple
INSERT INTO orders (user_id, order_number, total_amount, discount_applied, final_amount, promo_code_id, status, customer_email, customer_name, customer_address, customer_phone) VALUES
(1, 'ORD-2025-001', 1299.99, 130.00, 1169.99, 1, 'delivered', 'john@example.com', 'John Doe', '123 Rue de la Paix, Paris', '+33123456789'),
(2, 'ORD-2025-002', 249.98, 25.00, 224.98, 2, 'shipped', 'jane@example.com', 'Jane Smith', '456 Avenue des Champs, Lyon', '+33987654321'),
(3, 'ORD-2025-003', 399.99, 60.00, 339.99, 3, 'confirmed', 'alice@example.com', 'Alice Wonder', '789 Boulevard Saint-Germain, Marseille', '+33555555555');

-- Articles de commande
INSERT INTO order_items (order_id, product_id, quantity, price_at_order) VALUES
(1, 1, 1, 1299.99),
(2, 2, 2, 49.99),
(2, 6, 1, 79.99),
(3, 5, 1, 399.99);
