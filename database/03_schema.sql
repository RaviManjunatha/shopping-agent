-- ─────────────────────────────────────────────────────────
-- Step 3: Create Schema
-- Run in AlloyDB Studio after 02_extensions.sql
-- ─────────────────────────────────────────────────────────

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    id                  SERIAL PRIMARY KEY,
    name                VARCHAR(500) NOT NULL,
    brand               VARCHAR(100),
    category            VARCHAR(100),
    subcategory         VARCHAR(100),
    price_inr           DECIMAL(10,2),
    mrp_inr             DECIMAL(10,2),
    discount_percent    INTEGER DEFAULT 0,
    gst_percent         INTEGER DEFAULT 18,
    rating              DECIMAL(2,1),
    review_count        INTEGER,
    stock_available     BOOLEAN DEFAULT true,
    seller              VARCHAR(100),
    delivery_days       INTEGER DEFAULT 3,
    is_cod_available    BOOLEAN DEFAULT true,
    is_prime_equivalent BOOLEAN DEFAULT false,
    description         TEXT,
    sizes_available     TEXT[],
    colors_available    TEXT[],
    embedding           vector(768),
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    order_id            VARCHAR(50) PRIMARY KEY,
    product_id          INTEGER REFERENCES products(id),
    user_id             VARCHAR(100),
    quantity            INTEGER DEFAULT 1,
    order_date          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status              VARCHAR(50),
    estimated_delivery  TIMESTAMP,
    delivery_pincode    VARCHAR(10),
    payment_method      VARCHAR(30),
    total_amount_inr    DECIMAL(10,2)
);

CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_brand    ON products(brand);
CREATE INDEX idx_products_price    ON products(price_inr);
CREATE INDEX idx_products_rating   ON products(rating DESC);
CREATE INDEX idx_products_discount ON products(discount_percent DESC);
CREATE INDEX idx_products_stock    ON products(stock_available);
CREATE INDEX idx_orders_user       ON orders(user_id);
CREATE INDEX idx_orders_status     ON orders(status);

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
