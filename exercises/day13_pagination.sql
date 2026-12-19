-- CareerFlow Day 13: pagination, sorting and filtering.
-- Run in careerflow_test using psql, in a single connection.
\set ON_ERROR_STOP on
SELECT current_database() = 'careerflow_test' AS safe_db \gset
\if :safe_db
\else
  \echo ERROR: This script must run against careerflow_test.
  \quit
\endif

BEGIN;
CREATE TEMP TABLE day13_applications (
    id integer PRIMARY KEY,
    user_id integer NOT NULL,
    company_id integer NOT NULL,
    status text NOT NULL,
    applied_date date NOT NULL,
    salary_expected integer,
    job_title text NOT NULL
) ON COMMIT DROP;

INSERT INTO day13_applications
SELECT g,
       40 + (g - 1) % 10,
       1 + (q / 6) % 100,
       (ARRAY['APPLIED','SHORTLISTED','INTERVIEW','OFFERED',
              'REJECTED','WITHDRAWN'])[1 + q % 6],
       DATE '2025-01-01' + ((q / 6) % 730),
       CASE WHEN q % 7 = 0 THEN NULL ELSE 30000 + (q % 100) * 1000 END,
       'Software Engineer ' || g
FROM generate_series(1, 100000) AS series(g)
CROSS JOIN LATERAL (SELECT (g - 1) / 10 AS q) AS d;

CREATE INDEX ix_day13_user_id_id
    ON day13_applications (user_id, id);
CREATE INDEX ix_day13_user_id_status
    ON day13_applications (user_id, status);
CREATE INDEX ix_day13_company_id
    ON day13_applications (company_id);
ANALYZE day13_applications;

\echo === Dataset verification ===
SELECT count(*) AS total_rows, count(DISTINCT user_id) AS users,
       count(DISTINCT company_id) AS companies
FROM pg_temp.day13_applications;
SELECT status, count(*) FROM pg_temp.day13_applications
WHERE user_id = 42 GROUP BY status ORDER BY status;

\echo === A: three consecutive pages (page size 10) ===
\echo Page 1
SELECT id FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 10 OFFSET 0;
\echo Page 2
SELECT id FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 10 OFFSET 10;
\echo Page 3
SELECT id FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 10 OFFSET 20;

\echo === B/C: comparable pagination queries ===
-- Cursor is the final ID of the preceding page; calculate outside timed query.
SELECT id AS anchor_id FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 1 OFFSET 7999 \gset
\echo Cursor anchor: :anchor_id

-- Check equivalence including order, not just counts.
WITH offset_page AS (
    SELECT id FROM pg_temp.day13_applications
    WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 8000
), cursor_page AS (
    SELECT id FROM pg_temp.day13_applications
    WHERE user_id = 42 AND id > :anchor_id ORDER BY id LIMIT 20
)
SELECT (SELECT array_agg(id ORDER BY id) FROM offset_page) =
       (SELECT array_agg(id ORDER BY id) FROM cursor_page) AS same_ids,
       (SELECT count(*) FROM offset_page) AS offset_rows,
       (SELECT count(*) FROM cursor_page) AS cursor_rows,
       (SELECT min(id) FROM cursor_page) AS first_id,
       (SELECT max(id) FROM cursor_page) AS last_id;

-- One warm-up per shape (not counted in medians).
\echo Warm-up shallow
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 0;
\echo Warm-up deep
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 8000;
\echo Warm-up cursor
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 AND id > :anchor_id ORDER BY id LIMIT 20;

-- Five measured rounds, alternating order to reduce ordering bias.
\echo === Run 1: B shallow OFFSET 0 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 0;
\echo === Run 1: B/C deep OFFSET 8000 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 8000;
\echo === Run 1: C cursor ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 AND id > :anchor_id ORDER BY id LIMIT 20;
\echo === Run 2: C cursor ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 AND id > :anchor_id ORDER BY id LIMIT 20;
\echo === Run 2: B/C deep OFFSET 8000 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 8000;
\echo === Run 2: B shallow OFFSET 0 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 0;
\echo === Run 3: B shallow OFFSET 0 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 0;
\echo === Run 3: B/C deep OFFSET 8000 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 8000;
\echo === Run 3: C cursor ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 AND id > :anchor_id ORDER BY id LIMIT 20;
\echo === Run 4: C cursor ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 AND id > :anchor_id ORDER BY id LIMIT 20;
\echo === Run 4: B/C deep OFFSET 8000 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 8000;
\echo === Run 4: B shallow OFFSET 0 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 0;
\echo === Run 5: B shallow OFFSET 0 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 0;
\echo === Run 5: B/C deep OFFSET 8000 ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY id LIMIT 20 OFFSET 8000;
\echo === Run 5: C cursor ===
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM pg_temp.day13_applications
WHERE user_id = 42 AND id > :anchor_id ORDER BY id LIMIT 20;

\echo === D: combined filtering and pagination ===
SELECT id, status, company_id, applied_date
FROM pg_temp.day13_applications
WHERE user_id = 42 AND status = 'APPLIED' AND company_id = 5
  AND applied_date BETWEEN DATE '2025-01-01' AND DATE '2026-12-31'
ORDER BY applied_date DESC, id DESC LIMIT 5 OFFSET 0;

SELECT id, status, company_id, applied_date
FROM pg_temp.day13_applications
WHERE user_id = 42 AND status = 'APPLIED' AND company_id = 5
  AND applied_date BETWEEN DATE '2025-01-01' AND DATE '2026-12-31'
ORDER BY applied_date DESC, id DESC LIMIT 5 OFFSET 5;

\echo === E: nonunique sorting vs deterministic tie-breaker ===
-- Find a tied date. The date-only query does NOT guarantee tie order.

-- check if there are ties
SELECT applied_date, count(*) AS tied_rows
FROM pg_temp.day13_applications WHERE user_id = 42
GROUP BY applied_date HAVING count(*) > 1
ORDER BY applied_date LIMIT 1;

SELECT id, applied_date FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY applied_date ASC LIMIT 10 OFFSET 0;
SELECT id, applied_date FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY applied_date ASC LIMIT 10 OFFSET 10;
SELECT id, applied_date FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY applied_date ASC, id ASC LIMIT 10 OFFSET 0;
SELECT id, applied_date FROM pg_temp.day13_applications
WHERE user_id = 42 ORDER BY applied_date ASC, id ASC LIMIT 10 OFFSET 10;

\echo === F: filtered count independent of pagination ===
SELECT count(*) AS total_matching
FROM pg_temp.day13_applications
WHERE user_id = 42 AND status = 'APPLIED' AND company_id = 5
  AND applied_date BETWEEN DATE '2025-01-01' AND DATE '2026-12-31';

WITH filtered AS (
    SELECT id, applied_date FROM pg_temp.day13_applications
    WHERE user_id = 42 AND status = 'APPLIED' AND company_id = 5
      AND applied_date BETWEEN DATE '2025-01-01' AND DATE '2026-12-31'
)
SELECT count(*) AS page_items FROM (
    SELECT id FROM filtered ORDER BY applied_date DESC, id DESC LIMIT 5 OFFSET 15
) AS page;

-- The table and its indexes are temporary; no persistent data changes.
ROLLBACK;
\echo === Day 13 experiments finished ===
