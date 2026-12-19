# Day 13 — Pagination, filtering and sorting experiments

## Setup

Executed by the learner in `careerflow_test` in a single psql connection using the companion SQL script. The temporary dataset contains 100,000 records, 10 users and 100 companies. User 42 has 10,000 records: 1,667 each for APPLIED, SHORTLISTED, INTERVIEW and OFFERED; 1,666 each for REJECTED and WITHDRAWN.

Indexes: primary key on id, (user_id, id), (user_id, status), and (company_id). The output confirms table creation, insertion, index creation, ANALYZE, all six experiments and final ROLLBACK. No errors appear in the supplied output. Results are learner-run PostgreSQL measurements reviewed by the mentor, not an independent database rerun.

```bash
psql -h localhost -p 5432 -U careerflow_user -d careerflow_test -v ON_ERROR_STOP=1 -f exercises/day13_pagination.sql > exercises/day13_pagination_output.txt 2>&1
```

## Experiment A — Consecutive pages

Page size: 10. Filter: user_id = 42. Ordering: id ASC.

| Page | Offset | Observed IDs |
|---|---:|---|
| 1 | 0 | 3, 13, 23, 33, 43, 53, 63, 73, 83, 93 |
| 2 | 10 | 103, 113, 123, 133, 143, 153, 163, 173, 183, 193 |
| 3 | 20 | 203, 213, 223, 233, 243, 253, 263, 273, 283, 293 |

All three pages returned the expected IDs without overlap. Offset = (page - 1) × page size.

## Experiment B — Shallow vs deep offset

Both queries select the same columns for user 42, order by id and return 20 records. Only the offset changes (0 or 8,000).

- Shallow: primary-key Index Scan emitted 20 matching rows and removed 173 rows by the user filter. It stopped when LIMIT was satisfied.
- Deep: Bitmap Index Scan on ix_day13_user_id_status identified 10,000 rows using the leading user_id column. Bitmap Heap Scan returned 10,000 rows over 1,027 exact heap blocks; quicksort (1,683 kB) emitted 8,020 rows to LIMIT, which skipped 8,000 and returned 20.
- The planner selected a different plan based on estimated work; no index was forced.

## Experiment C — Offset vs cursor

Cursor anchor (last ID of preceding page): 79,993. Ordered equality check returned true. Both queries produced 20 IDs, 80,003 through 80,193 in increments of 10.

The cursor used the primary-key Index Scan with index condition id > 79993 and filter user_id = 42. It emitted 20 rows and removed 180 by the user filter. It avoided the explicit sort and the work of skipping 8,000 matching records. Despite the composite (user_id, id) index being available, PostgreSQL selected the primary key for this dataset.

Anchor retrieval is excluded from timed execution; a client already holding the last ID can use it immediately. An arbitrary page jump requiring an anchor lookup has additional cost.

### Measured results (B and C)

One warm-up per query, then five measured runs in alternating query order. Medians use Execution Time, excluding Planning Time.

| Query | Run 1 ms | Run 2 ms | Run 3 ms | Run 4 ms | Run 5 ms | Median ms |
|---|---:|---:|---:|---:|---:|---:|
| B shallow | 0.088 | 0.099 | 0.069 | 0.093 | 0.067 | 0.088 |
| B/C deep | 13.637 | 12.610 | 13.728 | 9.952 | 13.717 | 13.637 |
| C cursor | 0.128 | 0.089 | 0.111 | 0.084 | 0.113 | 0.111 |

Representative plans from run 1 (all five runs used the same plan shape):

| Query | Top-level total estimated cost | Scan type / index | Actual LIMIT rows | Underlying scan rows emitted | Top-level local buffers hit/read |
|---|---:|---|---:|---|---|
| B shallow | 8.04 | Index Scan / day13_applications_pkey | 20 | 20; 173 removed by filter | 3 / 1 |
| B/C deep | 1952.11 | Bitmap Index Scan / ix_day13_user_id_status → Bitmap Heap Scan → Sort | 20 | 10,000; Sort emits 8,020 | 5 / 1032 |
| C cursor | 8.60 | Index Scan / day13_applications_pkey | 20 | 20; 180 removed by filter | 4 / 2 |

The deep offset took approximately 155 times the shallow query's median time (13.637 / 0.088). For equivalent result sets, the deep offset took approximately 123 times the cursor query's median time (13.637 / 0.111), a 99.19% reduction in observed median execution time for cursor pagination.

The deep offset touched 1,037 local buffers (hits + reads) versus 6 for the cursor in run 1. Local reads are not necessarily physical disk reads. Buffer counts at parent nodes already include children; do not sum the levels. Estimated costs are planner units, not milliseconds.

## Experiment D — Combined filters

Scope: user 42, status APPLIED, company 5, inclusive date range 2025-01-01 through 2026-12-31. Sort: applied_date DESC, id DESC. Page size: 5.

| Page | Observed IDs |
|---|---|
| 1 | 42243, 84243, 36243, 78243, 30243 |
| 2 | 72243, 24243, 66243, 18243, 60243 |

Both pages matched the expected IDs, all displayed statuses were APPLIED, all company IDs were 5, and dates were within the specified range in descending order.

## Experiment E — Sorting ties

18 records share the date 2025-01-01 for user 42.

Date-only ordering produced seven IDs in both pages: 3, 13, 23, 33, 53, 43803 and 43823. Consequently, the two pages of 10 rows contained only 13 distinct IDs. The tie ordering was not deterministic even with unchanged data.

With ORDER BY applied_date ASC, id ASC, the observed pages were:

| Page | Observed IDs |
|---|---|
| 1 | 3, 13, 23, 33, 43, 53, 43803, 43813, 43823, 43833 |
| 2 | 43843, 43853, 87603, 87613, 87623, 87633, 87643, 87653, 63, 73 |

All 20 IDs were distinct. Adding a unique tie-breaker defines a deterministic ordering for an unchanged dataset. Concurrent writes can still shift offset pagination.

## Experiment F — Filtered total

Same filters as D.

| Metric | Observed / derived value |
|---|---:|
| Total matching records (observed) | 17 |
| Page size | 5 |
| Total pages (derived) | 4 |
| Fourth-page item count (observed) | 2 |

The count uses the same ownership and filters but omits LIMIT and OFFSET. The number of items on the current page is not the total matching count.

## Conclusions and limitations

- Deep offsets can require significantly more scan, sorting and buffer work than shallow offsets.
- Cursor pagination can avoid skipping earlier matching records, as demonstrated by identical outputs and much lower measured cost and time.
- Deterministic sorting is essential: the date-only experiment directly demonstrated overlapping pages.
- Apply all filters and ownership constraints before pagination and use those same conditions for the independent total count.
- The benchmark used a synthetic temporary table and warmed, single-session execution, not actual production workload, concurrent access or controlled cold-cache measurements. The observed speedup is specific to this benchmark; it is not a universal performance guarantee.
- The planner used the primary key for shallow and cursor queries and the user/status index for the deep query. The results do not justify automatically adding or removing indexes.

**Completion status:** All experiments A–F executed and documented successfully.
