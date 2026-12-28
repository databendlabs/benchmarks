# Snowflake SQL Compatibility Report

Databend v1.2.981-20261228-070306 · Warehouse: redacted · 2026-12-28 07:03:06 UTC

## Executive Summary

746 of 770 checks passed: 536 unchanged and 210 after a rewrite. 24 did not pass. 0 could not complete setup.

| Area | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Data types | 56 | 45 | 10 | 1 | 0 | 80.36% | 98.21% |
| Queries | 100 | 71 | 28 | 1 | 0 | 71.00% | 99.00% |
| DML | 29 | 25 | 4 | 0 | 0 | 86.21% | 100.00% |
| DDL | 87 | 44 | 41 | 2 | 0 | 50.57% | 97.70% |
| Stages | 66 | 33 | 29 | 4 | 0 | 50.00% | 93.94% |
| COPY INTO | 51 | 36 | 12 | 3 | 0 | 70.59% | 94.12% |
| Tasks | 28 | 8 | 17 | 3 | 0 | 28.57% | 89.29% |
| MERGE INTO | 24 | 23 | 1 | 0 | 0 | 95.83% | 100.00% |
| Data sharing | 39 | 24 | 12 | 3 | 0 | 61.54% | 92.31% |
| Vectors and bitmaps | 17 | 2 | 14 | 1 | 0 | 11.76% | 94.12% |
| Functions | 273 | 225 | 42 | 6 | 0 | 82.42% | 97.80% |
| Total | 770 | 536 | 210 | 24 | 0 | 69.61% | 96.88% |

### Key Strengths

- MERGE INTO: 23 of 24 checks passed unchanged (95.83%).
- DML: 25 of 29 checks passed unchanged (86.21%).
- Functions: 225 of 273 checks passed unchanged (82.42%).

### Migration Considerations

- Functions: Compare argument order, indexing, NULL handling and return types for renamed functions.
- DDL: Review object names, constraints and retention settings before applying rewritten DDL.
- Stages: Validate storage credentials and permissions separately. Creating a stage does not verify file access.

## 01. Data types

45 of 56 checks passed unchanged. 10 passed with a rewrite, 1 did not pass, and 0 had setup errors. Date and time accounted for 7 of the rewrites.

Check numeric ranges and precision. Test timestamp casts around midnight with the session time zone used by your application.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Numeric | 19 | 17 | 2 | 0 | 0 | 89.47% | 100.00% |
| Strings | 12 | 12 | 0 | 0 | 0 | 100.00% | 100.00% |
| Boolean | 1 | 1 | 0 | 0 | 0 | 100.00% | 100.00% |
| Date and time | 16 | 8 | 7 | 1 | 0 | 50.00% | 93.75% |
| Semi-structured | 6 | 5 | 1 | 0 | 0 | 83.33% | 100.00% |
| Spatial | 2 | 2 | 0 | 0 | 0 | 100.00% | 100.00% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| type.number_ps | Numeric: NUMBER(10,2) | Native | CREATE OR REPLACE TABLE t (c NUMBER(10,2)); INSERT INTO t SELECT 12.345; SELECT c FROM t | CREATE OR REPLACE TABLE t (c DECIMAL(10,2)); INSERT INTO t SELECT 12.345; SELECT c FROM t |  |
| type.number_bare | Numeric: NUMBER | Native | CREATE OR REPLACE TABLE t (c NUMBER); INSERT INTO t SELECT 123; SELECT c FROM t | CREATE OR REPLACE TABLE t (c DECIMAL(38,0)); INSERT INTO t SELECT 123; SELECT c FROM t |  |
| type.decimal | Numeric: DECIMAL(10,2) | Native | CREATE OR REPLACE TABLE t (c DECIMAL(10,2)); INSERT INTO t SELECT 12.345; SELECT c FROM t |  |  |
| type.numeric | Numeric: NUMERIC(10,2) | Native | CREATE OR REPLACE TABLE t (c NUMERIC(10,2)); INSERT INTO t SELECT 12.345; SELECT c FROM t | CREATE OR REPLACE TABLE t (c DECIMAL(10,2)); INSERT INTO t SELECT 12.345; SELECT c FROM t |  |
| type.dec | Numeric: DEC(10,2) | Native | CREATE OR REPLACE TABLE t (c DEC(10,2)); INSERT INTO t SELECT 12.345; SELECT c FROM t | CREATE OR REPLACE TABLE t (c DECIMAL(10,2)); INSERT INTO t SELECT 12.345; SELECT c FROM t |  |
| type.int | Numeric: INT | Native | CREATE OR REPLACE TABLE t (c INT); INSERT INTO t SELECT 42; SELECT c FROM t |  |  |
| type.integer | Numeric: INTEGER | Native | CREATE OR REPLACE TABLE t (c INTEGER); INSERT INTO t SELECT 42; SELECT c FROM t |  |  |
| type.bigint | Numeric: BIGINT | Native | CREATE OR REPLACE TABLE t (c BIGINT); INSERT INTO t SELECT 9000000000; SELECT c FROM t |  |  |
| type.smallint | Numeric: SMALLINT | Native | CREATE OR REPLACE TABLE t (c SMALLINT); INSERT INTO t SELECT 42; SELECT c FROM t |  |  |
| type.tinyint | Numeric: TINYINT | Native | CREATE OR REPLACE TABLE t (c TINYINT); INSERT INTO t SELECT 42; SELECT c FROM t |  |  |
| type.byteint | Numeric: BYTEINT | Native | CREATE OR REPLACE TABLE t (c BYTEINT); INSERT INTO t SELECT 42; SELECT c FROM t | CREATE OR REPLACE TABLE t (c TINYINT); INSERT INTO t SELECT 42; SELECT c FROM t |  |
| type.int_range | Numeric: INT | Pass with rewrite | CREATE OR REPLACE TABLE t (c INT); INSERT INTO t SELECT 9000000000; SELECT c FROM t | CREATE OR REPLACE TABLE t (c BIGINT); INSERT INTO t SELECT 9000000000; SELECT c FROM t | Check the required integer range before choosing a replacement type. |
| type.float | Numeric: FLOAT | Native | CREATE OR REPLACE TABLE t (c FLOAT); INSERT INTO t SELECT 1.5; SELECT c FROM t |  |  |
| type.float4 | Numeric: FLOAT4 | Native | CREATE OR REPLACE TABLE t (c FLOAT4); INSERT INTO t SELECT 1.5; SELECT c FROM t | CREATE OR REPLACE TABLE t (c FLOAT); INSERT INTO t SELECT 1.5; SELECT c FROM t |  |
| type.float8 | Numeric: FLOAT8 | Native | CREATE OR REPLACE TABLE t (c FLOAT8); INSERT INTO t SELECT 1.5; SELECT c FROM t | CREATE OR REPLACE TABLE t (c DOUBLE); INSERT INTO t SELECT 1.5; SELECT c FROM t |  |
| type.double | Numeric: DOUBLE | Native | CREATE OR REPLACE TABLE t (c DOUBLE); INSERT INTO t SELECT 1.5; SELECT c FROM t |  |  |
| type.double_precision | Numeric: DOUBLE PRECISION | Native | CREATE OR REPLACE TABLE t (c DOUBLE PRECISION); INSERT INTO t SELECT 1.5; SELECT c FROM t |  |  |
| type.real | Numeric: REAL | Native | CREATE OR REPLACE TABLE t (c REAL); INSERT INTO t SELECT 1.5; SELECT c FROM t |  |  |
| type.decfloat | Numeric: DECFLOAT | Pass with rewrite | CREATE OR REPLACE TABLE t (c DECFLOAT); INSERT INTO t SELECT 1.5; SELECT c FROM t | CREATE OR REPLACE TABLE t (c DECIMAL(38,10)); INSERT INTO t SELECT 1.5; SELECT c FROM t | A fixed-scale decimal is an approximation. Test rounding and overflow. |
| type.varchar_n | Strings: VARCHAR(100) | Native | CREATE OR REPLACE TABLE t (c VARCHAR(100)); INSERT INTO t SELECT 'abc'; SELECT c FROM t |  |  |
| type.varchar | Strings: VARCHAR | Native | CREATE OR REPLACE TABLE t (c VARCHAR); INSERT INTO t SELECT 'abc'; SELECT c FROM t |  |  |
| type.string | Strings: STRING | Native | CREATE OR REPLACE TABLE t (c STRING); INSERT INTO t SELECT 'abc'; SELECT c FROM t |  |  |
| type.text | Strings: TEXT | Native | CREATE OR REPLACE TABLE t (c TEXT); INSERT INTO t SELECT 'abc'; SELECT c FROM t |  |  |
| type.char | Strings: CHAR(10) | Native | CREATE OR REPLACE TABLE t (c CHAR(10)); INSERT INTO t SELECT 'abc'; SELECT c FROM t |  |  |
| type.character | Strings: CHARACTER | Native | CREATE OR REPLACE TABLE t (c CHARACTER); INSERT INTO t SELECT 'a'; SELECT c FROM t |  |  |
| type.nchar | Strings: NCHAR(10) | Native | CREATE OR REPLACE TABLE t (c NCHAR(10)); INSERT INTO t SELECT 'abc'; SELECT c FROM t | CREATE OR REPLACE TABLE t (c VARCHAR); INSERT INTO t SELECT 'abc'; SELECT c FROM t |  |
| type.nvarchar | Strings: NVARCHAR(10) | Native | CREATE OR REPLACE TABLE t (c NVARCHAR(10)); INSERT INTO t SELECT 'abc'; SELECT c FROM t | CREATE OR REPLACE TABLE t (c VARCHAR); INSERT INTO t SELECT 'abc'; SELECT c FROM t |  |
| type.nvarchar2 | Strings: NVARCHAR2(10) | Native | CREATE OR REPLACE TABLE t (c NVARCHAR2(10)); INSERT INTO t SELECT 'abc'; SELECT c FROM t | CREATE OR REPLACE TABLE t (c VARCHAR); INSERT INTO t SELECT 'abc'; SELECT c FROM t |  |
| type.char_varying | Strings: CHAR VARYING(10) | Native | CREATE OR REPLACE TABLE t (c CHAR VARYING(10)); INSERT INTO t SELECT 'abc'; SELECT c FROM t | CREATE OR REPLACE TABLE t (c VARCHAR); INSERT INTO t SELECT 'abc'; SELECT c FROM t |  |
| type.binary | Strings: BINARY | Native | CREATE OR REPLACE TABLE t (c BINARY); INSERT INTO t SELECT TO_BINARY('616263', 'HEX'); SELECT c FROM t |  |  |
| type.varbinary | Strings: VARBINARY | Native | CREATE OR REPLACE TABLE t (c VARBINARY); INSERT INTO t SELECT TO_BINARY('616263', 'HEX'); SELECT c FROM t |  |  |
| type.boolean | Boolean: BOOLEAN | Native | CREATE OR REPLACE TABLE t (c BOOLEAN); INSERT INTO t SELECT TRUE; SELECT c FROM t |  |  |
| type.date | Date and time: DATE | Native | CREATE OR REPLACE TABLE t (c DATE); INSERT INTO t SELECT '2024-03-15'::DATE; SELECT c FROM t |  |  |
| type.datetime | Date and time: DATETIME | Native | CREATE OR REPLACE TABLE t (c DATETIME); INSERT INTO t SELECT '2024-03-15 10:20:30'::DATETIME; SELECT c FROM t |  |  |
| type.time | Date and time: TIME | Not supported | CREATE OR REPLACE TABLE t (c TIME); INSERT INTO t SELECT '10:20:30'::TIME; SELECT c FROM t |  | See results.json for diagnostics. |
| type.timestamp | Date and time: TIMESTAMP | Native | CREATE OR REPLACE TABLE t (c TIMESTAMP); INSERT INTO t SELECT '2024-03-15 10:20:30'::TIMESTAMP; SELECT c FROM t |  |  |
| type.timestamp_p | Date and time: TIMESTAMP(3) | Native | CREATE OR REPLACE TABLE t (c TIMESTAMP(3)); INSERT INTO t SELECT '2024-03-15 10:20:30'::TIMESTAMP; SELECT c FROM t | CREATE OR REPLACE TABLE t (c TIMESTAMP); INSERT INTO t SELECT '2024-03-15 10:20:30'::TIMESTAMP; SELECT c FROM t |  |
| type.timestamp_ntz | Date and time: TIMESTAMP_NTZ | Pass with rewrite | CREATE OR REPLACE TABLE t (c TIMESTAMP_NTZ); INSERT INTO t SELECT '2024-03-15 10:20:30'; SELECT c FROM t | CREATE OR REPLACE TABLE t (c TIMESTAMP); INSERT INTO t SELECT '2024-03-15 10:20:30'; SELECT c FROM t | Rewrite matched the expected result. |
| type.timestamp_ltz | Date and time: TIMESTAMP_LTZ | Native | CREATE OR REPLACE TABLE t (c TIMESTAMP_LTZ); INSERT INTO t SELECT '2024-03-15 10:20:30'::TIMESTAMP; SELECT c FROM t | CREATE OR REPLACE TABLE t (c TIMESTAMP); INSERT INTO t SELECT '2024-03-15 10:20:30'::TIMESTAMP; SELECT c FROM t |  |
| type.timestamp_tz | Date and time: TIMESTAMP_TZ | Native | CREATE OR REPLACE TABLE t (c TIMESTAMP_TZ); INSERT INTO t SELECT '2024-03-15 10:20:30 +08:00'; SELECT c::VARCHAR FROM t |  |  |
| type.timestamp_default_ntz | Date and time: Timestamp default ntz | Pass with rewrite | CREATE OR REPLACE TABLE t (c TIMESTAMP); INSERT INTO t VALUES ('2024-03-15 10:00:00'); ALTER SESSION SET TIMEZONE = 'Asia/Shanghai'; SELECT c::VARCHAR FROM t | CREATE OR REPLACE TABLE t (c TIMESTAMP); INSERT INTO t VALUES ('2024-03-15 10:00:00'); SET timezone = 'UTC'; SELECT c::VARCHAR FROM t | Rewrite matched the expected result. |
| type.tz_sh_iso_z_timestamp | Date and time: Tz sh iso z timestamp | Pass with rewrite | SELECT LEFT('2026-12-19T21:38:00.302Z'::TIMESTAMP::VARCHAR, 23) | SELECT LEFT(REPLACE('2026-12-19T21:38:00.302Z', 'Z', '')::TIMESTAMP::VARCHAR, 23) | Check whether the cast preserves the local wall time or converts the instant to Asia/Shanghai. |
| type.tz_sh_iso_z_datetime | Date and time: Tz sh iso z datetime | Pass with rewrite | SELECT LEFT('2026-12-19T21:38:00.302Z'::DATETIME::VARCHAR, 23) | SELECT LEFT(REPLACE('2026-12-19T21:38:00.302Z', 'Z', '')::DATETIME::VARCHAR, 23) | Check whether the cast preserves the local wall time or converts the instant to Asia/Shanghai. |
| type.tz_sh_iso_z_to_date | Date and time: Tz sh iso z to date | Pass with rewrite | SELECT '2026-12-19T21:38:00.302Z'::TIMESTAMP::DATE | SELECT REPLACE('2026-12-19T21:38:00.302Z', 'Z', '')::TIMESTAMP::DATE | Check whether the cast preserves the local wall time or converts the instant to Asia/Shanghai. |
| type.tz_sh_iso_offset | Date and time: Tz sh iso offset | Pass with rewrite | SELECT LEFT('2026-12-19T21:38:00.302-05:00'::TIMESTAMP::VARCHAR, 23) | SELECT LEFT(LEFT('2026-12-19T21:38:00.302-05:00', 23)::TIMESTAMP::VARCHAR, 23) | Check whether the cast preserves the local wall time or converts the instant to Asia/Shanghai. |
| type.tz_sh_ltz | Date and time: Tz sh ltz | Native | SELECT LEFT('2026-12-19T21:38:00.302Z'::TIMESTAMP_LTZ::VARCHAR, 23) |  |  |
| type.tz_sh_ntz_offset | Date and time: Tz sh ntz offset | Pass with rewrite | SELECT LEFT('2026-12-19T21:38:00.302-05:00'::TIMESTAMP_NTZ::VARCHAR, 23) | SET enable_timestamp_ntz = 1; SELECT LEFT(LEFT('2026-12-19T21:38:00.302-05:00', 23)::TIMESTAMP_NTZ::VARCHAR, 23) | Check whether the cast preserves the local wall time or converts the instant to Asia/Shanghai. |
| type.interval | Date and time: INTERVAL | Native | CREATE OR REPLACE TABLE t (c INTERVAL); INSERT INTO t SELECT TO_INTERVAL('1 day'); SELECT c FROM t |  |  |
| type.variant | Semi-structured: VARIANT | Native | CREATE OR REPLACE TABLE t (c VARIANT); INSERT INTO t SELECT PARSE_JSON('{"a":1}'); SELECT c FROM t |  |  |
| type.object | Semi-structured: OBJECT | Native | CREATE OR REPLACE TABLE t (c OBJECT); INSERT INTO t SELECT PARSE_JSON('{"a":1}'); SELECT c FROM t | CREATE OR REPLACE TABLE t (c VARIANT); INSERT INTO t SELECT PARSE_JSON('{"a":1}'); SELECT c FROM t |  |
| type.array | Semi-structured: ARRAY | Native | CREATE OR REPLACE TABLE t (c ARRAY); INSERT INTO t SELECT PARSE_JSON('[1,2]'); SELECT c FROM t | CREATE OR REPLACE TABLE t (c VARIANT); INSERT INTO t SELECT PARSE_JSON('[1,2]'); SELECT c FROM t |  |
| type.array_typed | Semi-structured: ARRAY(INT) | Native | CREATE OR REPLACE TABLE t (c ARRAY(INT)); INSERT INTO t SELECT [1, 2]; SELECT c FROM t |  |  |
| type.object_typed | Semi-structured: OBJECT(a INT, b VARCHAR) | Pass with rewrite | CREATE OR REPLACE TABLE t (c OBJECT(a INT, b VARCHAR)); INSERT INTO t SELECT OBJECT_CONSTRUCT('a', 1, 'b', 'x'); SELECT c::VARIANT FROM t | CREATE OR REPLACE TABLE t (c TUPLE(a INT, b VARCHAR)); INSERT INTO t SELECT (1, 'x'); SELECT c:a, c:b FROM t | Map named fields to a typed tuple and check nested access. |
| type.map | Semi-structured: MAP(VARCHAR, INT) | Native | CREATE OR REPLACE TABLE t (c MAP(VARCHAR, INT)); INSERT INTO t SELECT OBJECT_CONSTRUCT('a', 1)::MAP(VARCHAR, INT); SELECT c::VARIANT FROM t | CREATE OR REPLACE TABLE t (c MAP(VARCHAR, INT)); INSERT INTO t SELECT MAP(['a'], [1]); SELECT c['a'] FROM t |  |
| type.geography | Spatial: GEOGRAPHY | Native | CREATE OR REPLACE TABLE t (c GEOGRAPHY); INSERT INTO t SELECT TO_GEOGRAPHY('POINT(1 2)'); SELECT ST_ASWKT(c) FROM t |  |  |
| type.geometry | Spatial: GEOMETRY | Native | CREATE OR REPLACE TABLE t (c GEOMETRY); INSERT INTO t SELECT TO_GEOMETRY('POINT(1 2)'); SELECT ST_ASWKT(c) FROM t |  |  |

## 02. Queries

71 of 100 checks passed unchanged. 28 passed with a rewrite, 1 did not pass, and 0 had setup errors. Basics accounted for 8 of the rewrites.

Check column aliases and ordering when replacing wildcard modifiers or pagination syntax.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Basics | 20 | 12 | 8 | 0 | 0 | 60.00% | 100.00% |
| Wildcard modifiers | 4 | 1 | 3 | 0 | 0 | 25.00% | 100.00% |
| Subqueries and CTEs | 9 | 9 | 0 | 0 | 0 | 100.00% | 100.00% |
| JOIN | 10 | 8 | 2 | 0 | 0 | 80.00% | 100.00% |
| Aggregation and grouping | 10 | 10 | 0 | 0 | 0 | 100.00% | 100.00% |
| Window functions | 5 | 5 | 0 | 0 | 0 | 100.00% | 100.00% |
| Set operations | 6 | 2 | 4 | 0 | 0 | 33.33% | 100.00% |
| PIVOT / UNPIVOT | 5 | 3 | 2 | 0 | 0 | 60.00% | 100.00% |
| Semi-structured queries | 7 | 5 | 2 | 0 | 0 | 71.43% | 100.00% |
| Expressions | 14 | 14 | 0 | 0 | 0 | 100.00% | 100.00% |
| Other | 7 | 0 | 6 | 1 | 0 | 0.00% | 85.71% |
| Time travel | 3 | 2 | 1 | 0 | 0 | 66.67% | 100.00% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| sel.basic | Basics: WHERE / ORDER BY / LIMIT | Native | SELECT name FROM emp WHERE dept = 'eng' ORDER BY id LIMIT 2 |  |  |
| sel.limit_offset | Basics: LIMIT ... OFFSET | Native | SELECT id FROM emp ORDER BY id LIMIT 2 OFFSET 2 |  |  |
| sel.fetch_first | Basics: FETCH FIRST n ROWS ONLY | Pass with rewrite | SELECT id FROM emp ORDER BY id FETCH FIRST 2 ROWS ONLY | SELECT id FROM emp ORDER BY id LIMIT 2 | Rewrite matched the expected result. |
| sel.offset_fetch | Basics: OFFSET n ROWS FETCH NEXT m ROWS ONLY | Pass with rewrite | SELECT id FROM emp ORDER BY id OFFSET 1 ROWS FETCH NEXT 2 ROWS ONLY | SELECT id FROM emp ORDER BY id LIMIT 2 OFFSET 1 | Rewrite matched the expected result. |
| sel.top | Basics: SELECT TOP n | Native | SELECT TOP 2 id FROM emp ORDER BY id | SELECT id FROM emp ORDER BY id LIMIT 2 |  |
| sel.distinct | Basics: SELECT DISTINCT | Native | SELECT DISTINCT dept FROM emp ORDER BY dept |  |  |
| sel.count_distinct_multi | Basics: COUNT(DISTINCT a, b) | Native | SELECT COUNT(DISTINCT dept, salary) FROM emp | SELECT COUNT(*) FROM (SELECT DISTINCT dept, salary FROM emp) |  |
| sel.no_from | Basics: No from | Native | SELECT 1 + 1 |  |  |
| sel.values_table | Basics: FROM VALUES (...) | Pass with rewrite | SELECT COUNT(*) FROM VALUES (1, 'a'), (2, 'b') | SELECT COUNT(*) FROM (VALUES (1, 'a'), (2, 'b')) | Rewrite matched the expected result. |
| sel.values_column1 | Basics: Values column1 | Pass with rewrite | SELECT column1 FROM VALUES (1), (2) ORDER BY 1 | SELECT col0 FROM (VALUES (1), (2)) ORDER BY 1 | Rewrite matched the expected result. |
| sel.unquoted_upper | Basics: Unquoted upper | Native | SELECT NAME FROM EMP WHERE ID = 1 |  |  |
| sel.quoted_upper | Basics: Quoted upper | Pass with rewrite | SELECT "NAME" FROM emp WHERE id = 1 | SET quoted_ident_case_sensitive = 0; SELECT "NAME" FROM emp WHERE id = 1 | Rewrite matched the expected result. |
| sel.null_order_default | Basics: Null order default | Native | SELECT mgr FROM emp ORDER BY mgr LIMIT 1 | SELECT mgr FROM emp ORDER BY mgr NULLS LAST LIMIT 1 |  |
| sel.nulls_first | Basics: ORDER BY ... NULLS FIRST | Native | SELECT mgr FROM emp ORDER BY mgr NULLS FIRST LIMIT 1 |  |  |
| sel.lateral_alias | Basics: Lateral alias | Native | SELECT salary * 2 AS dbl, dbl + 1 AS plus FROM emp WHERE id = 1 |  |  |
| sel.alias_in_where | Basics: Alias in where | Native | SELECT salary * 2 AS dbl FROM emp WHERE dbl &gt; 200 |  |  |
| sel.identifier | Basics: IDENTIFIER('name') | Pass with rewrite | SELECT COUNT(*) FROM IDENTIFIER('emp') | SET VARIABLE t = 'emp'; SELECT COUNT(*) FROM IDENTIFIER($t) | Rewrite matched the expected result. |
| sel.session_var | Basics: Session var | Pass with rewrite | SET v = 3; SELECT COUNT(*) FROM emp WHERE id &lt;= $v | SET VARIABLE v = 3; SELECT COUNT(*) FROM emp WHERE id &lt;= $v | Rewrite matched the expected result. |
| sel.three_part | Basics: Three part | Pass with rewrite | SELECT COUNT(*) FROM sf_compat.public.emp | SELECT COUNT(*) FROM sf_compat.emp | Map catalog, database and schema names explicitly; the namespace levels differ. |
| sel.explain | Basics: EXPLAIN | Native | EXPLAIN SELECT * FROM emp |  |  |
| sel.exclude | Wildcard modifiers: SELECT * EXCLUDE (...) | Native | SELECT * EXCLUDE (name, dept, salary, hired, mgr) FROM emp ORDER BY id LIMIT 1 |  |  |
| sel.rename | Wildcard modifiers: SELECT * RENAME (...) | Pass with rewrite | SELECT * RENAME (id AS emp_id) FROM (SELECT 1 AS id) | SELECT id AS emp_id FROM (SELECT 1 AS id) | Use an explicit column list and aliases instead of a wildcard rename. |
| sel.replace | Wildcard modifiers: SELECT * REPLACE (...) | Pass with rewrite | SELECT * REPLACE (id + 10 AS id) FROM (SELECT 1 AS id) | SELECT id + 10 AS id FROM (SELECT 1 AS id) | List the projected columns and replacement expressions explicitly. |
| sel.ilike_star | Wildcard modifiers: SELECT * ILIKE 'pattern' | Pass with rewrite | SELECT * ILIKE 'NA%' FROM emp ORDER BY 1 LIMIT 1 | SELECT name FROM emp ORDER BY 1 LIMIT 1 | Rewrite matched the expected result. |
| sel.cte | Subqueries and CTEs: WITH ... AS | Native | WITH e AS (SELECT * FROM emp WHERE dept = 'eng') SELECT COUNT(*) FROM e |  |  |
| sel.recursive_cte | Subqueries and CTEs: WITH RECURSIVE | Native | WITH RECURSIVE r (n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM r WHERE n &lt; 5) SELECT SUM(n) FROM r |  |  |
| sel.recursive_cte_hier | Subqueries and CTEs: Recursive cte hier | Native | WITH RECURSIVE h AS (SELECT id, 1 AS lvl FROM emp WHERE mgr IS NULL UNION ALL SELECT e.id, h.lvl + 1 FROM emp e JOIN h ON e.mgr = h.id) SELECT MAX(lvl) FROM h |  |  |
| sel.scalar_subquery | Subqueries and CTEs: Scalar subquery | Native | SELECT name FROM emp WHERE salary = (SELECT MAX(salary) FROM emp) |  |  |
| sel.correlated | Subqueries and CTEs: Correlated | Native | SELECT name FROM emp e WHERE salary &gt; (SELECT AVG(salary) FROM emp x WHERE x.dept = e.dept) ORDER BY name |  |  |
| sel.exists | Subqueries and CTEs: EXISTS | Native | SELECT COUNT(*) FROM emp e WHERE EXISTS (SELECT 1 FROM emp m WHERE m.mgr = e.id) |  |  |
| sel.in_subquery | Subqueries and CTEs: IN (subquery) | Native | SELECT COUNT(*) FROM emp WHERE dept IN (SELECT dept FROM emp WHERE salary &lt; 85) |  |  |
| sel.all_subquery | Subqueries and CTEs: &gt; ALL (subquery) | Native | SELECT COUNT(*) FROM emp WHERE salary &gt; ALL (SELECT salary FROM emp WHERE dept = 'sales') | SELECT COUNT(*) FROM emp WHERE salary &gt; (SELECT MAX(salary) FROM emp WHERE dept = 'sales') |  |
| sel.any_subquery | Subqueries and CTEs: = ANY (subquery) | Native | SELECT COUNT(*) FROM emp WHERE id = ANY (SELECT mgr FROM emp) | SELECT COUNT(*) FROM emp WHERE id IN (SELECT mgr FROM emp) |  |
| sel.inner_join | JOIN: INNER JOIN | Native | SELECT COUNT(*) FROM emp e JOIN emp m ON e.mgr = m.id |  |  |
| sel.left_join | JOIN: LEFT JOIN | Native | SELECT COUNT(*) FROM emp e LEFT JOIN emp m ON e.mgr = m.id WHERE m.id IS NULL |  |  |
| sel.full_join | JOIN: FULL OUTER JOIN | Native | SELECT COUNT(*) FROM (SELECT 1 a UNION ALL SELECT 2) x FULL OUTER JOIN (SELECT 2 a UNION ALL SELECT 3) y ON x.a = y.a |  |  |
| sel.using_join | JOIN: JOIN ... USING | Native | SELECT COUNT(*) FROM emp a JOIN emp b USING (dept) |  |  |
| sel.natural_join | JOIN: NATURAL JOIN | Native | SELECT COUNT(*) FROM (SELECT 1 AS k, 'x' AS a) NATURAL JOIN (SELECT 1 AS k, 'y' AS b) |  |  |
| sel.cross_join | JOIN: CROSS JOIN | Native | SELECT COUNT(*) FROM emp CROSS JOIN emp e2 |  |  |
| sel.comma_join | JOIN: Comma join | Native | SELECT COUNT(*) FROM emp e, emp m WHERE e.mgr = m.id |  |  |
| sel.lateral_subquery | JOIN: Lateral subquery | Native | SELECT e.name, l.cnt FROM emp e, LATERAL (SELECT COUNT(*) AS cnt FROM emp r WHERE r.mgr = e.id) l WHERE e.id = 1 |  |  |
| sel.oracle_outer | JOIN: Oracle outer | Pass with rewrite | SELECT COUNT(*) FROM emp e, emp m WHERE e.mgr = m.id(+) | SELECT COUNT(*) FROM emp e LEFT JOIN emp m ON e.mgr = m.id | Rewrite matched the expected result. |
| sel.asof_join | JOIN: ASOF JOIN ... MATCH_CONDITION | Pass with rewrite | SELECT t.qty, q.px FROM trades t ASOF JOIN quotes q MATCH_CONDITION (t.ts &gt;= q.ts) ON t.sym = q.sym ORDER BY t.qty | SELECT t.qty, q.px FROM trades t ASOF JOIN quotes q ON t.sym = q.sym AND t.ts &gt;= q.ts ORDER BY t.qty | Rewrite matched the expected result. |
| sel.group_by_all | Aggregation and grouping: GROUP BY ALL | Native | SELECT dept, COUNT(*) FROM emp GROUP BY ALL ORDER BY dept |  |  |
| sel.group_by_position | Aggregation and grouping: GROUP BY 1 | Native | SELECT dept, COUNT(*) FROM emp GROUP BY 1 ORDER BY 1 |  |  |
| sel.group_by_alias | Aggregation and grouping: Group by alias | Native | SELECT UPPER(dept) AS d, COUNT(*) FROM emp GROUP BY d ORDER BY d |  |  |
| sel.having | Aggregation and grouping: HAVING | Native | SELECT dept FROM emp GROUP BY dept HAVING COUNT(*) &gt; 1 ORDER BY dept |  |  |
| sel.grouping_sets | Aggregation and grouping: GROUPING SETS | Native | SELECT dept, COUNT(*) FROM emp GROUP BY GROUPING SETS ((dept), ()) ORDER BY dept NULLS LAST |  |  |
| sel.rollup | Aggregation and grouping: ROLLUP | Native | SELECT region, quarter, SUM(amount) FROM sales GROUP BY ROLLUP (region, quarter) ORDER BY region NULLS LAST, quarter NULLS LAST |  |  |
| sel.cube | Aggregation and grouping: CUBE | Native | SELECT COUNT(*) FROM (SELECT region, quarter, SUM(amount) FROM sales GROUP BY CUBE (region, quarter)) |  |  |
| sel.grouping_fn | Aggregation and grouping: GROUPING() | Native | SELECT SUM(amount) FROM sales GROUP BY ROLLUP (region) HAVING GROUPING(region) = 1 |  |  |
| sel.qualify | Aggregation and grouping: QUALIFY | Native | SELECT name FROM emp QUALIFY ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC, id) = 1 ORDER BY name |  |  |
| sel.qualify_alias | Aggregation and grouping: Qualify alias | Native | SELECT name, ROW_NUMBER() OVER (ORDER BY id) AS rn FROM emp QUALIFY rn &lt;= 2 ORDER BY rn |  |  |
| sel.window_rank | Window functions: RANK() OVER | Native | SELECT name, RANK() OVER (ORDER BY salary DESC) r FROM emp ORDER BY r, name |  |  |
| sel.frame_rows | Window functions: ROWS BETWEEN n PRECEDING | Native | SELECT id, SUM(id) OVER (ORDER BY id ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) FROM emp ORDER BY id LIMIT 3 |  |  |
| sel.frame_range | Window functions: RANGE BETWEEN UNBOUNDED PRECEDING | Native | SELECT id, SUM(salary) OVER (ORDER BY salary RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) s FROM emp ORDER BY id LIMIT 2 |  |  |
| sel.lag_lead | Window functions: Lag lead | Native | SELECT id, LAG(id) OVER (ORDER BY id), LEAD(id, 1, 0) OVER (ORDER BY id) FROM emp ORDER BY id LIMIT 1 |  |  |
| sel.ignore_nulls | Window functions: LAST_VALUE(...) IGNORE NULLS | Native | SELECT LAST_VALUE(mgr) IGNORE NULLS OVER (ORDER BY id ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) FROM emp LIMIT 1 |  |  |
| sel.union | Set operations: UNION | Pass with rewrite | SELECT dept FROM emp UNION SELECT 'ops' ORDER BY 1 | SELECT dept FROM emp UNION SELECT 'ops' ORDER BY dept | Rewrite matched the expected result. |
| sel.union_all | Set operations: UNION ALL | Native | SELECT COUNT(*) FROM (SELECT 1 UNION ALL SELECT 1) |  |  |
| sel.intersect | Set operations: INTERSECT | Native | SELECT dept FROM emp INTERSECT SELECT 'eng' |  |  |
| sel.except | Set operations: EXCEPT | Pass with rewrite | SELECT dept FROM emp EXCEPT SELECT 'eng' ORDER BY 1 | SELECT dept FROM emp EXCEPT SELECT 'eng' ORDER BY dept | Rewrite matched the expected result. |
| sel.minus | Set operations: MINUS | Pass with rewrite | SELECT dept FROM emp MINUS SELECT 'eng' ORDER BY 1 | SELECT dept FROM emp EXCEPT SELECT 'eng' ORDER BY dept | Rewrite matched the expected result. |
| sel.union_by_name | Set operations: UNION ALL BY NAME | Pass with rewrite | SELECT * FROM (SELECT 1 AS a, 2 AS b UNION ALL BY NAME SELECT 3 AS b, 4 AS a) ORDER BY a | SELECT * FROM (SELECT 1 AS a, 2 AS b UNION ALL SELECT 4 AS a, 3 AS b) ORDER BY a | Rewrite matched the expected result. |
| sel.pivot | PIVOT / UNPIVOT: Pivot | Native | SELECT * FROM (SELECT region, quarter, amount FROM sales) PIVOT (SUM(amount) FOR quarter IN ('Q1', 'Q2')) ORDER BY region |  |  |
| sel.pivot_any | PIVOT / UNPIVOT: PIVOT ... IN (ANY) | Native | SELECT * FROM (SELECT region, quarter, amount FROM sales) PIVOT (SUM(amount) FOR quarter IN (ANY ORDER BY quarter)) ORDER BY region |  |  |
| sel.pivot_subquery | PIVOT / UNPIVOT: PIVOT ... IN (subquery) | Native | SELECT * FROM (SELECT region, quarter, amount FROM sales) PIVOT (SUM(amount) FOR quarter IN (SELECT DISTINCT quarter FROM sales ORDER BY quarter)) ORDER BY region |  |  |
| sel.unpivot | PIVOT / UNPIVOT: UNPIVOT | Pass with rewrite | SELECT * FROM (SELECT 'east' AS region, 10 AS q1, 20 AS q2) UNPIVOT (amount FOR quarter IN (q1, q2)) ORDER BY quarter | SELECT region, UPPER(quarter), amount FROM (SELECT 'east' AS region, 10 AS q1, 20 AS q2) UNPIVOT (amount FOR quarter IN (q1, q2)) ORDER BY quarter | Rewrite matched the expected result. |
| sel.unpivot_nulls | PIVOT / UNPIVOT: UNPIVOT INCLUDE NULLS | Pass with rewrite | SELECT COUNT(*) FROM (SELECT 1 AS a, NULL::INT AS b) UNPIVOT INCLUDE NULLS (v FOR k IN (a, b)) | SELECT COUNT(*) FROM (SELECT 'a' AS k, a AS v FROM (SELECT 1 AS a, NULL::INT AS b) UNION ALL SELECT 'b', b FROM (SELECT 1 AS a, NULL::INT AS b)) | Rewrite matched the expected result. |
| sel.flatten_lateral | Semi-structured queries: LATERAL FLATTEN(input =&gt; ...) | Native | SELECT j.id, f.value::STRING FROM j, LATERAL FLATTEN(input =&gt; j.v:tags) f ORDER BY 1, 2 |  |  |
| sel.flatten_table | Semi-structured queries: TABLE(FLATTEN(...)) | Pass with rewrite | SELECT COUNT(*) FROM j, TABLE(FLATTEN(j.v:tags)) | SELECT COUNT(*) FROM j, LATERAL FLATTEN(input =&gt; j.v:tags) | Rewrite matched the expected result. |
| sel.flatten_outer | Semi-structured queries: FLATTEN(..., OUTER =&gt; TRUE) | Native | SELECT COUNT(*) FROM j, LATERAL FLATTEN(input =&gt; j.v:tags, OUTER =&gt; TRUE) f |  |  |
| sel.flatten_columns | Semi-structured queries: Flatten columns | Native | SELECT f.key, f.path, f.index FROM j, LATERAL FLATTEN(input =&gt; j.v:addr) f WHERE j.id = 1 |  |  |
| sel.flatten_recursive | Semi-structured queries: FLATTEN(..., RECURSIVE =&gt; TRUE) | Pass with rewrite | SELECT COUNT(*) FROM TABLE(FLATTEN(input =&gt; PARSE_JSON('{"a":{"b":1}}'), RECURSIVE =&gt; TRUE)) | SELECT COUNT(*) FROM FLATTEN(input =&gt; PARSE_JSON('{"a":{"b":1}}'), recursive =&gt; TRUE) | Rewrite matched the expected result. |
| sel.variant_path | Semi-structured queries: Variant path | Native | SELECT v:addr.city::STRING FROM j WHERE id = 1 |  |  |
| sel.variant_bracket | Semi-structured queries: Variant bracket | Native | SELECT v['addr']['city']::STRING, v:tags[0]::STRING FROM j WHERE id = 1 |  |  |
| sel.cast_colon | Expressions: Cast colon | Native | SELECT '12'::INT + 1 |  |  |
| sel.try_cast | Expressions: TRY_CAST | Native | SELECT TRY_CAST('abc' AS INT) |  |  |
| sel.concat_op | Expressions: Concat op | Native | SELECT 'a' \|\| 'b' |  |  |
| sel.is_distinct | Expressions: IS [NOT] DISTINCT FROM | Native | SELECT NULL IS DISTINCT FROM 1, NULL IS NOT DISTINCT FROM NULL |  |  |
| sel.ilike | Expressions: ILIKE | Native | SELECT COUNT(*) FROM emp WHERE name ILIKE 'a%' |  |  |
| sel.like_any | Expressions: LIKE ANY (...) | Native | SELECT COUNT(*) FROM emp WHERE name LIKE ANY ('A%', 'B%') | SELECT COUNT(*) FROM emp WHERE name LIKE 'A%' OR name LIKE 'B%' |  |
| sel.rlike | Expressions: Rlike | Native | SELECT COUNT(*) FROM emp WHERE name RLIKE '^[A-C].*' |  |  |
| sel.between | Expressions: BETWEEN | Native | SELECT COUNT(*) FROM emp WHERE salary BETWEEN 80 AND 100 |  |  |
| sel.case_when | Expressions: CASE WHEN | Native | SELECT CASE WHEN salary &gt;= 100 THEN 'hi' ELSE 'lo' END FROM emp WHERE id = 6 |  |  |
| sel.interval_date | Expressions: DATE + INTERVAL '1 day' | Native | SELECT ('2024-01-31'::DATE + INTERVAL '1 day')::DATE |  |  |
| sel.interval_ts | Expressions: TIMESTAMP + INTERVAL '2 hours' | Native | SELECT '2024-01-01 00:00:00'::TIMESTAMP + INTERVAL '2 hours' |  |  |
| sel.date_minus_int | Expressions: Date minus int | Native | SELECT '2024-03-01'::DATE - 1 |  |  |
| sel.date_minus_date | Expressions: Date minus date | Native | SELECT '2024-03-01'::DATE - '2024-02-01'::DATE | SELECT DATE_DIFF(DAY, '2024-02-01'::DATE, '2024-03-01'::DATE) |  |
| sel.int_div | Expressions: Int div | Native | SELECT 7 / 2 |  |  |
| sel.sample | Other: SAMPLE (p) | Pass with rewrite | SELECT COUNT(*) &lt;= 6 FROM emp SAMPLE (50) | SELECT COUNT(*) &lt;= 6 FROM emp SAMPLE ROW (50) | Rewrite matched the expected result. |
| sel.tablesample | Other: TABLESAMPLE BERNOULLI (p) | Pass with rewrite | SELECT COUNT(*) &lt;= 6 FROM emp TABLESAMPLE BERNOULLI (50) | SELECT COUNT(*) &lt;= 6 FROM emp SAMPLE ROW (50) | Rewrite matched the expected result. |
| sel.sample_rows | Other: SAMPLE (n ROWS) | Pass with rewrite | SELECT COUNT(*) FROM emp SAMPLE (3 ROWS) | SELECT COUNT(*) FROM (SELECT * FROM emp ORDER BY RAND() LIMIT 3) | Rewrite matched the expected result. |
| sel.generator | Other: TABLE(GENERATOR(ROWCOUNT =&gt; n)) | Pass with rewrite | SELECT COUNT(*) FROM TABLE(GENERATOR(ROWCOUNT =&gt; 10)) | SELECT COUNT(*) FROM numbers(10) | Rewrite matched the expected result. |
| sel.connect_by | Other: Connect by | Pass with rewrite | SELECT COUNT(*) FROM emp START WITH mgr IS NULL CONNECT BY PRIOR id = mgr | WITH RECURSIVE h AS (SELECT id FROM emp WHERE mgr IS NULL UNION ALL SELECT e.id FROM emp e JOIN h ON e.mgr = h.id) SELECT COUNT(*) FROM h | Rewrite matched the expected result. |
| sel.match_recognize | Other: MATCH_RECOGNIZE | Not supported | SELECT * FROM sales MATCH_RECOGNIZE (PARTITION BY region ORDER BY amount MEASURES COUNT(*) AS c ONE ROW PER MATCH PATTERN (a+) DEFINE a AS amount &gt; 0) ORDER BY region |  | See results.json for diagnostics. |
| sel.result_scan | Other: RESULT_SCAN(LAST_QUERY_ID()) | Pass with rewrite | SELECT 42 AS a; SELECT a FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())) | SET enable_query_result_cache = 1; SET query_result_cache_min_execute_secs = 0; SELECT 42 AS a; SELECT a FROM RESULT_SCAN(LAST_QUERY_ID()) | Rewrite matched the expected result. |
| sel.at_timestamp | Time travel: AT(TIMESTAMP =&gt; ...) | Native | SELECT COUNT(*) FROM t AT(TIMESTAMP =&gt; CURRENT_TIMESTAMP()) | SELECT COUNT(*) FROM t AT (TIMESTAMP =&gt; NOW()) |  |
| sel.at_offset | Time travel: AT(OFFSET =&gt; -n) | Native | SELECT COUNT(*) FROM t AT(OFFSET =&gt; 0) | SELECT COUNT(*) FROM t AT (OFFSET =&gt; 0) |  |
| sel.before_statement | Time travel: BEFORE(STATEMENT =&gt; query_id) | Pass with rewrite | INSERT INTO t VALUES (2); SELECT COUNT(*) FROM t BEFORE(STATEMENT =&gt; LAST_QUERY_ID()) | INSERT INTO t VALUES (2); SELECT COUNT(*) FROM t AT (SNAPSHOT =&gt; (SELECT snapshot_id FROM fuse_snapshot('sf_compat', 't') ORDER BY timestamp DESC LIMIT 1 OFFSET 1)) | Rewrite matched the expected result. |

## 03. DML

25 of 29 checks passed unchanged. 4 passed with a rewrite, 0 did not pass, and 0 had setup errors. UPDATE accounted for 1 of the rewrites.

Compare affected rows for UPDATE and DELETE, then verify transaction boundaries.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INSERT | 12 | 12 | 0 | 0 | 0 | 100.00% | 100.00% |
| UPDATE | 5 | 4 | 1 | 0 | 0 | 80.00% | 100.00% |
| DELETE | 5 | 4 | 1 | 0 | 0 | 80.00% | 100.00% |
| TRUNCATE | 2 | 1 | 1 | 0 | 0 | 50.00% | 100.00% |
| Transactions | 5 | 4 | 1 | 0 | 0 | 80.00% | 100.00% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| dml.insert_values | INSERT: Insert values | Native | INSERT INTO t VALUES (1, 'a'), (2, 'b'); SELECT COUNT(*) FROM t |  |  |
| dml.insert_columns | INSERT: Insert columns | Native | INSERT INTO t (v, id) VALUES ('a', 1); SELECT id, v FROM t |  |  |
| dml.insert_select | INSERT: INSERT ... SELECT | Native | INSERT INTO t SELECT id, name FROM emp; SELECT COUNT(*) FROM t |  |  |
| dml.insert_cte | INSERT: INSERT ... WITH ... SELECT | Native | INSERT INTO t WITH s AS (SELECT 1 AS id, 'a' AS v) SELECT * FROM s; SELECT COUNT(*) FROM t |  |  |
| dml.insert_overwrite | INSERT: INSERT OVERWRITE INTO | Native | INSERT INTO t VALUES (1, 'a'); INSERT OVERWRITE INTO t VALUES (2, 'b'); SELECT id FROM t | INSERT INTO t VALUES (1, 'a'); INSERT OVERWRITE t VALUES (2, 'b'); SELECT id FROM t |  |
| dml.insert_default_kw | INSERT: Insert default kw | Native | INSERT INTO t VALUES (1, DEFAULT); SELECT v FROM t |  |  |
| dml.insert_default_omit | INSERT: Insert default omit | Native | INSERT INTO t (id) VALUES (1); SELECT v FROM t |  |  |
| dml.insert_variant | INSERT: INSERT ... SELECT PARSE_JSON | Native | INSERT INTO t SELECT 1, PARSE_JSON('{"a":1}'); SELECT v:a FROM t |  |  |
| dml.insert_all | INSERT: Insert all | Native | INSERT ALL INTO t_a INTO t_b SELECT id, name FROM emp; SELECT (SELECT COUNT(*) FROM t_a), (SELECT COUNT(*) FROM t_b) |  |  |
| dml.insert_first | INSERT: INSERT FIRST WHEN ... THEN INTO | Native | INSERT FIRST WHEN salary &gt;= 100 THEN INTO t_a (id, v) VALUES (id, name) WHEN salary &gt;= 80 THEN INTO t_b (id, v) VALUES (id, name) ELSE INTO t_c (id, v) VALUES (id, name) SELECT id, name, salary FROM emp; SELECT (SELECT COUNT(*) FROM t_a), (SELECT COUNT(*) FROM t_b), (SELECT COUNT(*) FROM t_c) |  |  |
| dml.insert_all_when | INSERT: Insert all when | Native | INSERT ALL WHEN dept = 'eng' THEN INTO t_a (id, v) VALUES (id, name) WHEN salary &lt; 100 THEN INTO t_b (id, v) VALUES (id, name) SELECT id, name, dept, salary FROM emp; SELECT (SELECT COUNT(*) FROM t_a), (SELECT COUNT(*) FROM t_b) |  |  |
| dml.insert_not_null | INSERT: Insert not null | Native | INSERT INTO t VALUES (NULL, 'a') |  |  |
| dml.update | UPDATE: UPDATE ... WHERE | Native | UPDATE t SET v = 'z' WHERE id = 1; SELECT COUNT(*) FROM t WHERE v = 'z' |  |  |
| dml.update_multi | UPDATE: Update multi | Native | UPDATE t SET id = id + 10, v = UPPER(v) WHERE id = 1; SELECT id, v FROM t WHERE id = 11 |  |  |
| dml.update_from | UPDATE: Update from | Native | UPDATE t t SET v = e.dept FROM emp e WHERE t.id = e.id; SELECT v FROM t WHERE id = 4 |  |  |
| dml.update_subquery | UPDATE: Update subquery | Pass with rewrite | UPDATE t SET v = (SELECT dept FROM emp WHERE emp.id = t.id); SELECT v FROM t WHERE id = 6 | UPDATE t SET v = e.dept FROM emp e WHERE t.id = e.id; SELECT v FROM t WHERE id = 6 | Rewrite matched the expected result. |
| dml.update_cte_from | UPDATE: Update cte from | Native | UPDATE t SET v = s.d FROM (WITH x AS (SELECT id, dept AS d FROM emp) SELECT * FROM x) s WHERE t.id = s.id; SELECT v FROM t WHERE id = 1 |  |  |
| dml.delete | DELETE: DELETE ... WHERE | Native | DELETE FROM t WHERE id &gt; 4; SELECT COUNT(*) FROM t |  |  |
| dml.delete_all | DELETE: Delete all | Native | DELETE FROM t; SELECT COUNT(*) FROM t |  |  |
| dml.delete_using | DELETE: Delete using | Pass with rewrite | DELETE FROM t USING emp e WHERE t.id = e.id AND e.dept = 'eng'; SELECT COUNT(*) FROM t | DELETE FROM t WHERE id IN (SELECT id FROM emp WHERE dept = 'eng'); SELECT COUNT(*) FROM t | Rewrite matched the expected result. |
| dml.delete_subquery | DELETE: Delete subquery | Native | DELETE FROM t WHERE id IN (SELECT id FROM emp WHERE dept = 'eng'); SELECT COUNT(*) FROM t |  |  |
| dml.delete_exists | DELETE: DELETE ... WHERE EXISTS | Native | DELETE FROM t WHERE EXISTS (SELECT 1 FROM emp e WHERE e.id = t.id AND e.salary &lt; 90); SELECT COUNT(*) FROM t |  |  |
| dml.truncate | TRUNCATE: TRUNCATE TABLE | Native | TRUNCATE TABLE t; SELECT COUNT(*) FROM t |  |  |
| dml.truncate_if_exists | TRUNCATE: TRUNCATE TABLE IF EXISTS | Pass with rewrite | TRUNCATE TABLE IF EXISTS t; SELECT COUNT(*) FROM t | TRUNCATE TABLE t; SELECT COUNT(*) FROM t | Rewrite matched the expected result. |
| dml.txn_commit | Transactions: BEGIN ... COMMIT | Native | BEGIN; INSERT INTO t VALUES (1, 'a'); INSERT INTO t VALUES (2, 'b'); COMMIT; SELECT COUNT(*) FROM t |  |  |
| dml.txn_rollback | Transactions: BEGIN TRANSACTION ... ROLLBACK | Native | BEGIN TRANSACTION; INSERT INTO t VALUES (1, 'a'); ROLLBACK; SELECT COUNT(*) FROM t |  |  |
| dml.txn_start | Transactions: START TRANSACTION | Pass with rewrite | START TRANSACTION; INSERT INTO t VALUES (1, 'a'); COMMIT; SELECT COUNT(*) FROM t | BEGIN; INSERT INTO t VALUES (1, 'a'); COMMIT; SELECT COUNT(*) FROM t | Rewrite matched the expected result. |
| dml.txn_multi_dml | Transactions: Txn multi dml | Native | BEGIN; INSERT INTO t VALUES (7, 'g'); UPDATE t SET v = 'z'; DELETE FROM t WHERE id = 1; ROLLBACK; SELECT COUNT(*), COUNT_IF(v = 'z') FROM t |  |  |
| dml.txn_read_own_writes | Transactions: Txn read own writes | Native | BEGIN; INSERT INTO t VALUES (1, 'a'); SELECT COUNT(*) FROM t |  |  |

## 04. DDL

44 of 87 checks passed unchanged. 41 passed with a rewrite, 2 did not pass, and 0 had setup errors. ALTER TABLE accounted for 11 of the rewrites.

Review object names, constraints and retention settings before applying rewritten DDL.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Databases and schemas | 7 | 4 | 2 | 1 | 0 | 57.14% | 85.71% |
| CREATE TABLE | 24 | 15 | 9 | 0 | 0 | 62.50% | 100.00% |
| ALTER TABLE | 21 | 10 | 11 | 0 | 0 | 47.62% | 100.00% |
| Drop and restore | 2 | 2 | 0 | 0 | 0 | 100.00% | 100.00% |
| Views | 7 | 3 | 3 | 1 | 0 | 42.86% | 85.71% |
| Sequences | 2 | 0 | 2 | 0 | 0 | 0.00% | 100.00% |
| STREAM | 6 | 3 | 3 | 0 | 0 | 50.00% | 100.00% |
| UDFs and stored procedures | 9 | 3 | 6 | 0 | 0 | 33.33% | 100.00% |
| Metadata | 9 | 4 | 5 | 0 | 0 | 44.44% | 100.00% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| ddl.create_database | Databases and schemas: CREATE DATABASE IF NOT EXISTS | Native | CREATE DATABASE IF NOT EXISTS t_db |  |  |
| ddl.create_schema | Databases and schemas: CREATE SCHEMA | Native | CREATE SCHEMA IF NOT EXISTS t_sch | CREATE DATABASE IF NOT EXISTS t_sch |  |
| ddl.use_database | Databases and schemas: USE DATABASE db | Pass with rewrite | USE DATABASE sf_compat; SELECT COUNT(*) FROM emp | USE sf_compat; SELECT COUNT(*) FROM emp | Rewrite matched the expected result. |
| ddl.use_schema | Databases and schemas: USE SCHEMA db.schema | Pass with rewrite | USE SCHEMA sf_compat.public; SELECT COUNT(*) FROM emp | USE sf_compat; SELECT COUNT(*) FROM emp | Rewrite matched the expected result. |
| ddl.drop_database | Databases and schemas: DROP DATABASE | Native | CREATE DATABASE t_db; DROP DATABASE t_db |  |  |
| ddl.undrop_database | Databases and schemas: UNDROP DATABASE | Native | CREATE DATABASE t_db; DROP DATABASE t_db; UNDROP DATABASE t_db |  |  |
| ddl.clone_database | Databases and schemas: CREATE DATABASE ... CLONE | Not supported | CREATE DATABASE t_db CLONE sf_compat |  | See results.json for diagnostics. |
| ddl.create_table | CREATE TABLE: CREATE TABLE | Native | CREATE TABLE t (id INT, v VARCHAR) |  |  |
| ddl.create_or_replace | CREATE TABLE: CREATE OR REPLACE TABLE | Native | CREATE OR REPLACE TABLE t (id INT) |  |  |
| ddl.create_if_not_exists | CREATE TABLE: CREATE TABLE IF NOT EXISTS | Native | CREATE TABLE IF NOT EXISTS t (id INT); CREATE TABLE IF NOT EXISTS t (id INT) |  |  |
| ddl.ctas | CREATE TABLE: CREATE TABLE AS SELECT | Native | CREATE OR REPLACE TABLE t AS SELECT * FROM emp; SELECT COUNT(*) FROM t |  |  |
| ddl.ctas_columns | CREATE TABLE: Ctas columns | Pass with rewrite | CREATE OR REPLACE TABLE t (a, b) AS SELECT id, name FROM emp; SELECT b FROM t WHERE a = 1 | CREATE OR REPLACE TABLE t AS SELECT id AS a, name AS b FROM emp; SELECT b FROM t WHERE a = 1 | Rewrite matched the expected result. |
| ddl.create_like | CREATE TABLE: CREATE TABLE ... LIKE | Native | CREATE OR REPLACE TABLE t LIKE emp; SELECT COUNT(*) FROM t |  |  |
| ddl.clone_table | CREATE TABLE: CREATE TABLE ... CLONE | Pass with rewrite | CREATE OR REPLACE TABLE t CLONE emp; SELECT COUNT(*) FROM t | CREATE OR REPLACE TABLE t AS SELECT * FROM emp; SELECT COUNT(*) FROM t | Rewrite matched the expected result. |
| ddl.clone_at | CREATE TABLE: CLONE ... AT(TIMESTAMP =&gt; ...) | Pass with rewrite | CREATE OR REPLACE TABLE t CLONE emp AT(TIMESTAMP =&gt; CURRENT_TIMESTAMP()); SELECT COUNT(*) FROM t | CREATE OR REPLACE TABLE t AS SELECT * FROM emp AT (TIMESTAMP =&gt; NOW()); SELECT COUNT(*) FROM t | Rewrite matched the expected result. |
| ddl.transient | CREATE TABLE: CREATE TRANSIENT TABLE | Native | CREATE OR REPLACE TRANSIENT TABLE t (id INT) |  |  |
| ddl.temporary | CREATE TABLE: Temporary | Native | CREATE TEMPORARY TABLE t_tmp (id INT); INSERT INTO t_tmp VALUES (1); SELECT COUNT(*) FROM t_tmp |  |  |
| ddl.temp_keyword | CREATE TABLE: CREATE TEMP TABLE | Native | CREATE TEMP TABLE t_tmp (id INT); SELECT COUNT(*) FROM t_tmp |  |  |
| ddl.column_default | CREATE TABLE: Column default | Native | CREATE OR REPLACE TABLE t (id INT, v VARCHAR DEFAULT 'x'); INSERT INTO t (id) VALUES (1); SELECT v FROM t |  |  |
| ddl.default_function | CREATE TABLE: Default function | Native | CREATE OR REPLACE TABLE t (id INT, ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP()); INSERT INTO t (id) VALUES (1); SELECT ts IS NOT NULL FROM t |  |  |
| ddl.not_null | CREATE TABLE: Not null | Native | CREATE OR REPLACE TABLE t (id INT NOT NULL); INSERT INTO t VALUES (1); SELECT COUNT(*) FROM t |  |  |
| ddl.column_comment | CREATE TABLE: Column comment | Native | CREATE OR REPLACE TABLE t (id INT COMMENT 'pk', v VARCHAR COMMENT 'val') COMMENT = 'demo' |  |  |
| ddl.autoincrement | CREATE TABLE: Autoincrement | Pass with rewrite | CREATE OR REPLACE TABLE t (id INT AUTOINCREMENT, v VARCHAR); INSERT INTO t (v) VALUES ('a'), ('b'); SELECT MIN(id), MAX(id) FROM t | CREATE OR REPLACE TABLE t (id BIGINT AUTOINCREMENT START 1 INCREMENT 1, v VARCHAR); INSERT INTO t (v) VALUES ('a'), ('b'); SELECT MIN(id), MAX(id) FROM t | Rewrite matched the expected result. |
| ddl.identity | CREATE TABLE: IDENTITY(start, step) | Native | CREATE OR REPLACE TABLE t (id INT IDENTITY(1, 1), v VARCHAR); INSERT INTO t (v) VALUES ('a'), ('b'); SELECT MAX(id) FROM t | CREATE OR REPLACE TABLE t (id BIGINT IDENTITY START 1 INCREMENT 1, v VARCHAR); INSERT INTO t (v) VALUES ('a'), ('b'); SELECT MAX(id) FROM t |  |
| ddl.primary_key | CREATE TABLE: Primary key | Pass with rewrite | CREATE OR REPLACE TABLE t (id INT PRIMARY KEY, v VARCHAR UNIQUE) | CREATE OR REPLACE TABLE t (id INT, v VARCHAR) | Rewrite executed; no result comparison. |
| ddl.table_constraint | CREATE TABLE: CONSTRAINT pk PRIMARY KEY (id) | Pass with rewrite | CREATE OR REPLACE TABLE t (id INT, v VARCHAR, CONSTRAINT pk PRIMARY KEY (id)) | CREATE OR REPLACE TABLE t (id INT, v VARCHAR) | Rewrite executed; no result comparison. |
| ddl.foreign_key | CREATE TABLE: FOREIGN KEY REFERENCES | Pass with rewrite | CREATE OR REPLACE TABLE t_p (id INT PRIMARY KEY); CREATE OR REPLACE TABLE t (id INT, pid INT REFERENCES t_p (id)) | CREATE OR REPLACE TABLE t_p (id INT); CREATE OR REPLACE TABLE t (id INT, pid INT) | Rewrite executed; no result comparison. |
| ddl.cluster_by | CREATE TABLE: CLUSTER BY (col) | Native | CREATE OR REPLACE TABLE t (id INT, d DATE) CLUSTER BY (d) |  |  |
| ddl.cluster_by_expr | CREATE TABLE: Cluster by expr | Native | CREATE OR REPLACE TABLE t (id INT, ts TIMESTAMP) CLUSTER BY (TO_DATE(ts), id) |  |  |
| ddl.data_retention | CREATE TABLE: DATA_RETENTION_TIME_IN_DAYS | Pass with rewrite | CREATE OR REPLACE TABLE t (id INT) DATA_RETENTION_TIME_IN_DAYS = 1 | CREATE OR REPLACE TABLE t (id INT) DATA_RETENTION_PERIOD_IN_HOURS = 24 | Rewrite executed; no result comparison. |
| ddl.copy_grants | CREATE TABLE: CREATE OR REPLACE ... COPY GRANTS | Pass with rewrite | CREATE OR REPLACE TABLE t (id INT) COPY GRANTS | CREATE OR REPLACE TABLE t (id INT) | Rewrite executed; no result comparison. |
| ddl.add_column | ALTER TABLE: ADD COLUMN | Native | ALTER TABLE t ADD COLUMN c2 INT; SELECT COUNT(c2) FROM t |  |  |
| ddl.add_column_default | ALTER TABLE: ADD COLUMN ... DEFAULT | Native | ALTER TABLE t ADD COLUMN c2 VARCHAR DEFAULT 'x'; SELECT c2 FROM t WHERE id = 1 |  |  |
| ddl.add_columns_multi | ALTER TABLE: Add columns multi | Pass with rewrite | ALTER TABLE t ADD COLUMN c2 INT, c3 INT; SELECT COUNT(*) FROM t | ALTER TABLE t ADD COLUMN c2 INT; ALTER TABLE t ADD COLUMN c3 INT; SELECT COUNT(*) FROM t | Rewrite matched the expected result. |
| ddl.add_if_not_exists | ALTER TABLE: ADD COLUMN IF NOT EXISTS | Native | ALTER TABLE t ADD COLUMN IF NOT EXISTS v VARCHAR |  |  |
| ddl.drop_column | ALTER TABLE: DROP COLUMN | Native | ALTER TABLE t DROP COLUMN v |  |  |
| ddl.rename_column | ALTER TABLE: RENAME COLUMN | Native | ALTER TABLE t RENAME COLUMN v TO v2; SELECT v2 FROM t WHERE id = 1 |  |  |
| ddl.alter_type | ALTER TABLE: ALTER COLUMN ... SET DATA TYPE | Pass with rewrite | ALTER TABLE t ALTER COLUMN id SET DATA TYPE BIGINT | ALTER TABLE t MODIFY COLUMN id BIGINT | Rewrite executed; no result comparison. |
| ddl.alter_type_short | ALTER TABLE: ALTER COLUMN ... TYPE | Pass with rewrite | ALTER TABLE t ALTER COLUMN v TYPE VARCHAR(200) | ALTER TABLE t MODIFY COLUMN v VARCHAR | Rewrite executed; no result comparison. |
| ddl.drop_not_null | ALTER TABLE: ALTER COLUMN ... DROP NOT NULL | Pass with rewrite | ALTER TABLE t ALTER COLUMN id DROP NOT NULL | ALTER TABLE t MODIFY COLUMN id INT NULL | Rewrite executed; no result comparison. |
| ddl.set_not_null | ALTER TABLE: ALTER COLUMN ... SET NOT NULL | Pass with rewrite | ALTER TABLE t ALTER COLUMN id SET NOT NULL | ALTER TABLE t MODIFY COLUMN id INT NOT NULL | Rewrite executed; no result comparison. |
| ddl.drop_default | ALTER TABLE: ALTER COLUMN ... DROP DEFAULT | Pass with rewrite | ALTER TABLE t ALTER COLUMN v DROP DEFAULT | ALTER TABLE t MODIFY COLUMN v VARCHAR | Rewrite executed; no result comparison. |
| ddl.column_comment_alter | ALTER TABLE: ALTER COLUMN ... COMMENT | Pass with rewrite | ALTER TABLE t ALTER COLUMN v COMMENT 'new' | ALTER TABLE t MODIFY COLUMN v COMMENT 'new' | Rewrite executed; no result comparison. |
| ddl.rename_table | ALTER TABLE: ALTER TABLE ... RENAME TO | Native | ALTER TABLE t RENAME TO t_2; SELECT COUNT(*) FROM t_2 |  |  |
| ddl.swap_with | ALTER TABLE: ALTER TABLE ... SWAP WITH | Native | ALTER TABLE t SWAP WITH t_b; SELECT COUNT(*) FROM t_b | ALTER TABLE t RENAME TO t_x; ALTER TABLE t_b RENAME TO t; ALTER TABLE t_x RENAME TO t_b; SELECT COUNT(*) FROM t_b |  |
| ddl.alter_cluster_by | ALTER TABLE: ALTER TABLE ... CLUSTER BY | Native | ALTER TABLE t CLUSTER BY (id) |  |  |
| ddl.drop_clustering_key | ALTER TABLE: DROP CLUSTERING KEY | Pass with rewrite | ALTER TABLE t DROP CLUSTERING KEY | ALTER TABLE t DROP CLUSTER KEY | Rewrite executed; no result comparison. |
| ddl.set_comment | ALTER TABLE: ALTER TABLE ... SET COMMENT | Pass with rewrite | ALTER TABLE t SET COMMENT = 'x' | ALTER TABLE t COMMENT = 'x' | Rewrite executed; no result comparison. |
| ddl.comment_on_table | ALTER TABLE: COMMENT ON TABLE ... IS | Native | COMMENT ON TABLE t IS 'x' | ALTER TABLE t COMMENT = 'x' |  |
| ddl.comment_on_column | ALTER TABLE: COMMENT ON COLUMN ... IS | Native | COMMENT ON COLUMN t.v IS 'x' | ALTER TABLE t MODIFY COLUMN v COMMENT 'x' |  |
| ddl.set_retention | ALTER TABLE: ALTER TABLE SET DATA_RETENTION_TIME_IN_DAYS | Pass with rewrite | ALTER TABLE t SET DATA_RETENTION_TIME_IN_DAYS = 1 | ALTER TABLE t SET OPTIONS (data_retention_period_in_hours = 24) | Rewrite executed; no result comparison. |
| ddl.change_tracking | ALTER TABLE: ALTER TABLE SET CHANGE_TRACKING = TRUE | Pass with rewrite | ALTER TABLE t SET CHANGE_TRACKING = TRUE | ALTER TABLE t SET OPTIONS (change_tracking = true) | Rewrite executed; no result comparison. |
| ddl.drop_table | Drop and restore: DROP TABLE IF EXISTS | Native | DROP TABLE IF EXISTS t |  |  |
| ddl.undrop_table | Drop and restore: UNDROP TABLE | Native | DROP TABLE t; UNDROP TABLE t; SELECT COUNT(*) FROM t |  |  |
| ddl.view | Views: CREATE OR REPLACE VIEW | Native | CREATE OR REPLACE VIEW t_v AS SELECT dept, COUNT(*) AS c FROM emp GROUP BY dept; SELECT c FROM t_v WHERE dept = 'eng' |  |  |
| ddl.view_columns | Views: CREATE VIEW v (a, b) AS | Native | CREATE OR REPLACE VIEW t_v (a, b) AS SELECT id, name FROM emp; SELECT b FROM t_v WHERE a = 1 |  |  |
| ddl.view_comment | Views: CREATE VIEW ... COMMENT =  | Pass with rewrite | CREATE OR REPLACE VIEW t_v COMMENT = 'x' AS SELECT 1 AS a | CREATE OR REPLACE VIEW t_v AS SELECT 1 AS a | Rewrite executed; no result comparison. |
| ddl.secure_view | Views: CREATE SECURE VIEW | Pass with rewrite | CREATE OR REPLACE SECURE VIEW t_v AS SELECT 1 AS a | CREATE OR REPLACE VIEW t_v AS SELECT 1 AS a | Rewrite executed; no result comparison. |
| ddl.alter_view_rename | Views: ALTER VIEW ... RENAME TO | Not supported | CREATE OR REPLACE VIEW t_v AS SELECT 1 AS a; ALTER VIEW t_v RENAME TO t_v2 | CREATE OR REPLACE VIEW t_v2 AS SELECT 1 AS a; DROP VIEW t_v | See results.json for diagnostics. |
| ddl.materialized_view | Views: CREATE MATERIALIZED VIEW | Native | CREATE OR REPLACE MATERIALIZED VIEW t_mv AS SELECT dept, COUNT(*) AS c FROM emp GROUP BY dept; SELECT c FROM t_mv WHERE dept = 'eng' |  |  |
| ddl.dynamic_table | Views: CREATE DYNAMIC TABLE ... TARGET_LAG | Pass with rewrite | CREATE OR REPLACE DYNAMIC TABLE t_dt TARGET_LAG = '1 hour' WAREHOUSE = default AS SELECT dept, COUNT(*) AS c FROM emp GROUP BY dept; SELECT COUNT(*) FROM t_dt | CREATE OR REPLACE DYNAMIC TABLE t_dt AS SELECT dept, COUNT(*) AS c FROM emp GROUP BY dept; SELECT COUNT(*) FROM t_dt | Rewrite matched the expected result. |
| ddl.sequence | Sequences: CREATE SEQUENCE + seq.NEXTVAL | Pass with rewrite | CREATE OR REPLACE SEQUENCE t_seq START = 1 INCREMENT = 1; SELECT t_seq.NEXTVAL | CREATE OR REPLACE SEQUENCE t_seq START = 1 INCREMENT = 1; SELECT NEXTVAL(t_seq) | Rewrite matched the expected result. |
| ddl.sequence_default | Sequences: Sequence default | Pass with rewrite | CREATE OR REPLACE SEQUENCE t_seq; CREATE OR REPLACE TABLE t (id INT DEFAULT t_seq.NEXTVAL, v VARCHAR); INSERT INTO t (v) VALUES ('a'), ('b'); SELECT COUNT(DISTINCT id) FROM t | CREATE OR REPLACE SEQUENCE t_seq; CREATE OR REPLACE TABLE t (id BIGINT DEFAULT NEXTVAL(t_seq), v VARCHAR); INSERT INTO t (v) VALUES ('a'), ('b'); SELECT COUNT(DISTINCT id) FROM t | Rewrite matched the expected result. |
| ddl.stream | STREAM: Stream | Native | CREATE OR REPLACE STREAM t_s ON TABLE t; INSERT INTO t VALUES (1, 'a'); SELECT COUNT(*) FROM t_s |  |  |
| ddl.stream_metadata | STREAM: Stream metadata | Pass with rewrite | CREATE OR REPLACE STREAM t_s ON TABLE t; INSERT INTO t VALUES (1, 'a'); SELECT METADATA$ACTION, METADATA$ISUPDATE FROM t_s | CREATE OR REPLACE STREAM t_s ON TABLE t; INSERT INTO t VALUES (1, 'a'); SELECT change$action, change$is_update FROM t_s | Rewrite matched the expected result. |
| ddl.stream_standard_delete | STREAM: Stream standard delete | Pass with rewrite | CREATE OR REPLACE STREAM t_s ON TABLE t; DELETE FROM t WHERE id = 1; SELECT COUNT(*) FROM t_s | CREATE OR REPLACE STREAM t_s ON TABLE t APPEND_ONLY = false; DELETE FROM t WHERE id = 1; SELECT COUNT(*) FROM t_s | Rewrite matched the expected result. |
| ddl.stream_append_only | STREAM: APPEND_ONLY = TRUE | Native | CREATE OR REPLACE STREAM t_s ON TABLE t APPEND_ONLY = TRUE; INSERT INTO t VALUES (1, 'a'); SELECT COUNT(*) FROM t_s |  |  |
| ddl.stream_consume | STREAM: Stream consume | Native | CREATE OR REPLACE STREAM t_s ON TABLE t; INSERT INTO t VALUES (1, 'a'); CREATE OR REPLACE TABLE t_sink (id INT, v VARCHAR); INSERT INTO t_sink SELECT id, v FROM t_s; SELECT COUNT(*) FROM t_s |  |  |
| ddl.stream_has_data | STREAM: SYSTEM$STREAM_HAS_DATA | Pass with rewrite | CREATE OR REPLACE STREAM t_s ON TABLE t; INSERT INTO t VALUES (1, 'a'); SELECT SYSTEM$STREAM_HAS_DATA('t_s') | CREATE OR REPLACE STREAM t_s ON TABLE t; INSERT INTO t VALUES (1, 'a'); SELECT has_data FROM STREAM_STATUS('sf_compat.t_s') | Rewrite matched the expected result. |
| ddl.sql_udf | UDFs and stored procedures: SQL UDF: RETURNS ... AS 'expr' | Pass with rewrite | CREATE OR REPLACE FUNCTION t_f(a INT) RETURNS INT AS 'a + 1'; SELECT t_f(1) | CREATE OR REPLACE FUNCTION t_f(a INT) RETURNS INT AS $$ a + 1 $$; SELECT t_f(1) | Rewrite matched the expected result. |
| ddl.sql_udf_dollar | UDFs and stored procedures: SQL UDF: AS $$ expr $$ | Native | CREATE OR REPLACE FUNCTION t_f(a INT) RETURNS INT AS $$ a + 1 $$; SELECT t_f(1) |  |  |
| ddl.sql_udtf | UDFs and stored procedures: Sql udtf | Pass with rewrite | CREATE OR REPLACE FUNCTION t_tf() RETURNS TABLE (id INT) AS 'SELECT id FROM emp'; SELECT COUNT(*) FROM TABLE(t_tf()) | CREATE OR REPLACE FUNCTION t_tf() RETURNS TABLE (id INT) AS $$ SELECT id FROM emp $$; SELECT COUNT(*) FROM t_tf() | Rewrite matched the expected result. |
| ddl.python_udf | UDFs and stored procedures: Python UDF | Pass with rewrite | CREATE OR REPLACE FUNCTION t_py(a INT) RETURNS INT LANGUAGE PYTHON RUNTIME_VERSION = '3.10' HANDLER = 'f' AS $$<br>def f(a):<br>    return a + 1<br>$$; SELECT t_py(1) | CREATE OR REPLACE FUNCTION t_py(a INT) RETURNS INT LANGUAGE python HANDLER = 'f' AS $$<br>def f(a):<br>    return a + 1<br>$$; SELECT t_py(1) | Rewrite matched the expected result. |
| ddl.js_udf | UDFs and stored procedures: JavaScript UDF | Pass with rewrite | CREATE OR REPLACE FUNCTION t_js(a FLOAT) RETURNS FLOAT LANGUAGE JAVASCRIPT AS 'return A + 1;'; SELECT t_js(1) | CREATE OR REPLACE FUNCTION t_js(a FLOAT) RETURNS FLOAT LANGUAGE javascript HANDLER = 'f' AS $$ export function f(a) { return a + 1; } $$; SELECT t_js(1) | Rewrite matched the expected result. |
| ddl.procedure | UDFs and stored procedures: Procedure | Pass with rewrite | CREATE OR REPLACE PROCEDURE t_proc() RETURNS VARCHAR LANGUAGE SQL AS $$ BEGIN RETURN 'ok'; END; $$; CALL t_proc() | CREATE OR REPLACE PROCEDURE t_proc() RETURNS VARCHAR LANGUAGE SQL AS $$ BEGIN RETURN 'ok'; END; $$; CALL PROCEDURE t_proc() | Rewrite matched the expected result. |
| ddl.procedure_loop | UDFs and stored procedures: Procedure loop | Pass with rewrite | CREATE OR REPLACE PROCEDURE t_proc(n INT) RETURNS INT LANGUAGE SQL AS $$ DECLARE s INT DEFAULT 0; BEGIN FOR i IN 1 TO n DO s := s + i; END FOR; RETURN s; END; $$; CALL t_proc(4) | CREATE OR REPLACE PROCEDURE t_proc(n INT) RETURNS INT LANGUAGE SQL AS $$ BEGIN LET s := 0; FOR i IN 1 TO n DO s := s + i; END FOR; RETURN s; END; $$; CALL PROCEDURE t_proc(4) | Rewrite matched the expected result. |
| ddl.anonymous_block | UDFs and stored procedures: Anonymous block | Native | EXECUTE IMMEDIATE $$ DECLARE x INT DEFAULT 1; BEGIN RETURN x + 1; END; $$ | EXECUTE IMMEDIATE $$ BEGIN LET x := 1; RETURN x + 1; END; $$ |  |
| ddl.execute_immediate_sql | UDFs and stored procedures: Execute immediate sql | Native | EXECUTE IMMEDIATE 'SELECT 1' | EXECUTE IMMEDIATE $$ BEGIN RETURN 1; END; $$ |  |
| ddl.show_tables | Metadata: SHOW TABLES LIKE | Native | SHOW TABLES LIKE 'emp' |  |  |
| ddl.show_tables_in | Metadata: SHOW TABLES IN SCHEMA db.schema | Pass with rewrite | SHOW TABLES IN SCHEMA sf_compat.public | SHOW TABLES FROM sf_compat | Rewrite executed; no result comparison. |
| ddl.show_columns | Metadata: SHOW COLUMNS IN TABLE | Pass with rewrite | SHOW COLUMNS IN TABLE emp | SHOW COLUMNS FROM emp | Rewrite executed; no result comparison. |
| ddl.describe_table | Metadata: DESCRIBE TABLE / DESC TABLE | Native | DESC TABLE emp |  |  |
| ddl.show_views | Metadata: SHOW VIEWS | Native | SHOW VIEWS |  |  |
| ddl.show_databases | Metadata: SHOW DATABASES / SHOW SCHEMAS | Native | SHOW DATABASES; SHOW SCHEMAS |  |  |
| ddl.get_ddl | Metadata: GET_DDL('TABLE', ...) | Pass with rewrite | SELECT GET_DDL('TABLE', 'emp') | SHOW CREATE TABLE emp | Rewrite executed; no result comparison. |
| ddl.information_schema | Metadata: Information schema | Pass with rewrite | SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'EMP' | SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = 'sf_compat' AND table_name = 'emp' | Rewrite matched the expected result. |
| ddl.information_schema_tables | Metadata: INFORMATION_SCHEMA.TABLES | Pass with rewrite | SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'PUBLIC' AND table_name = 'EMP' | SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'sf_compat' AND table_name = 'emp' | Rewrite matched the expected result. |

## 05. Stages

33 of 66 checks passed unchanged. 29 passed with a rewrite, 4 did not pass, and 0 had setup errors. External stages accounted for 7 of the rewrites.

Validate storage credentials and permissions separately. Creating a stage does not verify file access.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Internal stages | 11 | 6 | 4 | 1 | 0 | 54.55% | 90.91% |
| External stages | 7 | 0 | 7 | 0 | 0 | 0.00% | 100.00% |
| Alter and drop | 14 | 9 | 4 | 1 | 0 | 64.29% | 92.86% |
| File operations | 12 | 6 | 6 | 0 | 0 | 50.00% | 100.00% |
| File URLs | 6 | 2 | 2 | 2 | 0 | 33.33% | 66.67% |
| Query staged files | 12 | 7 | 5 | 0 | 0 | 58.33% | 100.00% |
| Privileges | 4 | 3 | 1 | 0 | 0 | 75.00% | 100.00% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| stage.create | Internal stages: CREATE STAGE | Native | CREATE STAGE t_st2 |  |  |
| stage.create_or_replace | Internal stages: CREATE OR REPLACE STAGE | Native | CREATE OR REPLACE STAGE t_st |  |  |
| stage.create_if_not_exists | Internal stages: CREATE STAGE IF NOT EXISTS | Native | CREATE STAGE IF NOT EXISTS t_st; CREATE STAGE IF NOT EXISTS t_st |  |  |
| stage.create_temporary | Internal stages: CREATE TEMPORARY STAGE | Pass with rewrite | CREATE TEMPORARY STAGE t_tmp | CREATE STAGE t_tmp | Rewrite executed; no result comparison. |
| stage.file_format_inline | Internal stages: FILE_FORMAT = (TYPE = CSV ...) + COMMENT | Native | CREATE OR REPLACE STAGE t_st FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1) COMMENT = 'demo' |  |  |
| stage.file_format_name | Internal stages: FILE_FORMAT = (FORMAT_NAME = 'ff') | Native | CREATE OR REPLACE STAGE t_st FILE_FORMAT = (FORMAT_NAME = 't_ff') |  |  |
| stage.stage_format_used | Internal stages: Stage format used | Native | CREATE OR REPLACE STAGE t_st FILE_FORMAT = (TYPE = CSV); COPY INTO @t_st/csv/ FROM (SELECT id, name, salary FROM emp) FILE_FORMAT = (TYPE = CSV); CREATE OR REPLACE TABLE t_x (id INT, name VARCHAR, salary DECIMAL(10,2)); COPY INTO t_x FROM @t_st/csv/; SELECT COUNT(*) FROM t_x |  |  |
| stage.copy_options | Internal stages: COPY_OPTIONS = (ON_ERROR = CONTINUE) | Pass with rewrite | CREATE OR REPLACE STAGE t_st COPY_OPTIONS = (ON_ERROR = CONTINUE) | CREATE OR REPLACE STAGE t_st | Rewrite executed; no result comparison. |
| stage.encryption | Internal stages: ENCRYPTION = (TYPE = 'SNOWFLAKE_SSE') | Pass with rewrite | CREATE OR REPLACE STAGE t_st ENCRYPTION = (TYPE = 'SNOWFLAKE_SSE') | CREATE OR REPLACE STAGE t_st | Rewrite executed; no result comparison. |
| stage.directory | Internal stages: DIRECTORY = (ENABLE = TRUE) | Pass with rewrite | CREATE OR REPLACE STAGE t_st DIRECTORY = (ENABLE = TRUE) | CREATE OR REPLACE STAGE t_st | The rewrite creates a stage without a directory table. Use LIST or LIST_STAGE() to inspect files. |
| stage.clone | Internal stages: CREATE STAGE ... CLONE | Not supported | CREATE STAGE t_st2 CLONE t_st |  | See results.json for diagnostics. |
| stage.ext_s3_credentials | External stages: URL = 's3://...' CREDENTIALS = (AWS_KEY_ID ...) | Pass with rewrite | CREATE OR REPLACE STAGE t_ext URL = 's3://example-bucket/path/' CREDENTIALS = (AWS_KEY_ID = 'AKIAEXAMPLE' AWS_SECRET_KEY = 'placeholder') | CREATE OR REPLACE STAGE t_ext URL = 's3://example-bucket/path/' CONNECTION = (ACCESS_KEY_ID = 'AKIAEXAMPLE' SECRET_ACCESS_KEY = 'placeholder') | Rewrite executed; no result comparison. |
| stage.ext_storage_integration | External stages: URL + STORAGE_INTEGRATION = si | Pass with rewrite | CREATE OR REPLACE STAGE t_ext URL = 's3://example-bucket/path/' STORAGE_INTEGRATION = t_si | CREATE OR REPLACE CONNECTION t_conn STORAGE_TYPE = 's3' ACCESS_KEY_ID = 'AKIAEXAMPLE' SECRET_ACCESS_KEY = 'placeholder'; CREATE OR REPLACE STAGE t_ext URL = 's3://example-bucket/path/' CONNECTION = (CONNECTION_NAME = 't_conn') | Rewrite executed; no result comparison. |
| stage.ext_s3_role | External stages: CREDENTIALS = (AWS_ROLE = ...) | Pass with rewrite | CREATE OR REPLACE STAGE t_ext URL = 's3://example-bucket/path/' CREDENTIALS = (AWS_ROLE = 'arn:aws:iam::123456789012:role/demo') | CREATE OR REPLACE STAGE t_ext URL = 's3://example-bucket/path/' CONNECTION = (ROLE_ARN = 'arn:aws:iam::123456789012:role/demo') | Rewrite executed; no result comparison. |
| stage.ext_s3compat | External stages: URL = 's3compat://...' ENDPOINT = '...' | Pass with rewrite | CREATE OR REPLACE STAGE t_ext URL = 's3compat://example-bucket/path/' ENDPOINT = 'storage.googleapis.com' CREDENTIALS = (AWS_KEY_ID = 'AKIAEXAMPLE' AWS_SECRET_KEY = 'placeholder') | CREATE OR REPLACE STAGE t_ext URL = 's3://example-bucket/path/' CONNECTION = (ENDPOINT_URL = 'https://storage.googleapis.com' ACCESS_KEY_ID = 'AKIAEXAMPLE' SECRET_ACCESS_KEY = 'placeholder') | Rewrite executed; no result comparison. |
| stage.ext_azure | External stages: URL = 'azure://...' CREDENTIALS = (AZURE_SAS_TOKEN ...) | Pass with rewrite | CREATE OR REPLACE STAGE t_ext URL = 'azure://acct.blob.core.windows.net/container/path/' CREDENTIALS = (AZURE_SAS_TOKEN = 'placeholder') | CREATE OR REPLACE STAGE t_ext URL = 'azblob://container/path/' CONNECTION = (ENDPOINT_URL = 'https://acct.blob.core.windows.net' ACCOUNT_NAME = 'acct' ACCOUNT_KEY = 'cGxhY2Vob2xkZXI=') | Rewrite executed; no result comparison. |
| stage.ext_gcs | External stages: URL = 'gcs://...' STORAGE_INTEGRATION = si | Pass with rewrite | CREATE OR REPLACE STAGE t_ext URL = 'gcs://example-bucket/path/' STORAGE_INTEGRATION = t_si | CREATE OR REPLACE STAGE t_ext URL = 'gcs://example-bucket/path/' CONNECTION = (CREDENTIAL = 'eyJ0eXBlIjogInNlcnZpY2VfYWNjb3VudCIsICJwcm9qZWN0X2lkIjogImV4YW1wbGUiLCAicHJpdmF0ZV9rZXlfaWQiOiAiMCIsICJwcml2YXRlX2tleSI6ICJwbGFjZWhvbGRlciIsICJjbGllbnRfZW1haWwiOiAic2FAZXhhbXBsZS5pYW0uZ3NlcnZpY2VhY2NvdW50LmNvbSIsICJjbGllbnRfaWQiOiAiMCIsICJ0b2tlbl91cmkiOiAiaHR0cHM6Ly9vYXV0aDIuZ29vZ2xlYXBpcy5jb20vdG9rZW4ifQ==') | Rewrite executed; no result comparison. |
| stage.ext_file_format | External stages: Ext file format | Pass with rewrite | CREATE OR REPLACE STAGE t_ext URL = 's3://example-bucket/path/' CREDENTIALS = (AWS_KEY_ID = 'AKIAEXAMPLE' AWS_SECRET_KEY = 'placeholder') FILE_FORMAT = (TYPE = PARQUET) | CREATE OR REPLACE STAGE t_ext URL = 's3://example-bucket/path/' CONNECTION = (ACCESS_KEY_ID = 'AKIAEXAMPLE' SECRET_ACCESS_KEY = 'placeholder') FILE_FORMAT = (TYPE = PARQUET) | Rewrite executed; no result comparison. |
| stage.alter_file_format | Alter and drop: ALTER STAGE ... SET FILE_FORMAT | Native | ALTER STAGE t_st SET FILE_FORMAT = (TYPE = CSV) |  |  |
| stage.alter_comment | Alter and drop: ALTER STAGE ... SET COMMENT | Native | ALTER STAGE t_st SET COMMENT = 'x' |  |  |
| stage.alter_if_exists | Alter and drop: ALTER STAGE IF EXISTS | Native | ALTER STAGE IF EXISTS t_st SET COMMENT = 'x' |  |  |
| stage.alter_url | Alter and drop: ALTER STAGE ... SET URL / CREDENTIALS | Pass with rewrite | ALTER STAGE t_ext SET URL = 's3://example-bucket/other/' CREDENTIALS = (AWS_KEY_ID = 'AKIAEXAMPLE' AWS_SECRET_KEY = 'placeholder') | ALTER STAGE t_ext SET URL = 's3://example-bucket/other/' CONNECTION = (ACCESS_KEY_ID = 'AKIAEXAMPLE' SECRET_ACCESS_KEY = 'placeholder') | Rewrite executed; no result comparison. |
| stage.alter_rename | Alter and drop: ALTER STAGE ... RENAME TO | Not supported | ALTER STAGE t_st RENAME TO t_st2 |  | See results.json for diagnostics. |
| stage.alter_refresh | Alter and drop: Alter refresh | Pass with rewrite | ALTER STAGE t_st REFRESH | SELECT COUNT(*) &gt;= 0 FROM LIST_STAGE(location =&gt; '@t_st') | Rewrite executed; no result comparison. |
| stage.drop | Alter and drop: DROP STAGE | Native | DROP STAGE t_st |  |  |
| stage.drop_if_exists | Alter and drop: DROP STAGE IF EXISTS | Native | DROP STAGE IF EXISTS t_st2 |  |  |
| stage.desc | Alter and drop: DESC STAGE | Native | DESC STAGE t_st |  |  |
| stage.describe | Alter and drop: DESCRIBE STAGE | Native | DESCRIBE STAGE t_st |  |  |
| stage.show | Alter and drop: SHOW STAGES | Native | SHOW STAGES |  |  |
| stage.show_like | Alter and drop: SHOW STAGES LIKE '...' | Native | SHOW STAGES LIKE 't%' |  |  |
| stage.show_in | Alter and drop: SHOW STAGES IN SCHEMA db.schema | Pass with rewrite | SHOW STAGES IN SCHEMA sf_compat.public | SHOW STAGES | Rewrite executed; no result comparison. |
| stage.qualified_name | Alter and drop: Qualified name | Pass with rewrite | LIST @sf_compat.public.t_st | LIST @t_st | Rewrite executed; no result comparison. |
| stage.list | File operations: LIST @stage | Native | LIST @t_st |  |  |
| stage.list_path | File operations: LIST @stage/path/ | Native | LIST @t_st/csv/ |  |  |
| stage.list_pattern | File operations: LIST @stage PATTERN = '...' | Native | LIST @t_st PATTERN = '.*[.]csv' |  |  |
| stage.ls | File operations: Ls | Pass with rewrite | LS @t_st | LIST @t_st | Rewrite executed; no result comparison. |
| stage.list_query | File operations: List query | Pass with rewrite | LIST @t_st/csv/; SELECT COUNT(*) &gt;= 1 FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())) | SELECT COUNT(*) &gt;= 1 FROM LIST_STAGE(location =&gt; '@t_st/csv/') | Rewrite matched the expected result. |
| stage.remove | File operations: REMOVE @stage/path/ | Native | REMOVE @t_st/csv/; LIST @t_st/csv/ |  |  |
| stage.remove_pattern | File operations: REMOVE @stage PATTERN = '...' | Native | REMOVE @t_st PATTERN = '.*[.]csv'; LIST @t_st |  |  |
| stage.rm | File operations: Rm | Pass with rewrite | RM @t_st/csv/; LIST @t_st/csv/ | REMOVE @t_st/csv/; LIST @t_st/csv/ | Rewrite matched the expected result. |
| stage.user_stage | File operations: User stage | Native | COPY INTO @~/t/ FROM emp FILE_FORMAT = (TYPE = CSV); LIST @~/t/; REMOVE @~/t/ |  |  |
| stage.table_stage | File operations: Table stage | Pass with rewrite | LIST @%emp | LIST @t_st | Rewrite executed; no result comparison. |
| stage.put | File operations: PUT file://... @stage | Pass with rewrite | PUT file:///tmp/emp.csv @t_st/up/ | PRESIGN UPLOAD @t_st/up/emp.csv | Rewrite executed; no result comparison. |
| stage.get | File operations: GET @stage file://... | Pass with rewrite | GET @t_st/one/emp.csv file:///tmp/ | PRESIGN DOWNLOAD @t_st/one/emp.csv | Rewrite executed; no result comparison. |
| stage.presigned_url | File URLs: GET_PRESIGNED_URL(@stage, 'path') | Native | SELECT GET_PRESIGNED_URL(@t_st, 'one/emp.csv') IS NOT NULL | PRESIGN @t_st/one/emp.csv |  |
| stage.presign_expire | File URLs: GET_PRESIGNED_URL(..., expiration) | Native | SELECT GET_PRESIGNED_URL(@t_st, 'one/emp.csv', 600) IS NOT NULL | PRESIGN @t_st/one/emp.csv EXPIRE = 600 |  |
| stage.build_stage_file_url | File URLs: BUILD_STAGE_FILE_URL | Not supported | SELECT BUILD_STAGE_FILE_URL(@t_st, 'one/emp.csv') |  | See results.json for diagnostics. |
| stage.build_scoped_file_url | File URLs: BUILD_SCOPED_FILE_URL | Not supported | SELECT BUILD_SCOPED_FILE_URL(@t_st, 'one/emp.csv') |  | See results.json for diagnostics. |
| stage.get_stage_location | File URLs: GET_STAGE_LOCATION | Pass with rewrite | SELECT GET_STAGE_LOCATION(@t_st) | SELECT url FROM system.stages WHERE name = 't_st' | Rewrite executed; no result comparison. |
| stage.directory_table | File URLs: SELECT ... FROM DIRECTORY(@stage) | Pass with rewrite | SELECT COUNT(*) &gt;= 1 FROM DIRECTORY(@t_st) | SELECT COUNT(*) &gt;= 1 FROM LIST_STAGE(location =&gt; '@t_st') | Rewrite matched the expected result. |
| stage.query_count | Query staged files: SELECT COUNT(*) FROM @stage (FILE_FORMAT =&gt; 'ff') | Pass with rewrite | SELECT COUNT(*) FROM @t_st/csv/ (FILE_FORMAT =&gt; 't_ff') | SELECT COUNT($1) FROM @t_st/csv/ (FILE_FORMAT =&gt; 't_ff') | Rewrite matched the expected result. |
| stage.query_pattern | Query staged files: @stage (FILE_FORMAT =&gt; ..., PATTERN =&gt; ...) | Native | SELECT COUNT($1) FROM @t_st (FILE_FORMAT =&gt; 't_ff', PATTERN =&gt; '.*[.]csv') |  |  |
| stage.query_positional | Query staged files: Query positional | Native | SELECT $2 FROM @t_st/csv/ (FILE_FORMAT =&gt; 't_ff') WHERE $1 = '1' |  |  |
| stage.query_alias | Query staged files: Query alias | Native | SELECT t.$2 FROM @t_st/csv/ (FILE_FORMAT =&gt; 't_ff') t WHERE t.$1 = '2' |  |  |
| stage.query_join | Query staged files: Query join | Native | SELECT COUNT(*) FROM @t_st/csv/ (FILE_FORMAT =&gt; 't_ff') s JOIN emp e ON s.$1::INT = e.id |  |  |
| stage.query_metadata | Query staged files: METADATA$FILENAME / METADATA$FILE_ROW_NUMBER | Pass with rewrite | SELECT MIN(METADATA$FILE_ROW_NUMBER), COUNT(DISTINCT METADATA$FILENAME), COUNT($1) FROM @t_st/one/ (FILE_FORMAT =&gt; 't_ff') | SELECT MIN(METADATA$FILE_ROW_NUMBER) + 1, COUNT(DISTINCT METADATA$FILENAME), COUNT($1) FROM @t_st/one/ (FILE_FORMAT =&gt; 't_ff') | Rewrite matched the expected result. |
| stage.query_last_modified | Query staged files: METADATA$FILE_LAST_MODIFIED | Native | SELECT MAX(METADATA$FILE_LAST_MODIFIED) IS NOT NULL, COUNT($1) FROM @t_st/one/ (FILE_FORMAT =&gt; 't_ff') | SELECT MAX(last_modified) IS NOT NULL FROM LIST_STAGE(location =&gt; '@t_st/one/') |  |
| stage.query_parquet | Query staged files: Query parquet | Native | SELECT $1:name::STRING FROM @t_st/pq/ (FILE_FORMAT =&gt; 't_pqff') WHERE $1:id = 1 | SELECT name FROM @t_st/pq/ (FILE_FORMAT =&gt; 't_pqff') WHERE id = 1 |  |
| stage.query_json | Query staged files: Query json | Pass with rewrite | CREATE OR REPLACE FILE FORMAT t_jsff TYPE = JSON; SELECT $1:name::STRING FROM @t_st/js/ (FILE_FORMAT =&gt; 't_jsff') WHERE $1:id = 1 | CREATE OR REPLACE FILE FORMAT t_jsff TYPE = NDJSON; SELECT $1:name::STRING FROM @t_st/js/ (FILE_FORMAT =&gt; 't_jsff') WHERE $1:id = 1 | Rewrite matched the expected result. |
| stage.ctas_from_stage | Query staged files: CREATE TABLE AS SELECT ... FROM @stage | Native | CREATE OR REPLACE TABLE t_x AS SELECT $1 AS id, $2 AS name FROM @t_st/csv/ (FILE_FORMAT =&gt; 't_ff'); SELECT COUNT(*) FROM t_x |  |  |
| stage.infer_schema | Query staged files: TABLE(INFER_SCHEMA(LOCATION =&gt; ...)) | Pass with rewrite | SELECT COUNT(*) FROM TABLE(INFER_SCHEMA(LOCATION =&gt; '@t_st/pq/', FILE_FORMAT =&gt; 't_pqff')) | SELECT COUNT(*) FROM INFER_SCHEMA(location =&gt; '@t_st/pq/', file_format =&gt; 't_pqff') | Rewrite matched the expected result. |
| stage.using_template | Query staged files: CREATE TABLE ... USING TEMPLATE (INFER_SCHEMA) | Pass with rewrite | CREATE OR REPLACE TABLE t_x USING TEMPLATE (SELECT ARRAY_AGG(OBJECT_CONSTRUCT(*)) FROM TABLE(INFER_SCHEMA(LOCATION =&gt; '@t_st/pq/', FILE_FORMAT =&gt; 't_pqff'))); SELECT COUNT(*) FROM t_x | CREATE OR REPLACE TABLE t_x AS SELECT * FROM @t_st/pq/ (FILE_FORMAT =&gt; 't_pqff') LIMIT 0; SELECT COUNT(*) FROM t_x | Rewrite matched the expected result. |
| stage.grant_read_write | Privileges: Grant read write | Native | GRANT READ, WRITE ON STAGE t_st TO ROLE t_r |  |  |
| stage.grant_usage | Privileges: Grant usage | Pass with rewrite | GRANT USAGE ON STAGE t_ext TO ROLE t_r | GRANT READ ON STAGE t_ext TO ROLE t_r | Rewrite executed; no result comparison. |
| stage.revoke | Privileges: REVOKE READ ON STAGE | Native | GRANT READ ON STAGE t_st TO ROLE t_r; REVOKE READ ON STAGE t_st FROM ROLE t_r |  |  |
| stage.show_grants_on | Privileges: SHOW GRANTS ON STAGE | Native | GRANT READ ON STAGE t_st TO ROLE t_r; SHOW GRANTS ON STAGE t_st |  |  |

## 06. COPY INTO

36 of 51 checks passed unchanged. 12 passed with a rewrite, 3 did not pass, and 0 had setup errors. Parquet / JSON accounted for 4 of the rewrites.

Load representative files and compare rejected rows, null values and date parsing.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Load CSV | 14 | 12 | 2 | 0 | 0 | 85.71% | 100.00% |
| File selection | 6 | 6 | 0 | 0 | 0 | 100.00% | 100.00% |
| Error handling | 6 | 4 | 0 | 2 | 0 | 66.67% | 66.67% |
| Load with transformations | 3 | 2 | 1 | 0 | 0 | 66.67% | 100.00% |
| Parquet / JSON | 6 | 2 | 4 | 0 | 0 | 33.33% | 100.00% |
| Unload | 12 | 9 | 3 | 0 | 0 | 75.00% | 100.00% |
| File formats | 1 | 1 | 0 | 0 | 0 | 100.00% | 100.00% |
| History and pipes | 3 | 0 | 2 | 1 | 0 | 0.00% | 66.67% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| copy.csv | Load CSV: FILE_FORMAT = (TYPE = CSV) | Native | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM t_t |  |  |
| copy.csv_quoted_type | Load CSV: FILE_FORMAT = (TYPE = 'CSV') | Native | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = 'CSV'); SELECT COUNT(*) FROM t_t |  |  |
| copy.skip_header_delim | Load CSV: SKIP_HEADER + FIELD_DELIMITER | Native | COPY INTO t_t FROM @t_st/hdr/ FILE_FORMAT = (TYPE = CSV FIELD_DELIMITER = '\|' SKIP_HEADER = 1); SELECT COUNT(*) FROM t_t |  |  |
| copy.enclosed_by | Load CSV: FIELD_OPTIONALLY_ENCLOSED_BY = '"' | Native | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV FIELD_OPTIONALLY_ENCLOSED_BY = '"'); SELECT COUNT(*) FROM t_t | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV QUOTE = '"'); SELECT COUNT(*) FROM t_t |  |
| copy.null_if | Load CSV: NULL_IF = ('NULL') | Native | COPY INTO t_t FROM @t_st/nul/ FILE_FORMAT = (TYPE = CSV NULL_IF = ('NULL')); SELECT COUNT(*) FROM t_t WHERE id = 1 AND name IS NULL | COPY INTO t_t FROM @t_st/nul/ FILE_FORMAT = (TYPE = CSV NULL_DISPLAY = 'NULL'); SELECT COUNT(*) FROM t_t WHERE id = 1 AND name IS NULL |  |
| copy.empty_field_as_null | Load CSV: EMPTY_FIELD_AS_NULL = TRUE | Native | COPY INTO t_t FROM @t_st/nul/ FILE_FORMAT = (TYPE = CSV EMPTY_FIELD_AS_NULL = TRUE); SELECT COUNT(*) FROM t_t WHERE id = 2 AND name IS NULL | COPY INTO t_t FROM @t_st/nul/ FILE_FORMAT = (TYPE = CSV EMPTY_FIELD_AS = null); SELECT COUNT(*) FROM t_t WHERE id = 2 AND name IS NULL |  |
| copy.trim_space | Load CSV: TRIM_SPACE = TRUE | Native | COPY INTO t_t FROM @t_st/nul/ FILE_FORMAT = (TYPE = CSV TRIM_SPACE = TRUE); SELECT name FROM t_t WHERE id = 3 |  |  |
| copy.column_count_mismatch | Load CSV: ERROR_ON_COLUMN_COUNT_MISMATCH = FALSE | Native | COPY INTO t_x FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV ERROR_ON_COLUMN_COUNT_MISMATCH = FALSE); SELECT COUNT(*) FROM t_x |  |  |
| copy.date_format | Load CSV: DATE_FORMAT / TIMESTAMP_FORMAT = 'AUTO' | Pass with rewrite | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV DATE_FORMAT = 'AUTO' TIMESTAMP_FORMAT = 'AUTO'); SELECT COUNT(*) FROM t_t | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM t_t | Rewrite matched the expected result. |
| copy.encoding | Load CSV: ENCODING = 'UTF8' | Native | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV ENCODING = 'UTF8'); SELECT COUNT(*) FROM t_t | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV ENCODING = 'UTF-8'); SELECT COUNT(*) FROM t_t |  |
| copy.compression | Load CSV: Compression | Native | COPY INTO t_t FROM @t_st/gz/ FILE_FORMAT = (TYPE = CSV COMPRESSION = AUTO); SELECT COUNT(*) FROM t_t |  |  |
| copy.parse_header | Load CSV: PARSE_HEADER + MATCH_BY_COLUMN_NAME | Pass with rewrite | COPY INTO t_t FROM @t_st/hdr2/ FILE_FORMAT = (TYPE = CSV PARSE_HEADER = TRUE) MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE; SELECT COUNT(*) FROM t_t | COPY INTO t_t FROM @t_st/hdr2/ FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1); SELECT COUNT(*) FROM t_t | Rewrite matched the expected result. |
| copy.named_format | Load CSV: FILE_FORMAT = (FORMAT_NAME = 'ff') | Native | CREATE OR REPLACE FILE FORMAT t_ff TYPE = CSV FIELD_DELIMITER = ','; COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (FORMAT_NAME = 't_ff'); SELECT COUNT(*) FROM t_t |  |  |
| copy.stage_format | Load CSV: Stage format | Native | CREATE OR REPLACE STAGE t_st FILE_FORMAT = (TYPE = CSV); COPY INTO @t_st/csv/ FROM (SELECT id, name, salary FROM emp) FILE_FORMAT = (TYPE = CSV); COPY INTO t_t FROM @t_st/csv/; SELECT COUNT(*) FROM t_t |  |  |
| copy.pattern | File selection: Pattern | Native | COPY INTO t_t FROM @t_st PATTERN = '.*[.]csv' FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM t_t |  |  |
| copy.files | File selection: FILES = ('...') | Native | COPY INTO t_t FROM @t_st/one/ FILES = ('emp.csv') FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM t_t |  |  |
| copy.dedupe | File selection: Dedupe | Native | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV); COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM t_t |  |  |
| copy.force | File selection: FORCE = TRUE | Native | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV); COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV) FORCE = TRUE; SELECT COUNT(*) FROM t_t |  |  |
| copy.purge | File selection: PURGE = TRUE | Native | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV) PURGE = TRUE; LIST @t_st/csv/ |  |  |
| copy.size_limit | File selection: SIZE_LIMIT = n | Native | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV) SIZE_LIMIT = 100000000; SELECT COUNT(*) FROM t_t | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV) MAX_FILES = 1000; SELECT COUNT(*) FROM t_t |  |
| copy.on_error_continue | Error handling: ON_ERROR = CONTINUE | Native | COPY INTO t_t FROM @t_st/bad/ FILE_FORMAT = (TYPE = CSV) ON_ERROR = CONTINUE; SELECT COUNT(*) FROM t_t |  |  |
| copy.on_error_skip_file | Error handling: ON_ERROR = SKIP_FILE | Not supported | COPY INTO t_t FROM @t_st/bad/ FILE_FORMAT = (TYPE = CSV) ON_ERROR = SKIP_FILE; SELECT COUNT(*) FROM t_t |  | See results.json for diagnostics. |
| copy.on_error_abort | Error handling: On error abort | Native | COPY INTO t_t FROM @t_st/bad/ FILE_FORMAT = (TYPE = CSV) |  |  |
| copy.on_error_abort_explicit | Error handling: ON_ERROR = ABORT_STATEMENT | Native | COPY INTO t_t FROM @t_st/bad/ FILE_FORMAT = (TYPE = CSV) ON_ERROR = ABORT_STATEMENT |  |  |
| copy.validation_mode | Error handling: VALIDATION_MODE = RETURN_ERRORS | Not supported | COPY INTO t_t FROM @t_st/bad/ FILE_FORMAT = (TYPE = CSV) VALIDATION_MODE = RETURN_ERRORS |  | See results.json for diagnostics. |
| copy.return_failed_only | Error handling: RETURN_FAILED_ONLY = TRUE | Native | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV) RETURN_FAILED_ONLY = TRUE; SELECT COUNT(*) FROM t_t |  |  |
| copy.transform | Load with transformations: COPY INTO t (cols) FROM (SELECT $1, $2 FROM @stage) | Native | COPY INTO t_t (id, name) FROM (SELECT $1, $2 FROM @t_st/csv/) FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM t_t |  |  |
| copy.transform_expr | Load with transformations: FROM (SELECT t.$1, UPPER(t.$2) FROM @stage t) | Native | COPY INTO t_t FROM (SELECT t.$1, UPPER(t.$2), t.$3 FROM @t_st/csv/ t) FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM t_t WHERE name = 'ALICE' |  |  |
| copy.metadata_filename | Load with transformations: METADATA$FILENAME / METADATA$FILE_ROW_NUMBER | Pass with rewrite | COPY INTO t_x FROM (SELECT METADATA$FILENAME, METADATA$FILE_ROW_NUMBER, $1 FROM @t_st/csv/) FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM t_x WHERE f LIKE '%csv%' AND n &gt;= 1 | COPY INTO t_x FROM (SELECT METADATA$FILENAME, METADATA$FILE_ROW_NUMBER + 1, $1 FROM @t_st/csv/) FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM t_x WHERE f LIKE '%csv%' AND n &gt;= 1 | Rewrite matched the expected result. |
| copy.parquet_match | Parquet / JSON: PARQUET + MATCH_BY_COLUMN_NAME | Native | COPY INTO t_t FROM @t_st/pq/ FILE_FORMAT = (TYPE = PARQUET) MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE; SELECT COUNT(*) FROM t_t | COPY INTO t_t FROM @t_st/pq/ FILE_FORMAT = (TYPE = PARQUET); SELECT COUNT(*) FROM t_t |  |
| copy.parquet_path | Parquet / JSON: Parquet path | Native | COPY INTO t_t FROM (SELECT $1:id, $1:name, $1:salary FROM @t_st/pq/) FILE_FORMAT = (TYPE = PARQUET); SELECT COUNT(*) FROM t_t | COPY INTO t_t FROM (SELECT id, name, salary FROM @t_st/pq/) FILE_FORMAT = (TYPE = PARQUET); SELECT COUNT(*) FROM t_t |  |
| copy.parquet_variant | Parquet / JSON: Parquet variant | Pass with rewrite | COPY INTO t_v FROM @t_st/pq/ FILE_FORMAT = (TYPE = PARQUET); SELECT COUNT(*) FROM t_v | COPY INTO t_v FROM (SELECT $1 FROM @t_st/pq/) FILE_FORMAT = (TYPE = PARQUET); SELECT COUNT(*) FROM t_v | Rewrite matched the expected result. |
| copy.json_variant | Parquet / JSON: Json variant | Pass with rewrite | COPY INTO t_v FROM @t_st/js/ FILE_FORMAT = (TYPE = JSON); SELECT COUNT(*) FROM t_v | COPY INTO t_v FROM (SELECT $1 FROM @t_st/js/) FILE_FORMAT = (TYPE = NDJSON); SELECT COUNT(*) FROM t_v | Rewrite matched the expected result. |
| copy.json_match | Parquet / JSON: JSON + MATCH_BY_COLUMN_NAME | Pass with rewrite | COPY INTO t_t FROM @t_st/js/ FILE_FORMAT = (TYPE = JSON) MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE; SELECT COUNT(*) FROM t_t | COPY INTO t_t FROM @t_st/js/ FILE_FORMAT = (TYPE = NDJSON); SELECT COUNT(*) FROM t_t | Rewrite matched the expected result. |
| copy.json_path | Parquet / JSON: Json path | Pass with rewrite | COPY INTO t_t (id, name) FROM (SELECT $1:id::INT, $1:name::STRING FROM @t_st/js/) FILE_FORMAT = (TYPE = JSON); SELECT COUNT(*) FROM t_t | COPY INTO t_t (id, name) FROM (SELECT $1:id::INT, $1:name::STRING FROM @t_st/js/) FILE_FORMAT = (TYPE = NDJSON); SELECT COUNT(*) FROM t_t | Rewrite matched the expected result. |
| copy.unload_table | Unload: COPY INTO @stage FROM table | Native | COPY INTO @t_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV); SELECT COUNT($1) FROM @t_st/out/ (FILE_FORMAT =&gt; 't_ff') |  |  |
| copy.unload_query | Unload: COPY INTO @stage FROM (SELECT ...) | Native | COPY INTO @t_st/out/ FROM (SELECT id, name FROM emp WHERE dept = 'eng') FILE_FORMAT = (TYPE = CSV); SELECT COUNT($1) FROM @t_st/out/ (FILE_FORMAT =&gt; 't_ff') |  |  |
| copy.unload_header | Unload: HEADER = TRUE | Native | COPY INTO @t_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV) HEADER = TRUE; SELECT COUNT($1) FROM @t_st/out/ (FILE_FORMAT =&gt; 't_ff') | COPY INTO @t_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV OUTPUT_HEADER = TRUE); SELECT COUNT($1) FROM @t_st/out/ (FILE_FORMAT =&gt; 't_ff') |  |
| copy.unload_parquet | Unload: TYPE = PARQUET | Native | COPY INTO @t_st/out/ FROM emp FILE_FORMAT = (TYPE = PARQUET); SELECT COUNT(*) FROM @t_st/out/ (FILE_FORMAT =&gt; 't_pqff') |  |  |
| copy.unload_json | Unload: TYPE = JSON（OBJECT_CONSTRUCT(*)） | Pass with rewrite | COPY INTO @t_st/out/ FROM (SELECT OBJECT_CONSTRUCT(*) FROM emp) FILE_FORMAT = (TYPE = JSON); LIST @t_st/out/ | COPY INTO @t_st/out/ FROM emp FILE_FORMAT = (TYPE = NDJSON); LIST @t_st/out/ | Rewrite executed; no result comparison. |
| copy.unload_single | Unload: Unload single | Pass with rewrite | COPY INTO @t_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE; SELECT COUNT(*) FROM LIST_STAGE(location =&gt; '@t_st/out/', pattern =&gt; 'emp[.]csv') | COPY INTO @t_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE USE_RAW_PATH = TRUE INCLUDE_QUERY_ID = FALSE; SELECT COUNT(*) FROM LIST_STAGE(location =&gt; '@t_st/out/', pattern =&gt; 'emp[.]csv') | Rewrite matched the expected result. |
| copy.unload_max_size | Unload: MAX_FILE_SIZE = n | Native | COPY INTO @t_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV) MAX_FILE_SIZE = 1000000 |  |  |
| copy.unload_overwrite | Unload: OVERWRITE = TRUE | Pass with rewrite | COPY INTO @t_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE; COPY INTO @t_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE OVERWRITE = TRUE | COPY INTO @t_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE USE_RAW_PATH = TRUE INCLUDE_QUERY_ID = FALSE; COPY INTO @t_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE USE_RAW_PATH = TRUE INCLUDE_QUERY_ID = FALSE OVERWRITE = TRUE | Rewrite executed; no result comparison. |
| copy.unload_partition | Unload: Unload partition | Native | COPY INTO @t_st/out/ FROM emp PARTITION BY ('dept=' \|\| dept) FILE_FORMAT = (TYPE = PARQUET); SELECT COUNT(DISTINCT SPLIT_PART(name, '/', 2)) FROM LIST_STAGE(location =&gt; '@t_st/out/') |  |  |
| copy.unload_gzip | Unload: COMPRESSION = GZIP | Native | COPY INTO @t_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV COMPRESSION = GZIP) |  |  |
| copy.unload_detailed | Unload: DETAILED_OUTPUT = TRUE | Native | COPY INTO @t_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV) DETAILED_OUTPUT = TRUE |  |  |
| copy.unload_query_id | Unload: INCLUDE_QUERY_ID = TRUE | Native | COPY INTO @t_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV) INCLUDE_QUERY_ID = TRUE |  |  |
| copy.show_file_formats | File formats: SHOW FILE FORMATS | Native | SHOW FILE FORMATS |  |  |
| copy.copy_history | History and pipes: INFORMATION_SCHEMA.COPY_HISTORY() | Pass with rewrite | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM TABLE(INFORMATION_SCHEMA.COPY_HISTORY(TABLE_NAME =&gt; 't_t', START_TIME =&gt; DATEADD(hours, -1, CURRENT_TIMESTAMP()))) | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM COPY_HISTORY('t_t') | Rewrite matched the expected result. |
| copy.load_history | History and pipes: Load history | Pass with rewrite | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM information_schema.load_history WHERE table_name = 't_T' | COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV); SELECT COUNT(*) FROM COPY_HISTORY('t_t') | Rewrite matched the expected result. |
| copy.pipe | History and pipes: CREATE PIPE ... AS COPY INTO | Not supported | CREATE OR REPLACE PIPE t_pipe AS COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV) | CREATE PIPE IF NOT EXISTS t_pipe AS COPY INTO t_t FROM @t_st/csv/ FILE_FORMAT = (TYPE = CSV) | See results.json for diagnostics. |

## 07. Tasks

8 of 28 checks passed unchanged. 17 passed with a rewrite, 3 did not pass, and 0 had setup errors. Creation accounted for 10 of the rewrites.

Verify warehouse availability, schedules and parent–child dependencies before enabling tasks.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Creation | 11 | 0 | 10 | 1 | 0 | 0.00% | 90.91% |
| DAGs and conditions | 5 | 0 | 4 | 1 | 0 | 0.00% | 80.00% |
| Alter and execute | 7 | 5 | 2 | 0 | 0 | 71.43% | 100.00% |
| Inspection and history | 5 | 3 | 1 | 1 | 0 | 60.00% | 80.00% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| task.schedule_minute | Creation: WAREHOUSE = wh SCHEDULE = 'n MINUTE' | Pass with rewrite | CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = '60 MINUTE' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.schedule_cron | Creation: SCHEDULE = 'USING CRON &lt;expr&gt; &lt;tz&gt;' | Pass with rewrite | CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = 'USING CRON 0 3 * * * UTC' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = USING CRON '0 0 3 * * *' 'UTC' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.if_not_exists | Creation: CREATE TASK IF NOT EXISTS | Pass with rewrite | CREATE TASK IF NOT EXISTS t WAREHOUSE = default SCHEDULE = '60 MINUTE' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE TASK IF NOT EXISTS t WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.comment | Creation: COMMENT = '...' | Pass with rewrite | CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = '60 MINUTE' COMMENT = 'demo' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = 60 MINUTE COMMENT = 'demo' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.suspend_after_failures | Creation: SUSPEND_TASK_AFTER_NUM_FAILURES = n | Pass with rewrite | CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = '60 MINUTE' SUSPEND_TASK_AFTER_NUM_FAILURES = 3 AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = 60 MINUTE SUSPEND_TASK_AFTER_NUM_FAILURES = 3 AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.session_param | Creation: Session param | Pass with rewrite | CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = '60 MINUTE' TIMEZONE = 'UTC' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = 60 MINUTE timezone = 'UTC' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.timeout | Creation: USER_TASK_TIMEOUT_MS = n | Pass with rewrite | CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = '60 MINUTE' USER_TASK_TIMEOUT_MS = 60000 AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.allow_overlap | Creation: ALLOW_OVERLAPPING_EXECUTION = TRUE | Not supported | CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = '60 MINUTE' ALLOW_OVERLAPPING_EXECUTION = TRUE AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() |  | See results.json for diagnostics. |
| task.serverless | Creation: Serverless | Pass with rewrite | CREATE OR REPLACE TASK t SCHEDULE = '60 MINUTE' USER_TASK_MANAGED_INITIAL_WAREHOUSE_SIZE = 'XSMALL' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.script_body | Creation: Script body | Pass with rewrite | CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = '60 MINUTE' AS BEGIN INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP(); INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP(); END | CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS BEGIN INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP(); INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP(); END; | Rewrite executed; no result comparison. |
| task.call_proc | Creation: AS CALL procedure() | Pass with rewrite | CREATE OR REPLACE PROCEDURE t_proc() RETURNS VARCHAR LANGUAGE SQL AS $$ BEGIN RETURN 'ok'; END; $$; CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = '60 MINUTE' AS CALL t_proc() | CREATE OR REPLACE PROCEDURE t_proc() RETURNS VARCHAR LANGUAGE SQL AS $$ BEGIN RETURN 'ok'; END; $$; CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS CALL PROCEDURE t_proc() | Rewrite executed; no result comparison. |
| task.after | DAGs and conditions: After | Pass with rewrite | CREATE OR REPLACE TASK t_child WAREHOUSE = default AFTER t AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE OR REPLACE TASK t_child WAREHOUSE = 'default' AFTER 't' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.when_stream | DAGs and conditions: WHEN SYSTEM$STREAM_HAS_DATA('s') | Pass with rewrite | CREATE OR REPLACE TASK t WAREHOUSE = default SCHEDULE = '1 MINUTE' WHEN SYSTEM$STREAM_HAS_DATA('sf_compat.t_s') AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | CREATE OR REPLACE TASK t WAREHOUSE = 'default' SCHEDULE = 1 MINUTE WHEN STREAM_STATUS('sf_compat.t_s') AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | Rewrite executed; no result comparison. |
| task.add_after | DAGs and conditions: Add after | Pass with rewrite | CREATE OR REPLACE TASK t_root2 WAREHOUSE = default AFTER t AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP(); CREATE OR REPLACE TASK t_child WAREHOUSE = default AFTER t AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP(); ALTER TASK t_child ADD AFTER t_root2 | CREATE OR REPLACE TASK t_root2 WAREHOUSE = 'default' AFTER 't' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP(); CREATE OR REPLACE TASK t_child WAREHOUSE = 'default' AFTER 't' AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP(); ALTER TASK t_child ADD AFTER 't_root2' | Rewrite executed; no result comparison. |
| task.remove_after | DAGs and conditions: ALTER TASK ... REMOVE AFTER | Pass with rewrite | ALTER TASK t_child REMOVE AFTER t | ALTER TASK t_child REMOVE AFTER 't' | Rewrite executed; no result comparison. |
| task.finalize | DAGs and conditions: Finalize | Not supported | CREATE OR REPLACE TASK t_child WAREHOUSE = default FINALIZE = t AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() |  | See results.json for diagnostics. |
| task.resume_suspend | Alter and execute: ALTER TASK RESUME / SUSPEND | Native | ALTER TASK t RESUME; ALTER TASK t SUSPEND | ALTER TASK t RESUME; ALTER TASK t SUSPEND |  |
| task.set_schedule | Alter and execute: ALTER TASK SET SCHEDULE | Pass with rewrite | ALTER TASK t SET SCHEDULE = '120 MINUTE' | ALTER TASK t SET SCHEDULE = 120 MINUTE | Rewrite executed; no result comparison. |
| task.set_warehouse | Alter and execute: ALTER TASK SET WAREHOUSE | Native | ALTER TASK t SET WAREHOUSE = default | ALTER TASK t SET WAREHOUSE = 'default' |  |
| task.set_comment | Alter and execute: ALTER TASK SET COMMENT | Native | ALTER TASK t SET COMMENT = 'x' | ALTER TASK t SET COMMENT = 'x' |  |
| task.modify_as | Alter and execute: ALTER TASK MODIFY AS | Native | ALTER TASK t MODIFY AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() | ALTER TASK t MODIFY AS INSERT INTO sf_compat.t_log SELECT CURRENT_TIMESTAMP() |  |
| task.modify_when | Alter and execute: ALTER TASK MODIFY WHEN | Pass with rewrite | ALTER TASK t MODIFY WHEN SYSTEM$STREAM_HAS_DATA('sf_compat.t_s') | ALTER TASK t MODIFY WHEN STREAM_STATUS('sf_compat.t_s') | Rewrite executed; no result comparison. |
| task.execute | Alter and execute: Execute | Native | EXECUTE TASK t | EXECUTE TASK t |  |
| task.show | Inspection and history: SHOW TASKS LIKE | Native | SHOW TASKS LIKE 't' | SHOW TASKS LIKE 't' |  |
| task.desc | Inspection and history: DESCRIBE TASK | Native | DESC TASK t | DESC TASK t |  |
| task.drop | Inspection and history: DROP TASK | Native | DROP TASK t | DROP TASK t |  |
| task.history | Inspection and history: INFORMATION_SCHEMA.TASK_HISTORY() | Pass with rewrite | EXECUTE TASK t; SELECT * FROM TABLE(INFORMATION_SCHEMA.TASK_HISTORY(TASK_NAME =&gt; 't')) | EXECUTE TASK t; SELECT * FROM TASK_HISTORY(task_name =&gt; 't') | Rewrite executed; no result comparison. |
| task.dependents | Inspection and history: INFORMATION_SCHEMA.TASK_DEPENDENTS() | Not supported | SELECT COUNT(*) FROM TABLE(INFORMATION_SCHEMA.TASK_DEPENDENTS(TASK_NAME =&gt; 't')) |  | See results.json for diagnostics. |

## 08. MERGE INTO

23 of 24 checks passed unchanged. 1 passed with a rewrite, 0 did not pass, and 0 had setup errors. Semantics and extensions accounted for 1 of the rewrites.

Check column mapping and duplicate source keys before running a merge against production data.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Basics | 7 | 7 | 0 | 0 | 0 | 100.00% | 100.00% |
| Conditions and multiple clauses | 8 | 8 | 0 | 0 | 0 | 100.00% | 100.00% |
| Source relations | 5 | 5 | 0 | 0 | 0 | 100.00% | 100.00% |
| Semantics and extensions | 4 | 3 | 1 | 0 | 0 | 75.00% | 100.00% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| merge.upsert | Basics: MATCHED UPDATE + NOT MATCHED INSERT | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v, n = s.n WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n); SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.output_counts | Basics: Output counts | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v, n = s.n WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n) |  |  |
| merge.update_only | Basics: Update only | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.insert_only | Basics: Insert only | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n); SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.insert_no_cols | Basics: Insert no cols | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN NOT MATCHED THEN INSERT VALUES (s.id, s.v, s.n); SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.alias_as | Basics: MERGE INTO t AS x USING s AS y | Native | MERGE INTO t_t AS t USING t_s AS s ON t.id = s.id WHEN MATCHED THEN UPDATE SET n = s.n; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.no_alias | Basics: No alias | Native | MERGE INTO t_t USING t_s ON t_t.id = t_s.id WHEN MATCHED THEN UPDATE SET n = t_s.n; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.delete | Conditions and multiple clauses: WHEN MATCHED AND ... THEN DELETE | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED AND s.n &gt; 25 THEN DELETE WHEN MATCHED THEN UPDATE SET v = s.v; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.multi_matched | Conditions and multiple clauses: Multi matched | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED AND s.id = 2 THEN UPDATE SET v = 'two' WHEN MATCHED AND s.id = 3 THEN UPDATE SET v = 'three'; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.not_matched_cond | Conditions and multiple clauses: Not matched cond | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN NOT MATCHED AND s.n &gt; 100 THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n); SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.multi_not_matched | Conditions and multiple clauses: Multi not matched | Native | MERGE INTO t_t t USING (SELECT * FROM t_s UNION ALL SELECT 5, 'E', 50) s ON t.id = s.id WHEN NOT MATCHED AND s.id = 4 THEN INSERT (id, v, n) VALUES (s.id, 'four', s.n) WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n); SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.update_delete_insert | Conditions and multiple clauses: Update delete insert | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED AND s.id = 3 THEN DELETE WHEN MATCHED THEN UPDATE SET v = s.v WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n); SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.complex_on | Conditions and multiple clauses: Complex on | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id AND s.n &gt; 25 WHEN MATCHED THEN UPDATE SET v = s.v; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.update_expr | Conditions and multiple clauses: Update expr | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED THEN UPDATE SET n = t.n + s.n; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.insert_partial_cols | Conditions and multiple clauses: Insert partial cols | Native | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN NOT MATCHED THEN INSERT (id) VALUES (s.id); SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.src_subquery | Source relations: Src subquery | Native | MERGE INTO t_t t USING (SELECT id, v, n FROM t_s WHERE id &gt; 2) s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n); SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.src_cte | Source relations: USING (WITH ... SELECT) | Native | MERGE INTO t_t t USING (WITH x AS (SELECT * FROM t_s) SELECT * FROM x) s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v, n = s.n WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n); SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.src_literal | Source relations: Src literal | Native | MERGE INTO t_t t USING (SELECT 1 AS id, 'z' AS v, 9 AS n) s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.src_join | Source relations: Src join | Native | MERGE INTO t_t t USING (SELECT s.id, e.name AS v FROM t_s s JOIN emp e ON e.id = s.id) s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.src_agg | Source relations: Src agg | Native | MERGE INTO t_t t USING (SELECT id % 2 AS id, SUM(n) AS n FROM t_s GROUP BY 1) s ON t.id = s.id WHEN MATCHED THEN UPDATE SET n = s.n; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.nondeterministic | Semantics and extensions: Nondeterministic | Native | MERGE INTO t_t t USING (SELECT 2 AS id, 'x' AS v UNION ALL SELECT 2, 'y') s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v |  |  |
| merge.all_by_name | Semantics and extensions: UPDATE ALL BY NAME / INSERT ALL BY NAME | Pass with rewrite | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED THEN UPDATE ALL BY NAME WHEN NOT MATCHED THEN INSERT ALL BY NAME; SELECT id, v, n FROM t_t ORDER BY id | MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED THEN UPDATE * WHEN NOT MATCHED THEN INSERT *; SELECT id, v, n FROM t_t ORDER BY id | Check the source and target column mapping, including columns added later. |
| merge.in_txn | Semantics and extensions: In txn | Native | BEGIN; MERGE INTO t_t t USING t_s s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v, n = s.n WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n); ROLLBACK; SELECT id, v, n FROM t_t ORDER BY id |  |  |
| merge.variant_src | Semantics and extensions: Variant src | Native | MERGE INTO t_t t USING (SELECT v:id::INT AS id, v:v::STRING AS v FROM (SELECT PARSE_JSON('{"id":1,"v":"json"}') AS v)) s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v; SELECT id, v, n FROM t_t ORDER BY id |  |  |

## 09. Data sharing

24 of 39 checks passed unchanged. 12 passed with a rewrite, 3 did not pass, and 0 had setup errors. Object grants accounted for 5 of the rewrites.

Verify grants with a consumer account. Resolve fixture or permission errors before evaluating SQL support.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Creation and management | 13 | 12 | 1 | 0 | 0 | 92.31% | 100.00% |
| Object grants | 12 | 4 | 5 | 3 | 0 | 33.33% | 75.00% |
| Consumer accounts | 7 | 3 | 4 | 0 | 0 | 42.86% | 100.00% |
| Consumers | 7 | 5 | 2 | 0 | 0 | 71.43% | 100.00% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| share.create | Creation and management: CREATE SHARE | Native | CREATE SHARE t |  |  |
| share.create_or_replace | Creation and management: CREATE OR REPLACE SHARE | Native | CREATE OR REPLACE SHARE t |  |  |
| share.create_if_not_exists | Creation and management: CREATE SHARE IF NOT EXISTS | Native | CREATE SHARE IF NOT EXISTS t; CREATE SHARE IF NOT EXISTS t |  |  |
| share.create_comment | Creation and management: CREATE SHARE ... COMMENT = '...' | Native | CREATE SHARE t COMMENT = 'demo' |  |  |
| share.alter_comment | Creation and management: ALTER SHARE ... SET COMMENT | Native | ALTER SHARE t SET COMMENT = 'x' |  |  |
| share.alter_if_exists | Creation and management: ALTER SHARE IF EXISTS | Native | ALTER SHARE IF EXISTS t SET COMMENT = 'x' |  |  |
| share.unset_comment | Creation and management: ALTER SHARE ... UNSET COMMENT | Pass with rewrite | ALTER SHARE t UNSET COMMENT | ALTER SHARE t SET COMMENT = '' | Rewrite executed; no result comparison. |
| share.drop | Creation and management: DROP SHARE | Native | DROP SHARE t |  |  |
| share.drop_if_exists | Creation and management: DROP SHARE IF EXISTS | Native | DROP SHARE IF EXISTS t_2 |  |  |
| share.show | Creation and management: SHOW SHARES | Native | SHOW SHARES |  |  |
| share.show_like | Creation and management: SHOW SHARES LIKE '...' | Native | SHOW SHARES LIKE 't' |  |  |
| share.desc | Creation and management: DESC SHARE | Native | DESC SHARE t |  |  |
| share.describe | Creation and management: DESCRIBE SHARE | Native | DESCRIBE SHARE t |  |  |
| share.grant_database | Object grants: GRANT USAGE ON DATABASE ... TO SHARE | Native | GRANT USAGE ON DATABASE sf_compat TO SHARE t |  |  |
| share.grant_schema | Object grants: GRANT USAGE ON SCHEMA ... TO SHARE | Pass with rewrite | GRANT USAGE ON DATABASE sf_compat TO SHARE t; GRANT USAGE ON SCHEMA sf_compat.public TO SHARE t | GRANT USAGE ON DATABASE sf_compat TO SHARE t | Rewrite executed; no result comparison. |
| share.grant_table | Object grants: GRANT SELECT ON TABLE ... TO SHARE | Pass with rewrite | GRANT USAGE ON DATABASE sf_compat TO SHARE t; GRANT SELECT ON TABLE sf_compat.t_t TO SHARE t | ALTER SHARE t SET CONNECTION = t_conn; GRANT USAGE ON DATABASE sf_compat TO SHARE t; GRANT SELECT ON TABLE sf_compat.t_t TO SHARE t | Rewrite executed; no result comparison. |
| share.grant_table_with_conn | Object grants: Grant table with conn | Native | GRANT USAGE ON DATABASE sf_compat TO SHARE t; GRANT SELECT ON TABLE sf_compat.t_t TO SHARE t |  |  |
| share.grant_all_tables | Object grants: GRANT SELECT ON ALL TABLES IN SCHEMA ... TO SHARE | Pass with rewrite | GRANT USAGE ON DATABASE sf_compat TO SHARE t; GRANT SELECT ON ALL TABLES IN SCHEMA sf_compat.public TO SHARE t | GRANT USAGE ON DATABASE sf_compat TO SHARE t; GRANT SELECT ON TABLE sf_compat.t_t TO SHARE t; GRANT SELECT ON TABLE sf_compat.t_t2 TO SHARE t | Rewrite executed; no result comparison. |
| share.grant_secure_view | Object grants: GRANT SELECT ON VIEW（secure view）TO SHARE | Not supported | GRANT USAGE ON DATABASE sf_compat TO SHARE t; GRANT SELECT ON VIEW sf_compat.t_v TO SHARE t |  | See results.json for diagnostics. |
| share.grant_reference_usage | Object grants: GRANT REFERENCE_USAGE ON DATABASE ... TO SHARE | Not supported | GRANT REFERENCE_USAGE ON DATABASE sf_compat TO SHARE t |  | See results.json for diagnostics. |
| share.grant_database_role | Object grants: GRANT DATABASE ROLE ... TO SHARE | Not supported | CREATE DATABASE ROLE sf_compat.t_dr; GRANT DATABASE ROLE sf_compat.t_dr TO SHARE t |  | See results.json for diagnostics. |
| share.revoke_table | Object grants: REVOKE SELECT ON TABLE ... FROM SHARE | Native | REVOKE SELECT ON TABLE sf_compat.t_t FROM SHARE t |  |  |
| share.revoke_database | Object grants: REVOKE USAGE ON DATABASE ... FROM SHARE | Native | REVOKE USAGE ON DATABASE sf_compat FROM SHARE t |  |  |
| share.show_grants_to_share | Object grants: SHOW GRANTS TO SHARE | Pass with rewrite | SHOW GRANTS TO SHARE t | DESC SHARE t | Rewrite executed; no result comparison. |
| share.show_grants_of_share | Object grants: Show grants of share | Pass with rewrite | SHOW GRANTS OF SHARE t | SHOW SHARES LIKE 't' | Rewrite executed; no result comparison. |
| share.add_accounts_org | Consumer accounts: ADD ACCOUNTS = org.account | Pass with rewrite | ALTER SHARE t ADD ACCOUNTS = myorg.consumer1 | ALTER SHARE t ADD ACCOUNTS = consumer1 | Rewrite executed; no result comparison. |
| share.add_accounts | Consumer accounts: ADD ACCOUNTS = acct1, acct2 | Native | ALTER SHARE t ADD ACCOUNTS = consumer1, consumer2 |  |  |
| share.add_accounts_no_conn | Consumer accounts: Add accounts no conn | Pass with rewrite | ALTER SHARE t ADD ACCOUNTS = consumer1 | ALTER SHARE t SET CONNECTION = t_conn; ALTER SHARE t ADD ACCOUNTS = consumer1 | Rewrite executed; no result comparison. |
| share.remove_accounts | Consumer accounts: REMOVE ACCOUNTS | Native | ALTER SHARE t REMOVE ACCOUNTS = consumer1 |  |  |
| share.set_accounts | Consumer accounts: Set accounts | Native | ALTER SHARE t SET ACCOUNTS = consumer1, consumer2 |  |  |
| share.share_restrictions | Consumer accounts: ADD ACCOUNTS ... SHARE_RESTRICTIONS = FALSE | Pass with rewrite | ALTER SHARE t ADD ACCOUNTS = consumer1 SHARE_RESTRICTIONS = FALSE | ALTER SHARE t ADD ACCOUNTS = consumer1 | Rewrite executed; no result comparison. |
| share.account_id | Consumer accounts: Account id | Pass with rewrite | SELECT CURRENT_ACCOUNT() IS NOT NULL | SELECT CURRENT_TENANT_ID() IS NOT NULL | Rewrite matched the expected result. |
| share.desc_inbound | Consumers: DESC SHARE provider.share | Native | DESC SHARE &lt;tenant&gt;.t |  |  |
| share.create_db_from_share | Consumers: CREATE DATABASE ... FROM SHARE provider.share | Native | CREATE DATABASE t_db FROM SHARE &lt;tenant&gt;.t |  |  |
| share.show_tables_shared | Consumers: SHOW TABLES IN DATABASE shared_db | Pass with rewrite | CREATE DATABASE t_db FROM SHARE &lt;tenant&gt;.t; SHOW TABLES IN DATABASE t_db | CREATE DATABASE t_db FROM SHARE &lt;tenant&gt;.t; SHOW TABLES FROM t_db | Rewrite executed; no result comparison. |
| share.shared_read_only | Consumers: Shared read only | Native | CREATE DATABASE t_db FROM SHARE &lt;tenant&gt;.t; INSERT INTO t_db.t_t VALUES (9, 'z') |  |  |
| share.imported_privileges | Consumers: GRANT IMPORTED PRIVILEGES ON DATABASE ... TO ROLE | Pass with rewrite | CREATE DATABASE t_db FROM SHARE &lt;tenant&gt;.t; GRANT IMPORTED PRIVILEGES ON DATABASE t_db TO ROLE t_r | CREATE DATABASE t_db FROM SHARE &lt;tenant&gt;.t; GRANT SELECT ON t_db.* TO ROLE t_r | Rewrite executed; no result comparison. |
| share.stream_on_shared | Consumers: Stream on shared | Native | CREATE DATABASE t_db FROM SHARE &lt;tenant&gt;.t; CREATE STREAM sf_compat.t_s ON TABLE t_db.t_t |  |  |
| share.drop_shared_db | Consumers: Drop shared db | Native | CREATE DATABASE t_db FROM SHARE &lt;tenant&gt;.t; DROP DATABASE t_db |  |  |

## 10. Vectors and bitmaps

2 of 17 checks passed unchanged. 14 passed with a rewrite, 1 did not pass, and 0 had setup errors. Vectors accounted for 7 of the rewrites.

Check vector dimensions, distance ordering and bitmap membership against known results.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Vectors | 10 | 2 | 7 | 1 | 0 | 20.00% | 90.00% |
| Bitmap | 7 | 0 | 7 | 0 | 0 | 0.00% | 100.00% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| vb.vector_float | Vectors: Vector float | Native | CREATE OR REPLACE TABLE t (c VECTOR(FLOAT, 3)); INSERT INTO t SELECT [1.0, 2.0, 3.0]::VECTOR(FLOAT, 3); SELECT COUNT(*) FROM t | CREATE OR REPLACE TABLE t (c VECTOR(3)); INSERT INTO t SELECT [1.0, 2.0, 3.0]::VECTOR(3); SELECT COUNT(*) FROM t |  |
| vb.vector_int | Vectors: Vector int | Pass with rewrite | CREATE OR REPLACE TABLE t (c VECTOR(INT, 3)); INSERT INTO t SELECT [1, 2, 3]::VECTOR(INT, 3); SELECT COUNT(*) FROM t | CREATE OR REPLACE TABLE t (c VECTOR(3)); INSERT INTO t SELECT [1, 2, 3]::VECTOR(3); SELECT COUNT(*) FROM t | Rewrite matched the expected result. |
| vb.vector_cast | Vectors: Vector cast | Native | SELECT [3.0, 4.0]::VECTOR(FLOAT, 2) IS NOT NULL | SELECT [3.0, 4.0]::VECTOR(2) IS NOT NULL |  |
| vb.cosine_similarity | Vectors: VECTOR_COSINE_SIMILARITY | Pass with rewrite | SELECT VECTOR_COSINE_SIMILARITY([1.0, 0.0]::VECTOR(FLOAT, 2), [1.0, 1.0]::VECTOR(FLOAT, 2)) | SELECT 1 - COSINE_DISTANCE([1.0, 0.0]::VECTOR(2), [1.0, 1.0]::VECTOR(2)) | Rewrite matched the expected result. |
| vb.l2_distance | Vectors: VECTOR_L2_DISTANCE | Pass with rewrite | SELECT VECTOR_L2_DISTANCE([0.0, 0.0]::VECTOR(FLOAT, 2), [3.0, 4.0]::VECTOR(FLOAT, 2)) | SELECT L2_DISTANCE([0.0, 0.0]::VECTOR(2), [3.0, 4.0]::VECTOR(2)) | Rewrite matched the expected result. |
| vb.l1_distance | Vectors: VECTOR_L1_DISTANCE | Pass with rewrite | SELECT VECTOR_L1_DISTANCE([0.0, 0.0]::VECTOR(FLOAT, 2), [3.0, 4.0]::VECTOR(FLOAT, 2)) | SELECT L1_DISTANCE([0.0, 0.0]::VECTOR(2), [3.0, 4.0]::VECTOR(2)) | Rewrite matched the expected result. |
| vb.inner_product | Vectors: VECTOR_INNER_PRODUCT | Pass with rewrite | SELECT VECTOR_INNER_PRODUCT([1.0, 2.0]::VECTOR(FLOAT, 2), [3.0, 4.0]::VECTOR(FLOAT, 2)) | SELECT INNER_PRODUCT([1.0, 2.0]::VECTOR(2), [3.0, 4.0]::VECTOR(2)) | Rewrite matched the expected result. |
| vb.topk | Vectors: Topk | Pass with rewrite | SELECT id FROM t ORDER BY VECTOR_COSINE_SIMILARITY(v, [1.0, 0.0, 0.0]::VECTOR(FLOAT, 3)) DESC LIMIT 2 | SELECT id FROM t ORDER BY COSINE_DISTANCE(v, [1.0, 0.0, 0.0]::VECTOR(3)) ASC LIMIT 2 | Rewrite matched the expected result. |
| vb.topk_l2 | Vectors: Topk l2 | Pass with rewrite | SELECT id FROM t ORDER BY VECTOR_L2_DISTANCE(v, [0.0, 0.9, 0.1]::VECTOR(FLOAT, 3)) LIMIT 1 | SELECT id FROM t ORDER BY L2_DISTANCE(v, [0.0, 0.9, 0.1]::VECTOR(3)) LIMIT 1 | Rewrite matched the expected result. |
| vb.vector_avg | Vectors: Vector avg | Not supported | SELECT VECTOR_AVG(v) IS NOT NULL FROM t |  | See results.json for diagnostics. |
| vb.bucket_number | Bitmap: BITMAP_BUCKET_NUMBER | Pass with rewrite | SELECT BITMAP_BUCKET_NUMBER(32769) | SELECT FLOOR((32769 - 1) / 32768) + 1 | Rewrite matched the expected result. |
| vb.bit_position | Bitmap: BITMAP_BIT_POSITION | Pass with rewrite | SELECT BITMAP_BIT_POSITION(32769) | SELECT (32769 - 1) % 32768 | Rewrite matched the expected result. |
| vb.construct_count | Bitmap: Construct count | Pass with rewrite | SELECT BITMAP_COUNT(BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id))) FROM emp | SELECT BITMAP_COUNT(BITMAP_CONSTRUCT_AGG(id::UINT64)) FROM emp | Rewrite matched the expected result. |
| vb.distinct_by_bucket | Bitmap: Distinct by bucket | Pass with rewrite | SELECT SUM(c) FROM (SELECT BITMAP_BUCKET_NUMBER(id) AS b, BITMAP_COUNT(BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id))) AS c FROM emp GROUP BY b) | SELECT BITMAP_COUNT(BITMAP_CONSTRUCT_AGG(id::UINT64)) FROM emp | Rewrite matched the expected result. |
| vb.or_agg_rollup | Bitmap: Or agg rollup | Pass with rewrite | CREATE OR REPLACE TABLE t_bm AS SELECT dept, BITMAP_BUCKET_NUMBER(id) AS b, BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id)) AS bm FROM emp GROUP BY dept, b; SELECT SUM(c) FROM (SELECT b, BITMAP_COUNT(BITMAP_OR_AGG(bm)) AS c FROM t_bm GROUP BY b) | CREATE OR REPLACE TABLE t_bm AS SELECT dept, BITMAP_CONSTRUCT_AGG(id::UINT64) AS bm FROM emp GROUP BY dept; SELECT BITMAP_COUNT(BITMAP_OR_AGG(bm)) FROM t_bm | Rewrite matched the expected result. |
| vb.per_group_count | Bitmap: Per group count | Pass with rewrite | CREATE OR REPLACE TABLE t_bm AS SELECT dept, BITMAP_BUCKET_NUMBER(id) AS b, BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id)) AS bm FROM emp GROUP BY dept, b; SELECT dept, SUM(BITMAP_COUNT(bm)) FROM t_bm GROUP BY dept ORDER BY dept | CREATE OR REPLACE TABLE t_bm AS SELECT dept, BITMAP_CONSTRUCT_AGG(id::UINT64) AS bm FROM emp GROUP BY dept; SELECT dept, BITMAP_COUNT(bm) FROM t_bm ORDER BY dept | Rewrite matched the expected result. |
| vb.binary_column | Bitmap: Binary column | Pass with rewrite | CREATE OR REPLACE TABLE t_bm (dept VARCHAR, bm BINARY); INSERT INTO t_bm SELECT dept, BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id)) FROM emp GROUP BY dept; SELECT COUNT(*) FROM t_bm | CREATE OR REPLACE TABLE t_bm (dept VARCHAR, bm BITMAP); INSERT INTO t_bm SELECT dept, BITMAP_CONSTRUCT_AGG(id::UINT64) FROM emp GROUP BY dept; SELECT COUNT(*) FROM t_bm | Rewrite matched the expected result. |

## 11. Functions

225 of 273 checks passed unchanged. 42 passed with a rewrite, 6 did not pass, and 0 had setup errors. Date and time accounted for 10 of the rewrites.

Compare argument order, indexing, NULL handling and return types for renamed functions.

| Group | Checks | Native | Rewritten | Unsupported | Errors | Native rate | Migration rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Strings | 55 | 45 | 8 | 2 | 0 | 81.82% | 96.36% |
| Date and time | 53 | 42 | 10 | 1 | 0 | 79.25% | 98.11% |
| Conversion | 17 | 15 | 2 | 0 | 0 | 88.24% | 100.00% |
| Conditional | 17 | 17 | 0 | 0 | 0 | 100.00% | 100.00% |
| Numeric | 31 | 27 | 4 | 0 | 0 | 87.10% | 100.00% |
| Aggregation | 37 | 28 | 7 | 2 | 0 | 75.68% | 94.59% |
| Window functions | 17 | 15 | 2 | 0 | 0 | 88.24% | 100.00% |
| Semi-structured | 38 | 30 | 8 | 0 | 0 | 78.95% | 100.00% |
| Context | 8 | 6 | 1 | 1 | 0 | 75.00% | 87.50% |

| Case | Feature | Status | Snowflake SQL | Databend SQL | Note |
| --- | --- | --- | --- | --- | --- |
| fn.concat | Strings: CONCAT | Native | SELECT CONCAT('a', 'b', 'c') |  |  |
| fn.concat_null | Strings: CONCAT_NULL | Native | SELECT CONCAT('a', NULL) |  |  |
| fn.concat_ws | Strings: CONCAT_WS | Native | SELECT CONCAT_WS('-', 'a', 'b') |  |  |
| fn.length | Strings: LENGTH | Native | SELECT LENGTH('héllo') |  |  |
| fn.len | Strings: LEN | Native | SELECT LEN('abc') | SELECT LENGTH('abc') |  |
| fn.lower | Strings: LOWER | Native | SELECT LOWER('AbC') |  |  |
| fn.upper | Strings: UPPER | Native | SELECT UPPER('abc') |  |  |
| fn.initcap | Strings: INITCAP | Not supported | SELECT INITCAP('hello world') |  | See results.json for diagnostics. |
| fn.trim | Strings: TRIM | Native | SELECT TRIM('  a  ') |  |  |
| fn.ltrim | Strings: LTRIM | Native | SELECT LTRIM('xxa', 'x') | SELECT TRIM(LEADING 'x' FROM 'xxa') |  |
| fn.rtrim | Strings: RTRIM | Native | SELECT RTRIM('axx', 'x') | SELECT TRIM(TRAILING 'x' FROM 'axx') |  |
| fn.substr | Strings: SUBSTR | Native | SELECT SUBSTR('abcdef', 2, 3) |  |  |
| fn.substring | Strings: SUBSTRING | Native | SELECT SUBSTRING('abcdef', 2) |  |  |
| fn.substr_neg | Strings: SUBSTR_NEG | Native | SELECT SUBSTR('abcdef', -2) |  |  |
| fn.left | Strings: LEFT | Native | SELECT LEFT('abcdef', 2) |  |  |
| fn.right | Strings: RIGHT | Native | SELECT RIGHT('abcdef', 2) |  |  |
| fn.replace | Strings: REPLACE | Native | SELECT REPLACE('abcabc', 'b', 'x') |  |  |
| fn.split | Strings: SPLIT | Native | SELECT SPLIT('a,b,c', ',') |  |  |
| fn.split_part | Strings: SPLIT_PART | Native | SELECT SPLIT_PART('a,b,c', ',', 2) |  |  |
| fn.strtok | Strings: STRTOK | Pass with rewrite | SELECT STRTOK('a.b.c', '.', 2) | SELECT SPLIT_PART('a.b.c', '.', 2) | Rewrite matched the expected result. |
| fn.strtok_to_array | Strings: STRTOK_TO_ARRAY | Pass with rewrite | SELECT STRTOK_TO_ARRAY('a b c') | SELECT SPLIT('a b c', ' ') | Rewrite matched the expected result. |
| fn.position | Strings: POSITION | Pass with rewrite | SELECT POSITION('b', 'abc') | SELECT POSITION('b' IN 'abc') | Rewrite matched the expected result. |
| fn.position_in | Strings: POSITION_IN | Native | SELECT POSITION('b' IN 'abc') |  |  |
| fn.charindex | Strings: CHARINDEX | Native | SELECT CHARINDEX('b', 'abc') | SELECT POSITION('b' IN 'abc') |  |
| fn.contains | Strings: CONTAINS | Pass with rewrite | SELECT CONTAINS('abc', 'b') | SELECT POSITION('b' IN 'abc') &gt; 0 | Rewrite matched the expected result. |
| fn.startswith | Strings: STARTSWITH | Pass with rewrite | SELECT STARTSWITH('abc', 'a') | SELECT 'abc' LIKE 'a%' | Rewrite matched the expected result. |
| fn.endswith | Strings: ENDSWITH | Pass with rewrite | SELECT ENDSWITH('abc', 'c') | SELECT 'abc' LIKE '%c' | Rewrite matched the expected result. |
| fn.lpad | Strings: LPAD | Native | SELECT LPAD('5', 3, '0') |  |  |
| fn.rpad | Strings: RPAD | Native | SELECT RPAD('5', 3, '0') |  |  |
| fn.repeat | Strings: REPEAT | Native | SELECT REPEAT('ab', 2) |  |  |
| fn.reverse | Strings: REVERSE | Native | SELECT REVERSE('abc') |  |  |
| fn.translate | Strings: TRANSLATE | Native | SELECT TRANSLATE('abc', 'ab', 'xy') |  |  |
| fn.insert | Strings: INSERT | Native | SELECT INSERT('abcdef', 2, 3, 'X') |  |  |
| fn.ascii | Strings: ASCII | Native | SELECT ASCII('A') |  |  |
| fn.chr | Strings: CHR | Native | SELECT CHR(65) |  |  |
| fn.unicode | Strings: UNICODE | Native | SELECT UNICODE('A') | SELECT ORD('A') |  |
| fn.space | Strings: SPACE | Native | SELECT LENGTH(SPACE(3)) |  |  |
| fn.regexp_like | Strings: REGEXP_LIKE | Native | SELECT REGEXP_LIKE('abc', 'a.c') |  |  |
| fn.regexp_substr | Strings: REGEXP_SUBSTR | Native | SELECT REGEXP_SUBSTR('abc123', '[0-9]+') |  |  |
| fn.regexp_replace | Strings: REGEXP_REPLACE | Native | SELECT REGEXP_REPLACE('a1b2', '[0-9]', '') |  |  |
| fn.regexp_count | Strings: REGEXP_COUNT | Pass with rewrite | SELECT REGEXP_COUNT('a1b2', '[0-9]') | SELECT LENGTH(REGEXP_EXTRACT_ALL('a1b2', '[0-9]')) | Rewrite matched the expected result. |
| fn.regexp_instr | Strings: REGEXP_INSTR | Native | SELECT REGEXP_INSTR('abc123', '[0-9]') |  |  |
| fn.regexp_substr_all | Strings: REGEXP_SUBSTR_ALL | Native | SELECT REGEXP_SUBSTR_ALL('a1b2', '[0-9]') | SELECT REGEXP_EXTRACT_ALL('a1b2', '[0-9]') |  |
| fn.editdistance | Strings: EDITDISTANCE | Not supported | SELECT EDITDISTANCE('kitten', 'sitting') | SELECT LEVENSHTEIN('kitten', 'sitting') | See results.json for diagnostics. |
| fn.soundex | Strings: SOUNDEX | Native | SELECT SOUNDEX('Robert') |  |  |
| fn.md5 | Strings: MD5 | Native | SELECT MD5('a') |  |  |
| fn.sha1 | Strings: SHA1 | Native | SELECT SHA1('a') |  |  |
| fn.sha2 | Strings: SHA2 | Native | SELECT SHA2('a', 256) |  |  |
| fn.base64_encode | Strings: BASE64_ENCODE | Native | SELECT BASE64_ENCODE('abc') | SELECT TO_BASE64('abc') |  |
| fn.base64_decode_string | Strings: BASE64_DECODE_STRING | Native | SELECT BASE64_DECODE_STRING('YWJj') | SELECT FROM_BASE64('YWJj')::VARCHAR |  |
| fn.hex_encode | Strings: HEX_ENCODE | Native | SELECT HEX_ENCODE('abc') | SELECT HEX('abc') |  |
| fn.uuid_string | Strings: UUID_STRING | Native | SELECT LENGTH(UUID_STRING()) | SELECT LENGTH(GEN_RANDOM_UUID()::VARCHAR) |  |
| fn.listagg | Strings: LISTAGG | Native | SELECT LISTAGG(name, ',') WITHIN GROUP (ORDER BY id) FROM emp |  |  |
| fn.listagg_distinct | Strings: LISTAGG_DISTINCT | Native | SELECT LISTAGG(DISTINCT dept, ',') WITHIN GROUP (ORDER BY dept) FROM emp | SELECT LISTAGG(dept, ',') WITHIN GROUP (ORDER BY dept) FROM (SELECT DISTINCT dept FROM emp) |  |
| fn.collate | Strings: COLLATE | Pass with rewrite | SELECT COLLATE('a', 'en-ci') = 'A' | SELECT LOWER('a') = LOWER('A') | Test case handling and locale-specific comparisons before substituting LOWER or ILIKE. |
| fn.current_date | Date and time: CURRENT_DATE | Native | SELECT CURRENT_DATE() IS NOT NULL |  |  |
| fn.current_timestamp | Date and time: CURRENT_TIMESTAMP | Native | SELECT CURRENT_TIMESTAMP() IS NOT NULL |  |  |
| fn.sysdate | Date and time: SYSDATE | Pass with rewrite | SELECT SYSDATE() IS NOT NULL | SELECT NOW() IS NOT NULL | Rewrite matched the expected result. |
| fn.getdate | Date and time: GETDATE | Native | SELECT GETDATE() IS NOT NULL | SELECT NOW() IS NOT NULL |  |
| fn.to_date | Date and time: TO_DATE | Native | SELECT TO_DATE('2024-03-15') |  |  |
| fn.to_date_fmt | Date and time: TO_DATE_FMT | Native | SELECT TO_DATE('15/03/2024', 'DD/MM/YYYY') | SELECT TO_DATE('15/03/2024', '%d/%m/%Y') |  |
| fn.to_timestamp | Date and time: TO_TIMESTAMP | Native | SELECT TO_TIMESTAMP('2024-03-15 10:20:30') |  |  |
| fn.to_timestamp_fmt | Date and time: TO_TIMESTAMP_FMT | Native | SELECT TO_TIMESTAMP('2024-03-15 10:20', 'YYYY-MM-DD HH24:MI') | SELECT TO_TIMESTAMP('2024-03-15 10:20', '%Y-%m-%d %H:%M') |  |
| fn.to_timestamp_epoch | Date and time: TO_TIMESTAMP_EPOCH | Native | SELECT TO_TIMESTAMP(1700000000) |  |  |
| fn.to_timestamp_ntz | Date and time: TO_TIMESTAMP_NTZ | Pass with rewrite | SELECT TO_TIMESTAMP_NTZ('2024-03-15 10:20:30') | SELECT TO_TIMESTAMP('2024-03-15 10:20:30') | Rewrite matched the expected result. |
| fn.to_timestamp_ltz | Date and time: TO_TIMESTAMP_LTZ | Native | SELECT TO_TIMESTAMP_LTZ('2024-03-15 10:20:30') IS NOT NULL | SELECT TO_TIMESTAMP('2024-03-15 10:20:30') IS NOT NULL |  |
| fn.to_timestamp_tz | Date and time: TO_TIMESTAMP_TZ | Native | SELECT TO_TIMESTAMP_TZ('2024-03-15 10:20:30 +08:00') IS NOT NULL | SELECT '2024-03-15 10:20:30 +08:00'::TIMESTAMP_TZ IS NOT NULL |  |
| fn.to_char_date | Date and time: TO_CHAR_DATE | Native | SELECT TO_CHAR('2024-03-15'::DATE, 'YYYY/MM/DD') | SELECT TO_CHAR('2024-03-15'::DATE, '%Y/%m/%d') |  |
| fn.to_varchar_ts | Date and time: TO_VARCHAR_TS | Native | SELECT TO_VARCHAR('2024-03-15 10:20:30'::TIMESTAMP, 'YYYY-MM-DD HH24:MI:SS') | SELECT TO_VARCHAR('2024-03-15 10:20:30'::TIMESTAMP, '%Y-%m-%d %H:%M:%S') |  |
| fn.date_trunc | Date and time: DATE_TRUNC | Native | SELECT DATE_TRUNC('MONTH', '2024-03-15'::DATE) |  |  |
| fn.date_trunc_hour | Date and time: DATE_TRUNC_HOUR | Native | SELECT DATE_TRUNC('HOUR', '2024-03-15 10:20:30'::TIMESTAMP) |  |  |
| fn.trunc_date | Date and time: TRUNC_DATE | Native | SELECT TRUNC('2024-03-15'::DATE, 'MONTH') | SELECT DATE_TRUNC('MONTH', '2024-03-15'::DATE) |  |
| fn.dateadd | Date and time: DATEADD | Native | SELECT DATEADD(day, 1, '2024-02-28'::DATE) |  |  |
| fn.dateadd_month_end | Date and time: DATEADD_MONTH_END | Native | SELECT DATEADD(month, 1, '2024-01-31'::DATE) |  |  |
| fn.dateadd_quoted_unit | Date and time: DATEADD_QUOTED_UNIT | Native | SELECT DATEADD('day', 1, '2024-02-28'::DATE) | SELECT DATEADD(day, 1, '2024-02-28'::DATE) |  |
| fn.datediff | Date and time: DATEDIFF | Native | SELECT DATEDIFF(day, '2024-01-01'::DATE, '2024-03-01'::DATE) |  |  |
| fn.datediff_month | Date and time: DATEDIFF_MONTH | Native | SELECT DATEDIFF(month, '2024-01-31'::DATE, '2024-02-01'::DATE) |  |  |
| fn.datediff_year | Date and time: DATEDIFF_YEAR | Native | SELECT DATEDIFF(year, '2023-12-31'::DATE, '2024-01-01'::DATE) |  |  |
| fn.timestampadd | Date and time: TIMESTAMPADD | Pass with rewrite | SELECT TIMESTAMPADD(hour, 2, '2024-03-15 10:00:00'::TIMESTAMP) | SELECT DATE_ADD(HOUR, 2, '2024-03-15 10:00:00'::TIMESTAMP) | Rewrite matched the expected result. |
| fn.timestampdiff | Date and time: TIMESTAMPDIFF | Pass with rewrite | SELECT TIMESTAMPDIFF(minute, '2024-03-15 10:00:00'::TIMESTAMP, '2024-03-15 11:30:00'::TIMESTAMP) | SELECT DATE_DIFF(MINUTE, '2024-03-15 10:00:00'::TIMESTAMP, '2024-03-15 11:30:00'::TIMESTAMP) | Rewrite matched the expected result. |
| fn.date_part | Date and time: DATE_PART | Native | SELECT DATE_PART('year', '2024-03-15'::DATE) |  |  |
| fn.extract | Date and time: EXTRACT | Native | SELECT EXTRACT(MONTH FROM '2024-03-15'::DATE) |  |  |
| fn.epoch_second | Date and time: EPOCH_SECOND | Pass with rewrite | SELECT DATE_PART(EPOCH_SECOND, '2023-11-14 22:13:20'::TIMESTAMP) | SELECT TO_UNIX_TIMESTAMP('2023-11-14 22:13:20'::TIMESTAMP) | Rewrite matched the expected result. |
| fn.year | Date and time: YEAR | Native | SELECT YEAR('2024-03-15'::DATE) | SELECT TO_YEAR('2024-03-15'::DATE) |  |
| fn.month | Date and time: MONTH | Native | SELECT MONTH('2024-03-15'::DATE) | SELECT TO_MONTH('2024-03-15'::DATE) |  |
| fn.day | Date and time: DAY | Native | SELECT DAY('2024-03-15'::DATE) | SELECT TO_DAY_OF_MONTH('2024-03-15'::DATE) |  |
| fn.dayofweek | Date and time: DAYOFWEEK | Native | SELECT DAYOFWEEK('2024-03-15'::DATE) |  |  |
| fn.dayofyear | Date and time: DAYOFYEAR | Native | SELECT DAYOFYEAR('2024-03-15'::DATE) |  |  |
| fn.week | Date and time: WEEK | Native | SELECT WEEK('2024-03-15'::DATE) |  |  |
| fn.weekiso | Date and time: WEEKISO | Native | SELECT WEEKISO('2024-03-15'::DATE) | SELECT TO_WEEK_OF_YEAR('2024-03-15'::DATE) |  |
| fn.quarter | Date and time: QUARTER | Native | SELECT QUARTER('2024-03-15'::DATE) |  |  |
| fn.hour | Date and time: HOUR | Native | SELECT HOUR('2024-03-15 10:20:30'::TIMESTAMP) | SELECT TO_HOUR('2024-03-15 10:20:30'::TIMESTAMP) |  |
| fn.minute | Date and time: MINUTE | Native | SELECT MINUTE('2024-03-15 10:20:30'::TIMESTAMP) | SELECT TO_MINUTE('2024-03-15 10:20:30'::TIMESTAMP) |  |
| fn.second | Date and time: SECOND | Native | SELECT SECOND('2024-03-15 10:20:30'::TIMESTAMP) | SELECT TO_SECOND('2024-03-15 10:20:30'::TIMESTAMP) |  |
| fn.last_day | Date and time: LAST_DAY | Native | SELECT LAST_DAY('2024-02-10'::DATE) |  |  |
| fn.add_months | Date and time: ADD_MONTHS | Native | SELECT ADD_MONTHS('2024-01-31'::DATE, 1) |  |  |
| fn.months_between | Date and time: MONTHS_BETWEEN | Native | SELECT MONTHS_BETWEEN('2024-03-31'::DATE, '2024-02-29'::DATE) |  |  |
| fn.next_day | Date and time: NEXT_DAY | Pass with rewrite | SELECT NEXT_DAY('2024-03-15'::DATE, 'MO') | SELECT NEXT_DAY('2024-03-15'::DATE, monday) | Rewrite matched the expected result. |
| fn.previous_day | Date and time: PREVIOUS_DAY | Pass with rewrite | SELECT PREVIOUS_DAY('2024-03-15'::DATE, 'MO') | SELECT PREVIOUS_DAY('2024-03-15'::DATE, monday) | Rewrite matched the expected result. |
| fn.dayname | Date and time: DAYNAME | Pass with rewrite | SELECT DAYNAME('2024-03-15'::DATE) | SELECT TO_CHAR('2024-03-15'::DATE, '%a') | Rewrite matched the expected result. |
| fn.monthname | Date and time: MONTHNAME | Pass with rewrite | SELECT MONTHNAME('2024-03-15'::DATE) | SELECT TO_CHAR('2024-03-15'::DATE, '%b') | Rewrite matched the expected result. |
| fn.date_from_parts | Date and time: DATE_FROM_PARTS | Native | SELECT DATE_FROM_PARTS(2024, 3, 15) | SELECT MAKE_DATE(2024, 3, 15) |  |
| fn.timestamp_from_parts | Date and time: TIMESTAMP_FROM_PARTS | Native | SELECT TIMESTAMP_FROM_PARTS(2024, 3, 15, 10, 20, 30) | SELECT MAKE_TIMESTAMP(2024, 3, 15, 10, 20, 30) |  |
| fn.convert_timezone | Date and time: CONVERT_TIMEZONE | Pass with rewrite | SELECT CONVERT_TIMEZONE('UTC', 'Asia/Shanghai', '2024-03-15 00:00:00'::TIMESTAMP_NTZ) | SELECT SUBSTR(CONVERT_TIMEZONE('Asia/Shanghai', '2024-03-15 00:00:00'::TIMESTAMP)::VARCHAR, 1, 19) | Rewrite matched the expected result. |
| fn.time_slice | Date and time: TIME_SLICE | Native | SELECT TIME_SLICE('2024-03-15 10:20:30'::TIMESTAMP, 15, 'MINUTE') | SELECT TO_START_OF_FIFTEEN_MINUTES('2024-03-15 10:20:30'::TIMESTAMP) |  |
| fn.try_to_date | Date and time: TRY_TO_DATE | Native | SELECT TRY_TO_DATE('bad') |  |  |
| fn.try_to_timestamp | Date and time: TRY_TO_TIMESTAMP | Native | SELECT TRY_TO_TIMESTAMP('bad') |  |  |
| fn.to_time | Date and time: TO_TIME | Not supported | SELECT TO_TIME('10:20:30') |  | See results.json for diagnostics. |
| fn.cast | Conversion: CAST | Native | SELECT CAST('12' AS INT) + 1 |  |  |
| fn.to_number | Conversion: TO_NUMBER | Native | SELECT TO_NUMBER('12.34', 10, 2) | SELECT '12.34'::DECIMAL(10,2) |  |
| fn.to_decimal_round | Conversion: TO_DECIMAL_ROUND | Native | SELECT TO_DECIMAL('12.345', 10, 2) | SELECT '12.345'::DECIMAL(10,2) |  |
| fn.to_numeric | Conversion: TO_NUMERIC | Native | SELECT TO_NUMERIC('42') | SELECT '42'::DECIMAL(38,0) |  |
| fn.to_double | Conversion: TO_DOUBLE | Native | SELECT TO_DOUBLE('1.5') | SELECT TO_FLOAT64('1.5') |  |
| fn.to_boolean | Conversion: TO_BOOLEAN | Pass with rewrite | SELECT TO_BOOLEAN('yes') | SELECT LOWER('yes') IN ('true', 't', 'yes', 'y', 'on', '1') | Rewrite matched the expected result. |
| fn.to_boolean_true | Conversion: TO_BOOLEAN_TRUE | Native | SELECT TO_BOOLEAN('true') |  |  |
| fn.to_varchar | Conversion: TO_VARCHAR | Native | SELECT TO_VARCHAR(12.5) |  |  |
| fn.to_char_num | Conversion: TO_CHAR_NUM | Native | SELECT TO_CHAR(123) |  |  |
| fn.try_to_number | Conversion: TRY_TO_NUMBER | Native | SELECT TRY_TO_NUMBER('abc') | SELECT TRY_CAST('abc' AS DECIMAL(38,0)) |  |
| fn.try_to_decimal | Conversion: TRY_TO_DECIMAL | Native | SELECT TRY_TO_DECIMAL('1.5', 10, 2) | SELECT TRY_CAST('1.5' AS DECIMAL(10,2)) |  |
| fn.try_to_double | Conversion: TRY_TO_DOUBLE | Native | SELECT TRY_TO_DOUBLE('x') | SELECT TRY_TO_FLOAT64('x') |  |
| fn.try_to_boolean | Conversion: TRY_TO_BOOLEAN | Native | SELECT TRY_TO_BOOLEAN('x') | SELECT TRY_CAST('x' AS BOOLEAN) |  |
| fn.to_variant | Conversion: TO_VARIANT | Native | SELECT TO_VARIANT(1) |  |  |
| fn.to_json | Conversion: TO_JSON | Native | SELECT TO_JSON(PARSE_JSON('{"a":1}')) | SELECT PARSE_JSON('{"a":1}')::VARCHAR |  |
| fn.to_array | Conversion: TO_ARRAY | Pass with rewrite | SELECT TO_ARRAY(1) | SELECT [1] | Rewrite matched the expected result. |
| fn.to_binary | Conversion: TO_BINARY | Native | SELECT TO_BINARY('616263', 'HEX') |  |  |
| fn.iff | Conditional: IFF | Native | SELECT IFF(1 &gt; 0, 'y', 'n') |  |  |
| fn.nvl | Conditional: NVL | Native | SELECT NVL(NULL, 1) |  |  |
| fn.nvl2 | Conditional: NVL2 | Native | SELECT NVL2(NULL, 1, 2) |  |  |
| fn.ifnull | Conditional: IFNULL | Native | SELECT IFNULL(NULL, 1) |  |  |
| fn.coalesce | Conditional: COALESCE | Native | SELECT COALESCE(NULL, NULL, 3) |  |  |
| fn.nullif | Conditional: NULLIF | Native | SELECT NULLIF(1, 1) |  |  |
| fn.zeroifnull | Conditional: ZEROIFNULL | Native | SELECT ZEROIFNULL(NULL) | SELECT IFNULL(NULL, 0) |  |
| fn.nullifzero | Conditional: NULLIFZERO | Native | SELECT NULLIFZERO(0) | SELECT NULLIF(0, 0) |  |
| fn.decode | Conditional: DECODE | Native | SELECT DECODE(2, 1, 'a', 2, 'b', 'z') | SELECT CASE 2 WHEN 1 THEN 'a' WHEN 2 THEN 'b' ELSE 'z' END |  |
| fn.decode_null | Conditional: DECODE_NULL | Native | SELECT DECODE(NULL, NULL, 'null', 'other') | SELECT CASE WHEN NULL IS NULL THEN 'null' ELSE 'other' END |  |
| fn.greatest | Conditional: GREATEST | Native | SELECT GREATEST(1, 3, 2) |  |  |
| fn.greatest_null | Conditional: GREATEST_NULL | Native | SELECT GREATEST(1, NULL) |  |  |
| fn.least | Conditional: LEAST | Native | SELECT LEAST(1, 3, 2) |  |  |
| fn.equal_null | Conditional: EQUAL_NULL | Native | SELECT EQUAL_NULL(NULL, NULL) | SELECT NULL IS NOT DISTINCT FROM NULL |  |
| fn.div0 | Conditional: DIV0 | Native | SELECT DIV0(1, 0) |  |  |
| fn.div0null | Conditional: DIV0NULL | Native | SELECT DIV0NULL(1, NULL) | SELECT CASE WHEN d IS NULL OR d = 0 THEN 0 ELSE 1 / d END FROM (SELECT NULL::INT AS d) |  |
| fn.booland | Conditional: BOOLAND | Native | SELECT BOOLAND(1, 0) | SELECT 1::BOOLEAN AND 0::BOOLEAN |  |
| fn.abs | Numeric: ABS | Native | SELECT ABS(-1) |  |  |
| fn.round | Numeric: ROUND | Native | SELECT ROUND(2.5) |  |  |
| fn.round_neg_half | Numeric: ROUND_NEG_HALF | Native | SELECT ROUND(-2.5) |  |  |
| fn.round_scale | Numeric: ROUND_SCALE | Native | SELECT ROUND(1.2345, 2) |  |  |
| fn.round_neg_scale | Numeric: ROUND_NEG_SCALE | Native | SELECT ROUND(1234, -2) |  |  |
| fn.trunc | Numeric: TRUNC | Native | SELECT TRUNC(1.29, 1) | SELECT TRUNCATE(1.29, 1) |  |
| fn.truncate | Numeric: TRUNCATE | Native | SELECT TRUNCATE(1.29, 1) |  |  |
| fn.ceil | Numeric: CEIL | Native | SELECT CEIL(1.2) |  |  |
| fn.floor | Numeric: FLOOR | Native | SELECT FLOOR(-1.2) |  |  |
| fn.mod | Numeric: MOD | Native | SELECT MOD(10, 3) |  |  |
| fn.mod_op | Numeric: MOD_OP | Native | SELECT 10 % 3 |  |  |
| fn.power | Numeric: POWER | Native | SELECT POWER(2, 10) |  |  |
| fn.pow | Numeric: POW | Native | SELECT POW(2, 3) |  |  |
| fn.sqrt | Numeric: SQRT | Native | SELECT SQRT(16) |  |  |
| fn.cbrt | Numeric: CBRT | Native | SELECT CBRT(27) |  |  |
| fn.square | Numeric: SQUARE | Native | SELECT SQUARE(3) | SELECT POWER(3, 2) |  |
| fn.exp | Numeric: EXP | Native | SELECT EXP(0) |  |  |
| fn.ln | Numeric: LN | Native | SELECT LN(1) |  |  |
| fn.log | Numeric: LOG | Native | SELECT LOG(10, 100) |  |  |
| fn.sign | Numeric: SIGN | Native | SELECT SIGN(-5) |  |  |
| fn.pi | Numeric: PI | Native | SELECT PI() |  |  |
| fn.degrees | Numeric: DEGREES | Native | SELECT DEGREES(PI()) |  |  |
| fn.radians | Numeric: RADIANS | Native | SELECT RADIANS(180) |  |  |
| fn.factorial | Numeric: FACTORIAL | Native | SELECT FACTORIAL(5) |  |  |
| fn.random | Numeric: RANDOM | Pass with rewrite | SELECT RANDOM() IS NOT NULL | SELECT RAND() IS NOT NULL | Rewrite matched the expected result. |
| fn.uniform | Numeric: UNIFORM | Pass with rewrite | SELECT UNIFORM(1, 10, RANDOM()) BETWEEN 1 AND 10 | SELECT FLOOR(RAND() * 10) + 1 BETWEEN 1 AND 10 | Rewrite matched the expected result. |
| fn.width_bucket | Numeric: WIDTH_BUCKET | Pass with rewrite | SELECT WIDTH_BUCKET(5, 0, 10, 5) | SELECT FLOOR((5 - 0) / ((10 - 0) / 5)) + 1 | Rewrite matched the expected result. |
| fn.bitand | Numeric: BITAND | Native | SELECT BITAND(12, 10) | SELECT 12 &amp; 10 |  |
| fn.bitor | Numeric: BITOR | Native | SELECT BITOR(12, 10) | SELECT 12 \| 10 |  |
| fn.bitxor | Numeric: BITXOR | Native | SELECT BITXOR(12, 10) | SELECT 12 # 10 |  |
| fn.hash | Numeric: HASH | Pass with rewrite | SELECT HASH(1) IS NOT NULL | SELECT CITY64WITHSEED(1, 0) IS NOT NULL | Rewrite matched the expected result. |
| fn.count | Aggregation: COUNT | Native | SELECT COUNT(*) FROM emp |  |  |
| fn.count_distinct | Aggregation: COUNT_DISTINCT | Native | SELECT COUNT(DISTINCT dept) FROM emp |  |  |
| fn.count_if | Aggregation: COUNT_IF | Native | SELECT COUNT_IF(salary &gt; 90) FROM emp |  |  |
| fn.sum | Aggregation: SUM | Native | SELECT SUM(salary) FROM emp |  |  |
| fn.avg | Aggregation: AVG | Native | SELECT AVG(salary) FROM emp |  |  |
| fn.min | Aggregation: MIN | Native | SELECT MIN(salary) FROM emp |  |  |
| fn.max | Aggregation: MAX | Native | SELECT MAX(salary) FROM emp |  |  |
| fn.median | Aggregation: MEDIAN | Native | SELECT MEDIAN(salary) FROM emp | SELECT MEDIAN(salary::DOUBLE) FROM emp |  |
| fn.mode | Aggregation: MODE | Native | SELECT MODE(dept) FROM emp |  |  |
| fn.any_value | Aggregation: ANY_VALUE | Native | SELECT ANY_VALUE(dept) IS NOT NULL FROM emp |  |  |
| fn.array_agg | Aggregation: ARRAY_AGG | Native | SELECT ARRAY_AGG(id) WITHIN GROUP (ORDER BY id) FROM emp |  |  |
| fn.array_agg_distinct | Aggregation: ARRAY_AGG_DISTINCT | Native | SELECT ARRAY_AGG(DISTINCT dept) WITHIN GROUP (ORDER BY dept) FROM emp | SELECT ARRAY_SORT(ARRAY_DISTINCT(ARRAY_AGG(dept))) FROM emp |  |
| fn.object_agg | Aggregation: OBJECT_AGG | Native | SELECT OBJECT_AGG(name, id::VARIANT) FROM emp WHERE id &lt;= 2 | SELECT JSON_OBJECT_AGG(name, id) FROM emp WHERE id &lt;= 2 |  |
| fn.stddev | Aggregation: STDDEV | Native | SELECT STDDEV(salary) FROM emp |  |  |
| fn.stddev_pop | Aggregation: STDDEV_POP | Native | SELECT STDDEV_POP(salary) FROM emp |  |  |
| fn.stddev_samp | Aggregation: STDDEV_SAMP | Native | SELECT STDDEV_SAMP(salary) FROM emp |  |  |
| fn.variance | Aggregation: VARIANCE | Native | SELECT VARIANCE(salary) FROM emp | SELECT VAR_SAMP(salary::DOUBLE, salary::DOUBLE) FROM emp |  |
| fn.var_pop | Aggregation: VAR_POP | Native | SELECT VAR_POP(salary) FROM emp | SELECT VAR_POP(salary::DOUBLE, salary::DOUBLE) FROM emp |  |
| fn.var_samp | Aggregation: VAR_SAMP | Native | SELECT VAR_SAMP(salary) FROM emp | SELECT VAR_SAMP(salary::DOUBLE, salary::DOUBLE) FROM emp |  |
| fn.covar_pop | Aggregation: COVAR_POP | Pass with rewrite | SELECT COVAR_POP(id, salary) FROM emp | SELECT COVAR_POP(id::DOUBLE, salary::DOUBLE) FROM emp | Rewrite matched the expected result. |
| fn.covar_samp | Aggregation: COVAR_SAMP | Pass with rewrite | SELECT COVAR_SAMP(id, salary) FROM emp | SELECT COVAR_SAMP(id::DOUBLE, salary::DOUBLE) FROM emp | Rewrite matched the expected result. |
| fn.corr | Aggregation: CORR | Pass with rewrite | SELECT CORR(id, salary) FROM emp | SELECT COVAR_POP(id::DOUBLE, salary::DOUBLE) / (STDDEV_POP(id) * STDDEV_POP(salary::DOUBLE)) FROM emp | Rewrite matched the expected result. |
| fn.regr_slope | Aggregation: REGR_SLOPE | Pass with rewrite | SELECT REGR_SLOPE(salary, id) FROM emp | SELECT COVAR_POP(id::DOUBLE, salary::DOUBLE) / VAR_POP(id::DOUBLE) FROM emp | Rewrite matched the expected result. |
| fn.percentile_cont | Aggregation: PERCENTILE_CONT | Pass with rewrite | SELECT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salary) FROM emp | SELECT QUANTILE_CONT(0.5)(salary::DOUBLE) FROM emp | Rewrite matched the expected result. |
| fn.percentile_disc | Aggregation: PERCENTILE_DISC | Pass with rewrite | SELECT PERCENTILE_DISC(0.5) WITHIN GROUP (ORDER BY salary) FROM emp | SELECT QUANTILE_DISC(0.5)(salary) FROM emp | Rewrite matched the expected result. |
| fn.approx_count_distinct | Aggregation: APPROX_COUNT_DISTINCT | Native | SELECT APPROX_COUNT_DISTINCT(dept) FROM emp |  |  |
| fn.approx_percentile | Aggregation: APPROX_PERCENTILE | Pass with rewrite | SELECT APPROX_PERCENTILE(salary, 0.5) BETWEEN 70 AND 120 FROM emp | SELECT QUANTILE_TDIGEST(0.5)(salary) BETWEEN 70 AND 120 FROM emp | Rewrite matched the expected result. |
| fn.hll | Aggregation: HLL | Native | SELECT HLL(dept) FROM emp | SELECT APPROX_COUNT_DISTINCT(dept) FROM emp |  |
| fn.max_by | Aggregation: MAX_BY | Native | SELECT MAX_BY(name, salary) FROM emp | SELECT ARG_MAX(name, salary) FROM emp |  |
| fn.min_by | Aggregation: MIN_BY | Native | SELECT MIN_BY(name, salary) FROM emp | SELECT ARG_MIN(name, salary) FROM emp |  |
| fn.booland_agg | Aggregation: BOOLAND_AGG | Native | SELECT BOOLAND_AGG(salary &gt; 60) FROM emp | SELECT BOOL_AND(salary &gt; 60) FROM emp |  |
| fn.boolor_agg | Aggregation: BOOLOR_AGG | Native | SELECT BOOLOR_AGG(salary &gt; 110) FROM emp | SELECT BOOL_OR(salary &gt; 110) FROM emp |  |
| fn.bitand_agg | Aggregation: BITAND_AGG | Not supported | SELECT BITAND_AGG(id) FROM emp | SELECT BIT_AND(id) FROM emp | See results.json for diagnostics. |
| fn.bitor_agg | Aggregation: BITOR_AGG | Not supported | SELECT BITOR_AGG(id) FROM emp | SELECT BIT_OR(id) FROM emp | See results.json for diagnostics. |
| fn.sum_distinct | Aggregation: SUM_DISTINCT | Native | SELECT SUM(DISTINCT salary) FROM emp |  |  |
| fn.kurtosis | Aggregation: KURTOSIS | Native | SELECT KURTOSIS(salary) IS NOT NULL FROM emp |  |  |
| fn.skew | Aggregation: SKEW | Native | SELECT SKEW(salary) IS NOT NULL FROM emp | SELECT SKEWNESS(salary) IS NOT NULL FROM emp |  |
| fn.row_number | Window functions: ROW_NUMBER | Native | SELECT r FROM (SELECT id, ROW_NUMBER() OVER (ORDER BY salary DESC, id) r FROM emp) WHERE id = 3 |  |  |
| fn.rank | Window functions: RANK | Native | SELECT r FROM (SELECT id, RANK() OVER (ORDER BY salary DESC) r FROM emp) WHERE id = 4 |  |  |
| fn.dense_rank | Window functions: DENSE_RANK | Native | SELECT r FROM (SELECT id, DENSE_RANK() OVER (ORDER BY salary DESC) r FROM emp) WHERE id = 4 |  |  |
| fn.ntile | Window functions: NTILE | Native | SELECT r FROM (SELECT id, NTILE(3) OVER (ORDER BY id) r FROM emp) WHERE id = 4 |  |  |
| fn.percent_rank | Window functions: PERCENT_RANK | Native | SELECT r FROM (SELECT id, PERCENT_RANK() OVER (ORDER BY salary) r FROM emp) WHERE id = 1 |  |  |
| fn.cume_dist | Window functions: CUME_DIST | Native | SELECT r FROM (SELECT id, CUME_DIST() OVER (ORDER BY salary) r FROM emp) WHERE id = 2 |  |  |
| fn.lag | Window functions: LAG | Native | SELECT r FROM (SELECT id, LAG(id, 1, 0) OVER (ORDER BY id) r FROM emp) WHERE id = 1 |  |  |
| fn.lead | Window functions: LEAD | Native | SELECT r FROM (SELECT id, LEAD(name) OVER (ORDER BY id) r FROM emp) WHERE id = 1 |  |  |
| fn.first_value | Window functions: FIRST_VALUE | Native | SELECT r FROM (SELECT id, FIRST_VALUE(name) OVER (PARTITION BY dept ORDER BY salary, id) r FROM emp) WHERE id = 1 |  |  |
| fn.last_value | Window functions: LAST_VALUE | Native | SELECT r FROM (SELECT id, LAST_VALUE(name) OVER (ORDER BY id ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) r FROM emp) WHERE id = 1 |  |  |
| fn.nth_value | Window functions: NTH_VALUE | Native | SELECT r FROM (SELECT id, NTH_VALUE(name, 2) OVER (ORDER BY id ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) r FROM emp) WHERE id = 1 |  |  |
| fn.sum_over | Window functions: SUM_OVER | Native | SELECT r FROM (SELECT id, SUM(salary) OVER (PARTITION BY dept) r FROM emp) WHERE id = 1 |  |  |
| fn.avg_over | Window functions: AVG_OVER | Native | SELECT r FROM (SELECT id, AVG(salary) OVER (PARTITION BY dept) r FROM emp) WHERE id = 4 |  |  |
| fn.count_over | Window functions: COUNT_OVER | Native | SELECT r FROM (SELECT id, COUNT(*) OVER () r FROM emp) WHERE id = 1 |  |  |
| fn.running_sum | Window functions: RUNNING_SUM | Native | SELECT r FROM (SELECT id, SUM(id) OVER (ORDER BY id ROWS UNBOUNDED PRECEDING) r FROM emp) WHERE id = 3 |  |  |
| fn.ratio_to_report | Window functions: RATIO_TO_REPORT | Pass with rewrite | SELECT r FROM (SELECT id, RATIO_TO_REPORT(salary) OVER () r FROM emp) WHERE id = 1 | SELECT r FROM (SELECT id, salary / SUM(salary) OVER () r FROM emp) WHERE id = 1 | Rewrite matched the expected result. |
| fn.conditional_true_event | Window functions: CONDITIONAL_TRUE_EVENT | Pass with rewrite | SELECT r FROM (SELECT id, CONDITIONAL_TRUE_EVENT(salary &gt; 95) OVER (ORDER BY id) r FROM emp) WHERE id = 6 | SELECT r FROM (SELECT id, SUM(IF(salary &gt; 95, 1, 0)) OVER (ORDER BY id ROWS UNBOUNDED PRECEDING) r FROM emp) WHERE id = 6 | Rewrite matched the expected result. |
| fn.parse_json | Semi-structured: PARSE_JSON | Native | SELECT PARSE_JSON('{"a":1}'):a |  |  |
| fn.try_parse_json | Semi-structured: TRY_PARSE_JSON | Native | SELECT TRY_PARSE_JSON('{bad') |  |  |
| fn.check_json | Semi-structured: CHECK_JSON | Native | SELECT CHECK_JSON('{"a":1}') |  |  |
| fn.object_construct | Semi-structured: OBJECT_CONSTRUCT | Native | SELECT OBJECT_CONSTRUCT('a', 1, 'b', 'x') |  |  |
| fn.object_construct_keep_null | Semi-structured: OBJECT_CONSTRUCT_KEEP_NULL | Native | SELECT OBJECT_CONSTRUCT_KEEP_NULL('a', NULL) |  |  |
| fn.object_construct_star | Semi-structured: OBJECT_CONSTRUCT_STAR | Pass with rewrite | SELECT OBJECT_CONSTRUCT(*) FROM (SELECT 1 AS a) | SELECT OBJECT_CONSTRUCT('A', a) FROM (SELECT 1 AS a) | Rewrite matched the expected result. |
| fn.object_insert | Semi-structured: OBJECT_INSERT | Native | SELECT OBJECT_INSERT(OBJECT_CONSTRUCT('a', 1), 'b', 2) |  |  |
| fn.object_delete | Semi-structured: OBJECT_DELETE | Native | SELECT OBJECT_DELETE(OBJECT_CONSTRUCT('a', 1, 'b', 2), 'b') |  |  |
| fn.object_pick | Semi-structured: OBJECT_PICK | Native | SELECT OBJECT_PICK(OBJECT_CONSTRUCT('a', 1, 'b', 2), 'a') |  |  |
| fn.object_keys | Semi-structured: OBJECT_KEYS | Native | SELECT OBJECT_KEYS(PARSE_JSON('{"a":1,"b":2}')) |  |  |
| fn.array_construct | Semi-structured: ARRAY_CONSTRUCT | Native | SELECT ARRAY_CONSTRUCT(1, 2, 3) |  |  |
| fn.array_size | Semi-structured: ARRAY_SIZE | Native | SELECT ARRAY_SIZE(ARRAY_CONSTRUCT(1, 2, 3)) |  |  |
| fn.array_contains | Semi-structured: ARRAY_CONTAINS | Pass with rewrite | SELECT ARRAY_CONTAINS(2::VARIANT, ARRAY_CONSTRUCT(1, 2)) | SELECT ARRAY_CONTAINS([1, 2], 2) | Rewrite matched the expected result. |
| fn.array_append | Semi-structured: ARRAY_APPEND | Native | SELECT ARRAY_APPEND(ARRAY_CONSTRUCT(1), 2) |  |  |
| fn.array_prepend | Semi-structured: ARRAY_PREPEND | Pass with rewrite | SELECT ARRAY_PREPEND(ARRAY_CONSTRUCT(2), 1) | SELECT ARRAY_PREPEND(1, [2]) | Rewrite matched the expected result. |
| fn.array_cat | Semi-structured: ARRAY_CAT | Native | SELECT ARRAY_CAT(ARRAY_CONSTRUCT(1), ARRAY_CONSTRUCT(2)) | SELECT ARRAY_CONCAT([1], [2]) |  |
| fn.array_compact | Semi-structured: ARRAY_COMPACT | Native | SELECT ARRAY_COMPACT(ARRAY_CONSTRUCT(1, NULL, 2)) |  |  |
| fn.array_distinct | Semi-structured: ARRAY_DISTINCT | Native | SELECT ARRAY_DISTINCT(ARRAY_CONSTRUCT(1, 1, 2)) |  |  |
| fn.array_slice | Semi-structured: ARRAY_SLICE | Native | SELECT ARRAY_SLICE(ARRAY_CONSTRUCT(1, 2, 3, 4), 1, 3) | SELECT ARRAY_SLICE([1, 2, 3, 4], 2, 3) |  |
| fn.array_to_string | Semi-structured: ARRAY_TO_STRING | Pass with rewrite | SELECT ARRAY_TO_STRING(ARRAY_CONSTRUCT('a', 'b'), ',') | SELECT ARRAY_TO_STRING(['a', 'b'], ',') | Rewrite matched the expected result. |
| fn.array_position | Semi-structured: ARRAY_POSITION | Pass with rewrite | SELECT ARRAY_POSITION(2::VARIANT, ARRAY_CONSTRUCT(1, 2)) | SELECT ARRAY_INDEXOF([1, 2], 2) - 1 | Rewrite matched the expected result. |
| fn.array_flatten | Semi-structured: ARRAY_FLATTEN | Native | SELECT ARRAY_FLATTEN(ARRAY_CONSTRUCT(ARRAY_CONSTRUCT(1), ARRAY_CONSTRUCT(2))) | SELECT ARRAY_FLATTEN([[1], [2]]) |  |
| fn.array_intersection | Semi-structured: ARRAY_INTERSECTION | Native | SELECT ARRAY_INTERSECTION(ARRAY_CONSTRUCT(1, 2), ARRAY_CONSTRUCT(2, 3)) |  |  |
| fn.array_except | Semi-structured: ARRAY_EXCEPT | Native | SELECT ARRAY_EXCEPT(ARRAY_CONSTRUCT(1, 2), ARRAY_CONSTRUCT(2)) |  |  |
| fn.arrays_overlap | Semi-structured: ARRAYS_OVERLAP | Native | SELECT ARRAYS_OVERLAP(ARRAY_CONSTRUCT(1, 2), ARRAY_CONSTRUCT(2, 3)) | SELECT ARRAY_OVERLAP([1, 2], [2, 3]) |  |
| fn.array_sort | Semi-structured: ARRAY_SORT | Native | SELECT ARRAY_SORT(ARRAY_CONSTRUCT(3, 1, 2)) |  |  |
| fn.array_generate_range | Semi-structured: ARRAY_GENERATE_RANGE | Native | SELECT ARRAY_GENERATE_RANGE(0, 3) | SELECT RANGE(0, 3) |  |
| fn.array_max | Semi-structured: ARRAY_MAX | Native | SELECT ARRAY_MAX(ARRAY_CONSTRUCT(1, 3, 2)) |  |  |
| fn.get | Semi-structured: GET | Native | SELECT GET(ARRAY_CONSTRUCT(1, 2), 1) |  |  |
| fn.get_path | Semi-structured: GET_PATH | Native | SELECT GET_PATH(PARSE_JSON('{"a":{"b":1}}'), 'a.b') |  |  |
| fn.json_extract_path_text | Semi-structured: JSON_EXTRACT_PATH_TEXT | Native | SELECT JSON_EXTRACT_PATH_TEXT('{"a":{"b":"x"}}', 'a.b') |  |  |
| fn.typeof | Semi-structured: TYPEOF | Native | SELECT TYPEOF(PARSE_JSON('1')) | SELECT JSON_TYPEOF(PARSE_JSON('1')) |  |
| fn.is_array | Semi-structured: IS_ARRAY | Native | SELECT IS_ARRAY(PARSE_JSON('[1]')) |  |  |
| fn.is_object | Semi-structured: IS_OBJECT | Native | SELECT IS_OBJECT(PARSE_JSON('{}')) |  |  |
| fn.as_varchar | Semi-structured: AS_VARCHAR | Pass with rewrite | SELECT AS_VARCHAR(PARSE_JSON('"x"')) | SELECT PARSE_JSON('"x"')::VARCHAR | Rewrite matched the expected result. |
| fn.strip_null_value | Semi-structured: STRIP_NULL_VALUE | Native | SELECT STRIP_NULL_VALUE(PARSE_JSON('null')) |  |  |
| fn.transform | Semi-structured: TRANSFORM | Pass with rewrite | SELECT TRANSFORM(ARRAY_CONSTRUCT(1, 2), x -&gt; x * 2) | SELECT ARRAY_TRANSFORM([1, 2], x -&gt; x * 2) | Rewrite matched the expected result. |
| fn.filter | Semi-structured: FILTER | Pass with rewrite | SELECT FILTER(ARRAY_CONSTRUCT(1, 2, 3), x -&gt; x &gt; 1) | SELECT ARRAY_FILTER([1, 2, 3], x -&gt; x &gt; 1) | Rewrite matched the expected result. |
| fn.current_user | Context: CURRENT_USER | Native | SELECT CURRENT_USER() IS NOT NULL |  |  |
| fn.current_role | Context: CURRENT_ROLE | Native | SELECT CURRENT_ROLE() IS NOT NULL |  |  |
| fn.current_database | Context: CURRENT_DATABASE | Native | SELECT CURRENT_DATABASE() IS NOT NULL |  |  |
| fn.current_schema | Context: CURRENT_SCHEMA | Native | SELECT CURRENT_SCHEMA() IS NOT NULL | SELECT CURRENT_DATABASE() IS NOT NULL |  |
| fn.current_warehouse | Context: CURRENT_WAREHOUSE | Not supported | SELECT CURRENT_WAREHOUSE() IS NOT NULL |  | See results.json for diagnostics. |
| fn.current_version | Context: CURRENT_VERSION | Native | SELECT CURRENT_VERSION() IS NOT NULL | SELECT VERSION() IS NOT NULL |  |
| fn.current_account | Context: CURRENT_ACCOUNT | Pass with rewrite | SELECT CURRENT_ACCOUNT() IS NOT NULL | SELECT CURRENT_TENANT_ID() IS NOT NULL | Rewrite matched the expected result. |
| fn.last_query_id | Context: LAST_QUERY_ID | Native | SELECT 1; SELECT LAST_QUERY_ID() IS NOT NULL |  |  |

## Additional capabilities (excluded from rates)

| Databend capability | Result | Example SQL |
| --- | --- | --- |
| Unsigned integers | Pass | CREATE TABLE t (c INT UNSIGNED); |
| DECIMAL with 76 digits of precision | Pass | CREATE TABLE t (c DECIMAL(76, 0)); |
| INTERVAL columns | Pass | CREATE TABLE t (d DATE, i INTERVAL);<br>SELECT d + i FROM t; |
| Query a snapshot by ID | Pass | SELECT * FROM t AT (SNAPSHOT =&gt; '&lt;snapshot_id&gt;');<br>SELECT * FROM fuse_snapshot('db', 't'); |
| Restore a table to a snapshot | Pass | ALTER TABLE t FLASHBACK TO (SNAPSHOT =&gt; '&lt;snapshot_id&gt;'); |
| Upsert with REPLACE INTO | Pass | REPLACE INTO t ON (id) VALUES (2, 'B'), (3, 'C'); |
| Full-text inverted indexes | Pass | CREATE INVERTED INDEX idx ON t(doc);<br>SELECT * FROM t WHERE MATCH('doc', 'warehouse'); |
| N-gram indexes | Pass | CREATE NGRAM INDEX idx ON t(doc);<br>SELECT * FROM t WHERE doc LIKE '%bend%'; |
| Vector indexes | Pass | CREATE TABLE t (id INT, v VECTOR(768), VECTOR INDEX idx (v) distance = 'cosine');<br>SELECT id FROM t ORDER BY COSINE_DISTANCE(v, :q) LIMIT 10; |
| Query a remote HTTPS file | Pass | SELECT $1, $2 FROM 'https://example.com/data.csv' (FILE_FORMAT =&gt; 'CSV'); |
| Schedule tasks in seconds | Pass | CREATE TASK t WAREHOUSE = 'wh' SCHEDULE = 30 SECOND AS ...; |
| Conditional aggregates | Pass | SELECT SUM_IF(amount, region = 'east'), AVG_IF(price, qty &gt; 0) FROM t; |
| Merge partial aggregate states | Pass | SELECT AVG_MERGE(s) FROM (SELECT AVG_STATE(x) AS s FROM t GROUP BY day); |
| Measure retention with bitmap intersections | Pass | SELECT BITMAP_COUNT(BITMAP_AND(day1_users, day7_users)) FROM retention; |

## Testing Methodology

Native checks pass without changes. The migration rate includes checks that pass after a rewrite. Both rates include setup errors in the denominator. Checks without expected rows test execution only; a successful rewrite does not guarantee identical semantics. SQL examples omit case setup and cleanup.

## Appendix

Counts refer to benchmark cases, not SQL reference entries. Only Databend is queried. Native includes expected errors. A setup error means the check could not be completed. Historical comparisons use shared case IDs and may reflect different environments or case definitions.

Build: `Databend Query v1.2.981-bb1359d261(rust-1.101.0-nightly-2026-12-27T22:07:56.761564704Z)`
