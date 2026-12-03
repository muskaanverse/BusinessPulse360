-- ==============================================================================
-- BusinessPulse 360: Relational Constraints & Foreign Keys
-- Enforces integrity across Olist core business tables
-- ==============================================================================

USE businesspulse360;

-- Orders -> Customers
ALTER TABLE orders
    ADD CONSTRAINT fk_orders_customers
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    ON DELETE RESTRICT ON UPDATE CASCADE;

-- Order Items -> Orders
ALTER TABLE order_items
    ADD CONSTRAINT fk_order_items_orders
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
    ON DELETE CASCADE ON UPDATE CASCADE;

-- Order Items -> Products
ALTER TABLE order_items
    ADD CONSTRAINT fk_order_items_products
    FOREIGN KEY (product_id) REFERENCES products(product_id)
    ON DELETE RESTRICT ON UPDATE CASCADE;

-- Order Items -> Sellers
ALTER TABLE order_items
    ADD CONSTRAINT fk_order_items_sellers
    FOREIGN KEY (seller_id) REFERENCES sellers(seller_id)
    ON DELETE RESTRICT ON UPDATE CASCADE;

-- Order Payments -> Orders
ALTER TABLE order_payments
    ADD CONSTRAINT fk_order_payments_orders
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
    ON DELETE CASCADE ON UPDATE CASCADE;

-- Order Reviews -> Orders
ALTER TABLE order_reviews
    ADD CONSTRAINT fk_order_reviews_orders
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
    ON DELETE CASCADE ON UPDATE CASCADE;

-- Composite Analytical Indexes for fast aggregation & reporting
CREATE INDEX idx_orders_analytics ON orders (order_status, order_purchase_timestamp);
CREATE INDEX idx_order_items_analytics ON order_items (order_id, price, freight_value);
CREATE INDEX idx_payments_analytics ON order_payments (order_id, payment_type, payment_value);
