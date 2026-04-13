-- ─────────────────────────────────────────────────────────
-- Step 2: Enable Extensions
-- Run in AlloyDB Studio
-- ─────────────────────────────────────────────────────────

CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE;
CREATE EXTENSION IF NOT EXISTS vector;

GRANT EXECUTE ON FUNCTION embedding TO postgres;

-- Verify
SELECT extname, extversion
FROM pg_extension
WHERE extname IN ('vector', 'google_ml_integration');
