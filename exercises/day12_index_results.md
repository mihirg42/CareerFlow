# Day 12 — PostgreSQL Indexing and Query Optimization

## Benchmark environment and methodology

- Database: `careerflow_test`; temporary benchmark tables.
- Source: supplied output of `exercises/day12_indexes.sql` executed through psql.
- Dataset: deterministic `generate_series()` data, with table statistics refreshed using `ANALYZE`.
- Measurement: `EXPLAIN (ANALYZE, BUFFERS)`; execution time excludes planning time. Costs are planner units, not milliseconds.
- Results below are individual observed executions, not medians. Five repeated measurements per configuration have not been supplied.
- Local buffer counters relate to temporary relations; a read need not imply physical disk I/O. Parent plan counters already include child activity.

### Dataset verification

| Metric | Observed |
|---|---:|
| Records | 100,000 |
| Distinct users | 1,000 |
| Distinct companies | 100 |
| Distinct statuses | 6 |
| Earliest date | 2025-01-01 |
| Latest date | 2025-12-31 |
| Minimum salary | 300,000 |
| Maximum salary | 1,790,000 |

All dataset requirements met. The initial missing-schema/index notices are consistent with conditional cleanup on a fresh connection; no SQL errors appear in the supplied output.

## Experiment A — Sequential scan versus indexed lookup

Query: `SELECT * FROM benchmark_applications WHERE user_id = 42;`

| Metric | Without secondary index | Index on `(user_id)` |
|---|---:|---:|
| Plan | Sequential Scan | Bitmap Heap Scan + Bitmap Index Scan |
| Estimated rows | 100 | 100 |
| Actual rows | 100 | 100 |
| Rows removed by filter | 99,900 | 0 reported |
| Heap blocks accessed | 804 (table scan buffer hits) | 100 exact |
| Local buffer hits | 804 | 100 |
| Local buffer reads | 0 | 2 |
| Local buffer writes | 0 | 2 |
| Estimated total cost | 2054.00 | 288.35 |
| Planning time (ms) | 0.105 | 0.281 |
| Execution time (ms) | 14.558 | 0.138 |

**Observed improvement:** 99.05% reduction in execution time (105.49x speedup). The index locates the 100 matching rows instead of evaluating all 100,000 table rows. PostgreSQL uses a bitmap to organize heap access. Both plans return the same row count.

## Experiment B — Selectivity

Index: `(user_id)`.

| Metric | `user_id = 42` | `user_id BETWEEN 1 AND 900` |
|---|---:|---:|
| Matching fraction | 0.1% | 90% |
| Plan | Bitmap Heap + Bitmap Index Scan | Sequential Scan |
| Estimated rows | 100 | 90,043 |
| Actual rows | 100 | 90,000 |
| Rows removed by filter | 0 reported | 10,000 |
| Heap blocks | 100 exact | 804 table scan hits |
| Local buffer hits | 102 | 804 |
| Estimated total cost | 288.35 | 2304.00 |
| Planning time (ms) | 0.020 | 0.082 |
| Execution time (ms) | 0.052 | 13.854 |

For the selective query, indexed access avoids most rows and pages. For the broad query, scanning the heap directly is cheaper than retrieving most rows through the index. These queries return different amounts of data; their execution times are not a before/after speedup measurement.

## Experiment C — Composite index ordering

Configurations: C1 `(user_id)`, C2 `(user_id, status)`, C3 `(status, user_id)`. Each was tested separately.

| Config | Predicate | Plan | Estimated rows | Actual rows | Total cost | Planning (ms) | Execution (ms) |
|---|---|---|---:|---:|---:|---:|---:|
| C1 | user 42 + WITHDRAWN | Bitmap Heap + Index | 17 | 34 | 288.58 | 0.050 | 0.097 |
| C1 | user 42 | Bitmap Heap + Index | 100 | 100 | 288.35 | 0.025 | 0.059 |
| C1 | WITHDRAWN | Seq Scan | 16,990 | 16,666 | 2054.00 | 0.017 | 9.044 |
| C2 | user 42 + WITHDRAWN | Bitmap Heap + Index | 17 | 34 | 65.31 | 0.160 | 0.048 |
| C2 | user 42 | Bitmap Heap + Index | 100 | 100 | 288.35 | 0.011 | 0.044 |
| C2 | WITHDRAWN | Seq Scan | 16,990 | 16,666 | 2054.00 | 0.009 | 5.646 |
| C3 | user 42 + APPLIED | Bitmap Heap + Index | 17 | 0 | 65.31 | 0.139 | 0.024 |
| C3 | user 42 | Bitmap Heap + Index | 100 | 100 | 1417.60 | 0.010 | 0.503 |
| C3 | APPLIED | Bitmap Heap + Index | 16,553 | 16,667 | 1203.49 | 0.179 | 8.151 |

### Execution buffers and filtering

| Config | Predicate | Heap blocks (exact, or scan hits) | Rows removed by filter (reported) | Local hits | Local reads | Local writes |
|---|---|---:|---:|---:|---:|---:|
| C1 | user + WITHDRAWN | 100 | 66 | 102 | 0 | 0 |
| C1 | user | 100 | 0 | 102 | 0 | 0 |
| C1 | WITHDRAWN | 804 | 83,334 | 804 | 0 | 0 |
| C2 | user + WITHDRAWN | 34 | 0 | 34 | 2 | 2 |
| C2 | user | 100 | 0 | 102 | 0 | 0 |
| C2 | WITHDRAWN | 804 | 83,334 | 804 | 0 | 0 |
| C3 | user + APPLIED | 0 (no matching entries) | 0 | 0 | 2 | 2 |
| C3 | user | 100 | 0 | 102 | 93 | 93 |
| C3 | APPLIED | 804 | 0 | 821 | 0 | 0 |

For the equivalent two-condition query in C1 and C2, the composite index reduces execution time by 50.52% (2.02x speedup), heap blocks by 66%, and eliminates the 66 post-retrieval filter rejections. Both return 34 rows. C2 also supports user-only lookup through its leading column. C3 supports user-only lookup in the observed plan, but with substantially higher estimated cost and more index page accesses. The status-leading index supports status-only filtering, although that query visits all 804 heap blocks in this run.

**Cardinality limitation:** the deterministic user/status generation is correlated. User 42 has no APPLIED rows, while it has 34 WITHDRAWN rows; C1 and C2 estimate 17 for WITHDRAWN. Consequently C3's two-condition and status-only measurements are not directly comparable with C1/C2, which use WITHDRAWN. Rerun C3 with WITHDRAWN (or use an identical predicate in all three configurations) before making a three-way performance claim. For CareerFlow's user-scoped workload, user-first ordering is supported by the user-only and equivalent C1/C2 tests, subject to the actual production query audit. Do not add redundant indexes solely because a benchmark index performed well.

## Experiment D — Indexes and sorting

Query: `SELECT * FROM benchmark_applications WHERE user_id = 42 ORDER BY applied_date DESC LIMIT 10;`

| Metric | `(user_id)` | `(user_id, applied_date DESC)` |
|---|---:|---:|
| Plan | Limit + Sort + Bitmap Heap/Index | Limit + Index Scan |
| Rows retrieved by scan | 100 | 10 |
| Final rows | 10 | 10 |
| Sort | Top-N heapsort (26 kB) | No explicit Sort |
| Local buffer hits | 100 | 10 |
| Local reads / writes | 2 / 2 | 2 / 2 |
| Root total cost | 290.54 | 38.87 |
| Planning time (ms) | 0.209 | 0.209 |
| Execution time (ms) | 0.118 | 0.045 |

**Observed improvement:** 61.86% execution time reduction (2.62x speedup). The index supplies rows in the requested order for a fixed user, allowing the executor to stop after 10 rows rather than retrieving 100 and sorting them. If stable ordering among identical dates is required, add an explicit tie-breaker to the query and evaluate a corresponding index.

## Experiment E — Index-only scan and visibility map

Index: `(user_id)`.

| Metric | SELECT * before VACUUM | SELECT user_id before VACUUM | SELECT user_id after VACUUM |
|---|---:|---:|---:|
| Plan | Bitmap Heap + Index | Bitmap Heap + Index | Index Only Scan |
| Actual rows | 100 | 100 | 100 |
| Heap blocks (exact) | 100 | 100 | No heap fetches |
| Heap Fetches counter | Not reported | Not reported | 0 |
| Local hits | 100 | 102 | 3 |
| Local reads / writes | 2 / 2 | 0 / 0 | 0 / 0 |
| Estimated total cost | 288.35 | 288.35 | 6.04 |
| Planning time (ms) | 0.422 | 0.018 | 0.038 |
| Execution time (ms) | 0.143 | 0.052 | 0.015 |

**Observed improvement for the identical indexed-column query:** 71.15% execution time reduction (3.47x speedup). Before VACUUM, PostgreSQL used a bitmap heap scan even though the requested column was in the index. After `VACUUM (ANALYZE)`, visibility information allowed the Index Only Scan to avoid heap visits entirely. The pre-VACUUM plan reports 100 heap blocks, not an Index Only Scan `Heap Fetches` counter; these metrics are not interchangeable.

## Experiment F — Index storage and write overhead

Both temporary tables started with 100,000 rows and a primary key. The indexed variant also had four secondary indexes: `(user_id)`, `(user_id, status)`, `(user_id, applied_date DESC)`, and `(company_id)`. These are experimental configurations, not a proposed production index set.

### Storage before inserting additional records

| Metric | Primary key only | Primary key + four secondary indexes |
|---|---:|---:|
| Table size | 6,456 kB | 6,456 kB |
| Index size | 2,208 kB | 6,480 kB |
| Total size (as printed) | 8,664 kB | 13 MB |

Additional index storage: 4,272 kB (193.48% increase, 2.93x index storage). Adding reported table and index sizes gives approximately 12,936 kB for the indexed variant, about 49.31% greater total storage; the psql total is rounded to 13 MB.

### Insert 10,000 additional records

| Metric | Primary key only | Primary key + secondary indexes |
|---|---:|---:|
| Source rows | 10,000 | 10,000 |
| Root plan | Insert + primary-key Index Scan on source | Insert + primary-key Index Scan on source |
| Estimated total cost | 418.70 | 418.70 |
| Planning time (ms) | 0.098 | 0.053 |
| Execution time (ms) | 8.738 | 30.486 |
| Local buffer hits | 40,185 | 120,042 |
| Local reads | 114 | 461 |
| Local dirtied | 111 | 661 |
| Local written | 323 | 242 |

**Observed write overhead:** 21.748 ms additional execution time, a 248.89% increase (3.49x elapsed execution time). Index maintenance increases write work and storage. Identical planner costs do not imply identical actual write costs. The Insert node reports zero output rows because there is no RETURNING clause; its source scan reports 10,000 input rows. Both transactions were rolled back, so the measurement does not include commit latency. Temporary table measurements also do not represent ordinary durable production WAL/commit overhead.

## Summary

| Experiment | Before | After | Observed change |
|---|---:|---:|---|
| A — user lookup | 14.558 ms | 0.138 ms | 99.05% lower execution time |
| B — selectivity | 0.052 ms (0.1%) | 13.854 ms (90%) | Different query cardinalities; no speedup claim |
| C — equivalent C1/C2 | 0.097 ms | 0.048 ms | 50.52% lower execution time |
| D — sorting | 0.118 ms | 0.045 ms | 61.86% lower execution time |
| E — indexed projection | 0.052 ms | 0.015 ms | 71.15% lower execution time |
| F — insertion | 8.738 ms | 30.486 ms | 248.89% higher execution time |

## Conclusions and remaining verification

- Selective predicates can benefit from indexes; broad predicates can favor sequential scans.
- Composite index ordering should follow actual query patterns. User-first ordering is preferable for the observed user-scoped workload, but final CareerFlow indexes must be justified by the repository audit.
- An index matching filtering and sorting can avoid explicit sorting and support early termination with LIMIT.
- Index-only scans depend on available index columns and heap-page visibility information.
- Extra indexes consume space and impose write maintenance overhead. Avoid redundant indexes.
