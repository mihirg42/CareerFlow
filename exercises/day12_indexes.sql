DO $$
BEGIN
    IF current_database() <> 'careerflow_test' THEN
        RAISE EXCEPTION 'Benchmark requires careerflow_test';
    END IF;
END $$;

-- Setup
DROP TABLE IF EXISTS pg_temp.benchmark_applications;

CREATE TEMP TABLE benchmark_applications (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INTEGER NOT NULL,
    company_id INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL,
    applied_date DATE NOT NULL,
    salary_expected INTEGER
);

INSERT INTO benchmark_applications (
    user_id,
    company_id,
    status,
    applied_date,
    salary_expected
)
SELECT
    ((i - 1) % 1000) + 1,

    (((i - 1) / 1000) % 100) + 1,

    (ARRAY[
        'APPLIED',
        'SHORTLISTED',
        'INTERVIEW',
        'OFFERED',
        'REJECTED',
        'WITHDRAWN'
    ])[((i - 1) % 6) + 1],

    DATE '2025-01-01' + ((i - 1) % 365),

    300000 + ((i - 1) % 150) * 10000

FROM generate_series(1, 100000) AS g(i);

ANALYZE benchmark_applications;

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT user_id) AS distinct_users,
    COUNT(DISTINCT company_id) AS distinct_companies,
    COUNT(DISTINCT status) AS distinct_statuses,
    MIN(applied_date) AS earliest_date,
    MAX(applied_date) AS latest_date,
    MIN(salary_expected) AS minimum_salary,
    MAX(salary_expected) AS maximum_salary
FROM benchmark_applications;

-- ==========================================
-- Experiment A: Sequential Scan vs Index Scan
-- ==========================================
SELECT 'Experiment A: Sequential Scan vs Index Scan' AS label;

DROP INDEX IF EXISTS pg_temp.ix_benchmark_user_id;

-- Before creating the index

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42;

-- Create index

CREATE INDEX ix_benchmark_user_id
ON benchmark_applications (user_id);

-- After creating the index

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42;

-- ==========================================
-- Experiment B: Selectivity
-- ==========================================

SELECT 'Experiment B: Selectivity' AS label;

-- High selectivity: approximately 0.1% of records

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42;

-- Low selectivity: approximately 90% of records

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id BETWEEN 1 AND 900;

-- ==========================================
-- Experiment C: Composite Indexes
-- ==========================================
SELECT 'Experiment C: Composite Indexes' AS label;

-- Configuration 1: user_id
SELECT 'Configuration 1: user_id' AS label;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42
AND status = 'WITHDRAWN';

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE status = 'WITHDRAWN';

-- Configuration 2: user_id, status
SELECT 'Configuration 2: user_id, status' AS label;

DROP INDEX pg_temp.ix_benchmark_user_id;

CREATE INDEX ix_benchmark_user_status
ON benchmark_applications (user_id, status);

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42
AND status = 'WITHDRAWN';

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE status = 'WITHDRAWN';

-- Configuration 3: status, user_id
SELECT 'Configuration 3: status, user_id' AS label;

DROP INDEX pg_temp.ix_benchmark_user_status;

CREATE INDEX ix_benchmark_status_user
ON benchmark_applications (status, user_id);

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42
AND status = 'APPLIED';

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE status = 'APPLIED';

-- Cleanup

DROP INDEX pg_temp.ix_benchmark_status_user;

-- ==========================================
-- Experiment D: Indexes and Sorting
-- ==========================================
SELECT 'Experiment D: Indexes and Sorting' AS label;

CREATE INDEX ix_benchmark_user_id
ON benchmark_applications (user_id);

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42
ORDER BY applied_date DESC
LIMIT 10;

DROP INDEX pg_temp.ix_benchmark_user_id;

CREATE INDEX ix_benchmark_user_date
ON benchmark_applications (user_id, applied_date DESC);

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42
ORDER BY applied_date DESC
LIMIT 10;

-- ==========================================
-- Experiment E: Index Only Scan
-- ==========================================
SELECT 'Experiment E: Index Only Scan' AS label;

DROP INDEX pg_temp.ix_benchmark_user_date;

CREATE INDEX ix_benchmark_user_id
ON benchmark_applications (user_id);

-- Query requiring columns outside the index

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM benchmark_applications
WHERE user_id = 42;

-- Query requiring only an indexed column

EXPLAIN (ANALYZE, BUFFERS)
SELECT user_id
FROM benchmark_applications
WHERE user_id = 42;

-- Update visibility information

VACUUM (ANALYZE) benchmark_applications;

-- Repeat the indexed-column query

EXPLAIN (ANALYZE, BUFFERS)
SELECT user_id
FROM benchmark_applications
WHERE user_id = 42;


-- ==========================================
-- Experiment F: Write Overhead
-- ==========================================
SELECT 'Experiment F: Write Overhead' AS label;

DROP TABLE IF EXISTS pg_temp.benchmark_without_indexes;
DROP TABLE IF EXISTS pg_temp.benchmark_with_indexes;

CREATE TEMP TABLE benchmark_without_indexes (
    LIKE benchmark_applications INCLUDING ALL
);

CREATE TEMP TABLE benchmark_with_indexes (
    LIKE benchmark_applications INCLUDING ALL
);


-- removes indexes accept pk(secondary indexes)
DO $$
DECLARE
    idx RECORD;
BEGIN
    FOR idx IN
        SELECT indexrelid::regclass AS index_name
        FROM pg_index
        WHERE indrelid IN (
            'pg_temp.benchmark_without_indexes'::regclass,
            'pg_temp.benchmark_with_indexes'::regclass
        )
        AND NOT indisprimary
    LOOP
        EXECUTE format(
            'DROP INDEX %s',
            idx.index_name
        );
    END LOOP;
END $$;

--populating the tables

INSERT INTO benchmark_without_indexes (
    user_id,
    company_id,
    status,
    applied_date,
    salary_expected
)
SELECT
    user_id,
    company_id,
    status,
    applied_date,
    salary_expected
FROM benchmark_applications
ORDER BY id;

INSERT INTO benchmark_with_indexes (
    user_id,
    company_id,
    status,
    applied_date,
    salary_expected
)
SELECT
    user_id,
    company_id,
    status,
    applied_date,
    salary_expected
FROM benchmark_applications
ORDER BY id;


-- Add secondary indexes to one table
CREATE INDEX ix_write_user_id
ON benchmark_with_indexes (user_id);

CREATE INDEX ix_write_user_status
ON benchmark_with_indexes (user_id, status);

CREATE INDEX ix_write_user_date
ON benchmark_with_indexes (user_id, applied_date DESC);

CREATE INDEX ix_write_company_id
ON benchmark_with_indexes (company_id);

ANALYZE benchmark_without_indexes;
ANALYZE benchmark_with_indexes;

--Compare storage
SELECT
    'Without secondary indexes' AS configuration,
    pg_size_pretty(
        pg_table_size('pg_temp.benchmark_without_indexes')
    ) AS table_size,
    pg_size_pretty(
        pg_indexes_size('pg_temp.benchmark_without_indexes')
    ) AS index_size,
    pg_size_pretty(
        pg_total_relation_size('pg_temp.benchmark_without_indexes')
    ) AS total_size

UNION ALL

SELECT
    'With secondary indexes',
    pg_size_pretty(
        pg_table_size('pg_temp.benchmark_with_indexes')
    ),
    pg_size_pretty(
        pg_indexes_size('pg_temp.benchmark_with_indexes')
    ),
    pg_size_pretty(
        pg_total_relation_size('pg_temp.benchmark_with_indexes')
    );

-- Measure insertion without secondary indexes

BEGIN;

EXPLAIN (ANALYZE, BUFFERS)
INSERT INTO benchmark_without_indexes (
    user_id,
    company_id,
    status,
    applied_date,
    salary_expected
)
SELECT
    user_id,
    company_id,
    status,
    applied_date,
    salary_expected
FROM benchmark_applications
WHERE id BETWEEN 1 AND 10000;

ROLLBACK;

--Measure insertion with secondary indexes
BEGIN;

EXPLAIN (ANALYZE, BUFFERS)
INSERT INTO benchmark_with_indexes (
    user_id,
    company_id,
    status,
    applied_date,
    salary_expected
)
SELECT
    user_id,
    company_id,
    status,
    applied_date,
    salary_expected
FROM benchmark_applications
WHERE id BETWEEN 1 AND 10000;

ROLLBACK;

--cleanup
DROP TABLE pg_temp.benchmark_without_indexes;
DROP TABLE pg_temp.benchmark_with_indexes;