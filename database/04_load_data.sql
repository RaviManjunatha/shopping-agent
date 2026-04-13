-- ─────────────────────────────────────────────────────────
-- Step 4: Load Product Data
-- Run in AlloyDB Studio after 03_schema.sql
-- ─────────────────────────────────────────────────────────

-- ── Electronics ──
DO $$
DECLARE
    electronics_brands TEXT[] := ARRAY[
        'boAt','realme','OnePlus','Samsung','MI',
        'Noise','PTron','JBL','Sony','Apple'
    ];
    elec_products TEXT[] := ARRAY[
        'Wireless Earbuds','Bluetooth Speaker','Smartwatch',
        'Power Bank 20000mAh','Fast Charger 65W','TWS Earphones',
        'Neckband','Laptop Bag'
    ];
BEGIN
    INSERT INTO products (
        name, brand, category, subcategory,
        price_inr, mrp_inr, discount_percent, gst_percent,
        rating, review_count, delivery_days,
        is_cod_available, is_prime_equivalent,
        description, colors_available
    )
    SELECT
        b || ' ' || p,
        b, 'Electronics', 'Audio & Wearables',
        (random() * 4500 + 500)::DECIMAL(10,2),
        (random() * 6000 + 1000)::DECIMAL(10,2),
        floor(random() * 40 + 10)::INTEGER,
        18,
        (random() * 1.5 + 3.5)::DECIMAL(2,1),
        floor(random() * 50000 + 100)::INTEGER,
        floor(random() * 4 + 1)::INTEGER,
        true,
        random() > 0.5,
        'High quality ' || p || ' by ' || b || '.',
        ARRAY['Black','White','Blue']
    FROM unnest(electronics_brands) b,
         unnest(elec_products) p,
         generate_series(1,5);
END $$;

-- ── Fashion ──
DO $$
DECLARE
    fashion_brands TEXT[] := ARRAY[
        'Fabindia','W for Woman','Manyavar','Peter England',
        'Allen Solly','H&M','Zara','Biba','Libas','Aurelia'
    ];
    fashion_products TEXT[] := ARRAY[
        'Kurta Set','Saree','Lehenga','Formal Shirt',
        'Ethnic Wear','Anarkali Suit','Palazzo Set','Denim Jeans'
    ];
BEGIN
    INSERT INTO products (
        name, brand, category, subcategory,
        price_inr, mrp_inr, discount_percent, gst_percent,
        rating, review_count, delivery_days,
        is_cod_available, description,
        sizes_available, colors_available
    )
    SELECT
        b || ' ' || p,
        b, 'Fashion', 'Ethnic Wear',
        (random() * 2500 + 299)::DECIMAL(10,2),
        (random() * 4000 + 500)::DECIMAL(10,2),
        floor(random() * 60 + 20)::INTEGER,
        5,
        (random() * 1.5 + 3.0)::DECIMAL(2,1),
        floor(random() * 20000 + 50)::INTEGER,
        floor(random() * 5 + 2)::INTEGER,
        true,
        'Elegant ' || p || ' from ' || b || '. Perfect for Indian festive wear.',
        ARRAY['XS','S','M','L','XL','XXL'],
        ARRAY['Red','Blue','Green','Yellow','Pink','Maroon']
    FROM unnest(fashion_brands) b,
         unnest(fashion_products) p,
         generate_series(1,5);
END $$;

-- ── Beauty ──
DO $$
DECLARE
    beauty_brands TEXT[] := ARRAY[
        'Mamaearth','WOW Skin Science','Plum','Lakme',
        'Nykaa','Biotique','Himalaya','Forest Essentials',
        'mCaffeine','Dot & Key'
    ];
    beauty_products TEXT[] := ARRAY[
        'Face Serum','Sunscreen SPF50','Vitamin C Moisturizer',
        'Hair Oil','Face Wash','Lip Balm','Under Eye Cream','Body Lotion'
    ];
BEGIN
    INSERT INTO products (
        name, brand, category, subcategory,
        price_inr, mrp_inr, discount_percent, gst_percent,
        rating, review_count, delivery_days,
        is_cod_available, description
    )
    SELECT
        b || ' ' || p,
        b, 'Beauty & Personal Care', 'Skincare',
        (random() * 1500 + 199)::DECIMAL(10,2),
        (random() * 2000 + 299)::DECIMAL(10,2),
        floor(random() * 50 + 10)::INTEGER,
        18,
        (random() * 1.5 + 3.5)::DECIMAL(2,1),
        floor(random() * 30000 + 200)::INTEGER,
        floor(random() * 3 + 1)::INTEGER,
        true,
        'Natural ' || p || ' by ' || b || '. Made for Indian skin.'
    FROM unnest(beauty_brands) b,
         unnest(beauty_products) p,
         generate_series(1,5);
END $$;

-- ── Grocery ──
DO $$
DECLARE
    grocery_brands TEXT[] := ARRAY[
        'Tata Consumer','Amul','Patanjali','Britannia',
        'Parle','Dabur','ITC','Nestle','HUL','Marico'
    ];
    grocery_products TEXT[] := ARRAY[
        'Green Tea 100 Bags','Cold Pressed Oil','Organic Honey',
        'Protein Powder','Multigrain Atta','Brown Rice 5kg','Ghee 1L'
    ];
BEGIN
    INSERT INTO products (
        name, brand, category, subcategory,
        price_inr, mrp_inr, discount_percent, gst_percent,
        rating, review_count, delivery_days,
        is_cod_available, description
    )
    SELECT
        b || ' ' || p,
        b, 'Grocery & Kitchen', 'Health Foods',
        (random() * 800 + 50)::DECIMAL(10,2),
        (random() * 1000 + 80)::DECIMAL(10,2),
        floor(random() * 30 + 5)::INTEGER,
        0,
        (random() * 1.0 + 4.0)::DECIMAL(2,1),
        floor(random() * 10000 + 50)::INTEGER,
        floor(random() * 2 + 1)::INTEGER,
        false,
        'Premium ' || p || ' by ' || b || '. Authentic Indian product.'
    FROM unnest(grocery_brands) b,
         unnest(grocery_products) p,
         generate_series(1,5);
END $$;

-- ── Hero products ──
INSERT INTO products (
    name, brand, category, subcategory,
    price_inr, mrp_inr, discount_percent, gst_percent,
    rating, review_count, delivery_days,
    is_cod_available, is_prime_equivalent,
    description, sizes_available, colors_available
) VALUES
(
    'boAt Airdopes 141 TWS Earbuds','boAt',
    'Electronics','Earbuds',
    1299.00,2990.00,57,18,4.2,285000,2,true,true,
    'India''s #1 selling TWS earbuds with 42H playtime and ENx tech.',
    NULL,ARRAY['Active Black','Bold Blue','White Sabre']
),
(
    'Mamaearth Vitamin C Face Serum 30ml','Mamaearth',
    'Beauty & Personal Care','Skincare',
    499.00,699.00,29,18,4.3,95000,3,true,false,
    'Brightening Vitamin C serum with Turmeric. Made for Indian skin.',
    NULL,NULL
),
(
    'Fabindia Cotton Kurta Set','Fabindia',
    'Fashion','Women Ethnic',
    1899.00,2799.00,32,5,4.5,12000,4,true,false,
    'Handcrafted pure cotton kurta with dupatta. Ideal for festive occasions.',
    ARRAY['S','M','L','XL','XXL'],ARRAY['Indigo','Mustard','Rose']
),
(
    'boAt Rockerz 255 Neckband','boAt',
    'Electronics','Audio & Wearables',
    899.00,1999.00,55,18,4.1,125000,2,true,true,
    'Wireless neckband with 6H playback and ASAP charge.',
    NULL,ARRAY['Black','Blue','Red']
),
(
    'WOW Skin Science Vitamin C Serum','WOW Skin Science',
    'Beauty & Personal Care','Skincare',
    599.00,999.00,40,18,4.4,78000,3,true,false,
    '20% Vitamin C face serum with hyaluronic acid for Indian skin.',
    NULL,NULL
),
(
    'Noise ColorFit Ultra Smartwatch','Noise',
    'Electronics','Wearables',
    1799.00,3999.00,55,18,4.0,45000,3,true,true,
    '1.96" AMOLED smartwatch with BT calling and health tracking.',
    NULL,ARRAY['Midnight Black','Rose Gold','Silver']
);

-- ── Sample orders ──
INSERT INTO orders (
    order_id, product_id, user_id, quantity,
    status, estimated_delivery,
    delivery_pincode, payment_method, total_amount_inr
) VALUES
(
    'ORD-2025-001',
    (SELECT id FROM products WHERE name ILIKE '%boAt Airdopes%' LIMIT 1),
    'user_priya',1,'Out for Delivery',
    NOW() + INTERVAL '1 day','560001','UPI',1299.00
),
(
    'ORD-2025-002',
    (SELECT id FROM products WHERE name ILIKE '%Mamaearth Vitamin C%' LIMIT 1),
    'user_priya',2,'Shipped',
    NOW() + INTERVAL '3 days','560001','COD',998.00
),
(
    'ORD-2025-003',
    (SELECT id FROM products WHERE name ILIKE '%Fabindia Cotton%' LIMIT 1),
    'user_rahul',1,'Packed',
    NOW() + INTERVAL '4 days','400002','Card',1899.00
),
(
    'ORD-2025-004',
    (SELECT id FROM products WHERE name ILIKE '%boAt Rockerz%' LIMIT 1),
    'user_rahul',1,'Ordered',
    NOW() + INTERVAL '5 days','400002','COD',899.00
);

-- Verify
SELECT category, COUNT(*) AS total
FROM products
GROUP BY category
ORDER BY category;
