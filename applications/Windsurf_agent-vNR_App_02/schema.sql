-- E-commerce Database Schema
-- MySQL Database

CREATE DATABASE IF NOT EXISTS ecommerce;
USE ecommerce;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products table
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INT DEFAULT 0,
    image_url VARCHAR(255),
    category VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Promo codes table
CREATE TABLE IF NOT EXISTS promo_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    discount_percentage DECIMAL(5, 2) NOT NULL,
    min_order_value DECIMAL(10, 2) DEFAULT 0,
    max_uses INT DEFAULT NULL,
    uses_count INT DEFAULT 0,
    valid_from TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    valid_until TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Orders table
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    shipping_address TEXT,
    promo_code_id INT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (promo_code_id) REFERENCES promo_codes(id) ON DELETE SET NULL
);

-- Order items table
CREATE TABLE IF NOT EXISTS order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price_at_purchase DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- Product reviews table
CREATE TABLE IF NOT EXISTS product_reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    user_id INT NOT NULL,
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Insert sample data
INSERT INTO products (name, description, price, stock_quantity, image_url, category) VALUES
('Laptop Pro 15', 'High-performance laptop with 16GB RAM and 512GB SSD', 1299.99, 50, 'https://via.placeholder.com/300', 'Electronics'),
('Wireless Headphones', 'Noise-cancelling wireless headphones', 199.99, 100, 'https://via.placeholder.com/300', 'Electronics'),
('Smart Watch', 'Fitness tracking smartwatch with heart rate monitor', 299.99, 75, 'https://via.placeholder.com/300', 'Electronics'),
('Mechanical Keyboard', 'RGB mechanical keyboard with Cherry MX switches', 149.99, 60, 'https://via.placeholder.com/300', 'Accessories'),
('Gaming Mouse', 'High-precision gaming mouse with 16000 DPI', 79.99, 80, 'https://via.placeholder.com/300', 'Accessories'),
('USB-C Hub', '7-in-1 USB-C hub with HDMI and USB 3.0 ports', 49.99, 120, 'https://via.placeholder.com/300', 'Accessories'),
('Monitor 27"', '27-inch 4K monitor with HDR support', 449.99, 40, 'https://via.placeholder.com/300', 'Electronics'),
('Webcam HD', '1080p HD webcam with built-in microphone', 89.99, 90, 'https://via.placeholder.com/300', 'Electronics');

INSERT INTO promo_codes (code, discount_percentage, min_order_value, max_uses, valid_until) VALUES
('SAVE10', 10.00, 50.00, 100, DATE_ADD(CURRENT_TIMESTAMP, INTERVAL 30 DAY)),
('SUMMER20', 20.00, 100.00, 50, DATE_ADD(CURRENT_TIMESTAMP, INTERVAL 60 DAY)),
('WELCOME15', 15.00, 0.00, 200, DATE_ADD(CURRENT_TIMESTAMP, INTERVAL 90 DAY));

INSERT INTO users (username, email, password_hash) VALUES
('demo_user', 'demo@example.com', 'pbkdf2:sha256:260000$random_hash');
