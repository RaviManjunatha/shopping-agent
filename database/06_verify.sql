-- ─────────────────────────────────────────────────────────
-- Step 6: Verify Everything Works
-- Run in AlloyDB Studio after embeddings are complete
-- ─────────────────────────────────────────────────────────

-- 1. Product counts per category
SELECT category, COUNT(*) AS total
FROM products
GROUP BY category
ORDER BY category;

-- 2. Embedding coverage
SELECT
    COUNT(*)              AS total_products,
    COUNT(embedding)      AS with_embeddings,
    COUNT(*) - COUNT(embedding) AS missing_embeddings
FROM products;

-- 3. Test vector search
SELECT name, brand, price_inr, rating
FROM products
ORDER BY embedding <=>
    ai.embedding('text-embedding-005','wireless earphones for music')::vector
LIMIT 5;

-- 4. Check sample orders
SELECT o.order_id, p.name, o.status, o.payment_method
FROM orders o
JOIN products p ON o.product_id = p.id
ORDER BY o.order_date DESC;

-- 5. Check hero products
SELECT name, brand, price_inr, discount_percent, rating
FROM products
WHERE brand = 'boAt' AND price_inr < 2000
ORDER BY price_inr;
