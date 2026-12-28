"""Databend capabilities with no direct Snowflake SQL counterpart. Run with run_extras.py; not scored.

Each entry is verified on the target: only entries whose SQL succeeds (and matches `expect`) go into the report.
`show` is the SQL printed in the report; `sf` is what is executed (may include setup and checks).
"""

T = ["CREATE OR REPLACE TABLE {p} (id INT, v VARCHAR)", "INSERT INTO {p} VALUES (1, 'a'), (2, 'b')"]
DROP = ["DROP TABLE IF EXISTS {p}", "DROP TABLE IF EXISTS {p}_2", "DROP STAGE IF EXISTS {p}_st",
        "DROP TASK IF EXISTS {p}_task"]
SNAP = "(SELECT snapshot_id FROM fuse_snapshot('sf_compat', '{p}') ORDER BY timestamp DESC LIMIT 1 OFFSET 1)"


def x(id_, area, title, sf, expect=None, show=None, snowflake='', desc='', setup=(), cleanup=DROP):
    return dict(id=f'extra.{id_}', area=area, group=area, feature=title, sf=sf if isinstance(sf, list) else [sf],
                expect=expect, show=show, snowflake=snowflake, desc=desc, setup=list(setup), cleanup=list(cleanup),
                note='')


EXTRAS = [
    x('unsigned', '数据类型', '无符号整数',
      ["CREATE OR REPLACE TABLE {p} (c INT UNSIGNED)", "INSERT INTO {p} VALUES (4000000000)", "SELECT c FROM {p}"],
      [['4000000000']], "CREATE TABLE t (c INT UNSIGNED);  -- 可存 0 ~ 4294967295",
      'Snowflake 没有无符号整数类型'),
    x('decimal76', '数据类型', 'DECIMAL 精度最高 76 位',
      ["CREATE OR REPLACE TABLE {p} (c DECIMAL(76, 0))",
       "INSERT INTO {p} VALUES (1234567890123456789012345678901234567890123456789012345678901234567890123456)",
       "SELECT LENGTH(c::VARCHAR) FROM {p}"], [['76']], "CREATE TABLE t (c DECIMAL(76, 0));",
      'Snowflake 的 NUMBER 精度最高 38 位'),
    x('interval_col', '数据类型', 'INTERVAL 列类型',
      ["CREATE OR REPLACE TABLE {p} (d DATE, i INTERVAL)", "INSERT INTO {p} VALUES ('2024-01-31', TO_INTERVAL('1 day'))",
       "SELECT (d + i)::DATE FROM {p}"], [['2024-02-01']],
      "CREATE TABLE t (d DATE, i INTERVAL);\nSELECT d + i FROM t;", 'Snowflake 的 INTERVAL 只能写成常量，不能作为列类型'),
    x('snapshot_query', '时间旅行', '按快照 ID 查询历史数据',
      T + ["INSERT INTO {p} VALUES (3, 'c')", f"SELECT COUNT(*) FROM {{p}} AT (SNAPSHOT => {SNAP})"], [['2']],
      "SELECT * FROM t AT (SNAPSHOT => '<snapshot_id>');\nSELECT * FROM fuse_snapshot('db', 't');  -- 列出快照",
      'Snowflake 按时间点或语句 ID 回溯，没有可直接引用的快照 ID'),
    x('flashback', '时间旅行', 'FLASHBACK TABLE 原地恢复',
      T + ["INSERT INTO {p} VALUES (3, 'c')", f"ALTER TABLE {{p}} FLASHBACK TO (SNAPSHOT => {SNAP})",
           "SELECT COUNT(*) FROM {p}"], [['2']],
      "ALTER TABLE t FLASHBACK TO (SNAPSHOT => '<snapshot_id>');",
      'Snowflake 需要 CREATE TABLE ... CLONE ... AT 再 SWAP WITH'),
    x('replace_into', 'DML', 'REPLACE INTO 按冲突键写入',
      T + ["REPLACE INTO {p} ON (id) VALUES (2, 'B'), (3, 'C')",
           "SELECT COUNT(*), (SELECT v FROM {p} WHERE id = 2) FROM {p}"], [['3', 'B']],
      "REPLACE INTO t ON (id) VALUES (2, 'B'), (3, 'C');",
      'Snowflake 做 upsert 要写 MERGE INTO'),
    x('inverted_index', '索引与检索', '倒排索引 + MATCH 全文检索',
      ["CREATE OR REPLACE TABLE {p} (id INT, doc VARCHAR)",
       "CREATE INVERTED INDEX {p}_idx ON {p}(doc)",
       "INSERT INTO {p} VALUES (1, 'databend is a cloud data warehouse'), (2, 'snowflake migration guide')",
       "SELECT id FROM {p} WHERE MATCH('doc', 'warehouse')"], [['1']],
      "CREATE INVERTED INDEX idx ON t(doc);  -- 已有数据用 REFRESH INVERTED INDEX idx ON t 建索引\n"
      "SELECT * FROM t WHERE MATCH('doc', 'warehouse');",
      'Snowflake 有 Search Optimization 和 SEARCH 函数，但不能自己建全文索引'),
    x('ngram_index', '索引与检索', 'Ngram 索引加速 LIKE 模糊查询',
      ["CREATE OR REPLACE TABLE {p} (id INT, doc VARCHAR)", "INSERT INTO {p} VALUES (1, 'databend cloud'), (2, 'other')",
       "CREATE NGRAM INDEX {p}_ng ON {p}(doc)", "SELECT id FROM {p} WHERE doc LIKE '%bend%'"], [['1']],
      "CREATE NGRAM INDEX idx ON t(doc);\nSELECT * FROM t WHERE doc LIKE '%bend%';", ''),
    x('vector_index', '索引与检索', '向量索引（HNSW）',
      ["CREATE OR REPLACE TABLE {p} (id INT, v VECTOR(3), VECTOR INDEX {p}_vi (v) distance = 'cosine,l2')",
       "INSERT INTO {p} VALUES (1, [1.0, 0.0, 0.0]), (2, [0.0, 1.0, 0.0])",
       "SELECT id FROM {p} ORDER BY COSINE_DISTANCE(v, [1.0, 0.0, 0.0]::VECTOR(3)) LIMIT 1"], [['1']],
      "CREATE TABLE t (id INT, v VECTOR(768), VECTOR INDEX idx (v) distance = 'cosine');\n"
      "SELECT id FROM t ORDER BY COSINE_DISTANCE(v, :q) LIMIT 10;", 'Snowflake 没有原生向量索引'),
    x('https_file', 'Stage 与加载', '直接查询 HTTPS 上的文件',
      "SELECT COUNT($1) > 0 FROM 'https://raw.githubusercontent.com/databendlabs/databend/main/tests/data/csv/books.csv' "
      "(FILE_FORMAT => 'CSV')", [['true']],
      "SELECT $1, $2 FROM 'https://example.com/data.csv' (FILE_FORMAT => 'CSV');",
      'Snowflake 读外部文件需要先建 stage'),
    x('task_seconds', 'TASK', '秒级调度',
      ["CREATE OR REPLACE TABLE {p} (ts TIMESTAMP)",
       "CREATE OR REPLACE TASK {p}_task WAREHOUSE = 'default' SCHEDULE = 30 SECOND AS INSERT INTO sf_compat.{p} SELECT NOW()",
       "SHOW TASKS LIKE '{p}_task'"], None,
      "CREATE TASK t WAREHOUSE = 'wh' SCHEDULE = 30 SECOND AS ...;", 'Snowflake 的 SCHEDULE 以分钟为单位'),
    x('agg_if', '函数', '条件聚合后缀 _if',
      "SELECT SUM_IF(salary, dept = 'eng'), COUNT_IF(salary > 90), AVG_IF(salary, dept = 'sales') FROM emp",
      [['320.00', '3', '85']], "SELECT SUM_IF(amount, region = 'east'), AVG_IF(price, qty > 0) FROM t;",
      'Snowflake 只有 COUNT_IF，其余要写 SUM(IFF(...))'),
    x('agg_state', '函数', '聚合中间状态 _state / _merge（增量汇总）',
      ["SELECT AVG_MERGE(s) FROM (SELECT dept, AVG_STATE(salary) AS s FROM emp GROUP BY dept)"], [['93.333333']],
      "SELECT AVG_MERGE(s) FROM (SELECT AVG_STATE(x) AS s FROM t GROUP BY day);",
      '先存各分组的中间状态，之后再合并成精确结果；Snowflake 只有少数近似算法（HLL 等）支持类似做法'),
    x('bitmap_retention', '向量与 Bitmap', 'Bitmap 集合运算（留存 / 人群交集）',
      ["SELECT BITMAP_COUNT(BITMAP_AND(a, b)), BITMAP_COUNT(BITMAP_OR(a, b)), BITMAP_CONTAINS(a, 2) FROM "
       "(SELECT BUILD_BITMAP([1, 2, 3]) AS a, BUILD_BITMAP([2, 3, 4]) AS b)"], [['2', '4', 'true']],
      "SELECT BITMAP_COUNT(BITMAP_AND(day1_users, day7_users)) FROM retention;  -- 次日留存人数", 'Snowflake 没有 bitmap 集合运算函数'),
]
