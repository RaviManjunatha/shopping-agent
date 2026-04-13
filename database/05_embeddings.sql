-- ─────────────────────────────────────────────────────────
-- Step 5: Generate Vector Embeddings
-- Run MULTIPLE TIMES in AlloyDB Studio until count = 0
-- Each run processes 5000 rows
-- ─────────────────────────────────────────────────────────

WITH rows_to_update AS (
    SELECT id FROM products
    WHERE embedding IS NULL
    LIMIT 5000
)
UPDATE products
SET embedding = ai.embedding(
    'text-embedding-005',
    name || ' ' || brand || ' ' ||
    category || ' ' || subcategory || ' ' ||
    COALESCE(description,'')
)::vector
FROM rows_to_update
WHERE products.id = rows_to_update.id
  AND embedding IS NULL;

-- Check remaining — run until this returns 0
SELECT COUNT(*) AS still_needs_embedding
FROM products
WHERE embedding IS NULL;
