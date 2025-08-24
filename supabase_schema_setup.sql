-- ================================
-- E-COMMERCE DATABASE SCHEMA SETUP
-- ================================

-- 1. USERS TABLE
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(150) UNIQUE,
    role VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. SUPPLIERS TABLE
CREATE TABLE suppliers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    contact_email VARCHAR(150),
    country VARCHAR(100)
);

-- 3. PRODUCTS TABLE
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200),
    description TEXT,
    price NUMERIC(10,2),
    category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. ORDERS TABLE
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50),
    total_amount NUMERIC(10,2)
);

-- 5. ORDER_ITEMS TABLE
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER,
    price NUMERIC(10,2)
);

-- 6. PAYMENTS TABLE
CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    amount NUMERIC(10,2),
    method VARCHAR(50)
);

-- 7. SHIPMENTS TABLE
CREATE TABLE shipments (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    shipped_date TIMESTAMP,
    tracking_number VARCHAR(100),
    carrier VARCHAR(100),
    status VARCHAR(50)
);

-- 8. INVENTORY TABLE
CREATE TABLE inventory (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    supplier_id INTEGER REFERENCES suppliers(id),
    quantity INTEGER,
    last_restock_date TIMESTAMP
);

-- ================================
-- SAMPLE DATA INSERTION
-- ================================

-- Insert Users
INSERT INTO users (name, email, role, created_at) VALUES
('User 1', 'user1@company.com', 'customer', '2025-08-08 10:51:25.358947'),
('User 3', 'user3@company.com', 'customer', '2025-08-08 10:51:25.358947'),
('User 4', 'user4@company.com', 'customer', '2025-08-08 10:51:25.358947'),
('User 5', 'user5@company.com', 'customer', '2025-08-08 10:51:25.358947'),
('User 6', 'user6@company.com', 'customer', '2025-08-08 10:51:25.358947'),
('Admin User', 'admin@company.com', 'admin', '2025-08-08 10:51:25.358947');

-- Insert Suppliers
INSERT INTO suppliers (name, contact_email, country) VALUES
('TechCorp Supplies', 'contact@techcorp.com', 'USA'),
('GlobalTech Ltd', 'sales@globaltech.com', 'UK'),
('Innovation Partners', 'info@innovation.com', 'Germany'),
('Digital Solutions', 'support@digitalsol.com', 'Canada');

-- Insert Products
INSERT INTO products (name, description, price, category, created_at) VALUES
('Laptop Pro 15', 'High-performance laptop with 16GB RAM', 1299.99, 'Electronics', '2025-08-08 10:51:25.358947'),
('Wireless Mouse', 'Ergonomic wireless mouse with USB receiver', 29.99, 'Electronics', '2025-08-08 10:51:25.358947'),
('Office Chair', 'Comfortable ergonomic office chair', 199.99, 'Furniture', '2025-08-08 10:51:25.358947'),
('Standing Desk', 'Height adjustable standing desk', 449.99, 'Furniture', '2025-08-08 10:51:25.358947'),
('Coffee Maker', 'Premium coffee maker with grinder', 159.99, 'Appliances', '2025-08-08 10:51:25.358947'),
('Smartphone X12', 'Latest smartphone with 128GB storage', 799.99, 'Electronics', '2025-08-08 10:51:25.358947');

-- Insert Orders
INSERT INTO orders (user_id, order_date, status, total_amount) VALUES
(1, '2025-08-15 09:30:00', 'completed', 1329.98),
(3, '2025-08-16 14:22:00', 'processing', 229.98),
(4, '2025-08-17 11:15:00', 'shipped', 799.99),
(5, '2025-08-18 16:45:00', 'completed', 609.98),
(1, '2025-08-19 10:12:00', 'pending', 159.99);

-- Insert Order Items
INSERT INTO order_items (order_id, product_id, quantity, price) VALUES
(1, 1, 1, 1299.99),  -- Laptop Pro 15
(1, 2, 1, 29.99),    -- Wireless Mouse
(2, 3, 1, 199.99),   -- Office Chair
(2, 2, 1, 29.99),    -- Wireless Mouse
(3, 6, 1, 799.99),   -- Smartphone X12
(4, 4, 1, 449.99),   -- Standing Desk
(4, 5, 1, 159.99),   -- Coffee Maker
(5, 5, 1, 159.99);   -- Coffee Maker

-- Insert Payments
INSERT INTO payments (order_id, payment_date, amount, method) VALUES
(1, '2025-08-15 09:35:00', 1329.98, 'credit_card'),
(2, '2025-08-16 14:25:00', 229.98, 'paypal'),
(3, '2025-08-17 11:20:00', 799.99, 'credit_card'),
(4, '2025-08-18 16:50:00', 609.98, 'debit_card');

-- Insert Shipments
INSERT INTO shipments (order_id, shipped_date, tracking_number, carrier, status) VALUES
(1, '2025-08-16 08:00:00', 'TRK123456789', 'FedEx', 'delivered'),
(2, '2025-08-17 10:30:00', 'TRK987654321', 'UPS', 'in_transit'),
(3, '2025-08-18 09:15:00', 'TRK456789123', 'DHL', 'in_transit'),
(4, '2025-08-19 11:00:00', 'TRK789123456', 'FedEx', 'delivered');

-- Insert Inventory
INSERT INTO inventory (product_id, supplier_id, quantity, last_restock_date) VALUES
(1, 1, 25, '2025-08-10 14:00:00'),  -- Laptop Pro 15
(2, 1, 150, '2025-08-12 10:30:00'), -- Wireless Mouse
(3, 2, 45, '2025-08-08 16:45:00'),  -- Office Chair
(4, 2, 20, '2025-08-09 13:15:00'),  -- Standing Desk
(5, 3, 75, '2025-08-11 11:20:00'),  -- Coffee Maker
(6, 1, 60, '2025-08-13 09:45:00');  -- Smartphone X12

-- ================================
-- VERIFICATION QUERIES
-- ================================

-- Check table counts
SELECT 'users' as table_name, COUNT(*) as record_count FROM users
UNION ALL
SELECT 'suppliers', COUNT(*) FROM suppliers
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'payments', COUNT(*) FROM payments
UNION ALL
SELECT 'shipments', COUNT(*) FROM shipments
UNION ALL
SELECT 'inventory', COUNT(*) FROM inventory
ORDER BY table_name;
