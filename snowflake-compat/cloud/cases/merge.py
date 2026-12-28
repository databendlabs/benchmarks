"""MERGE INTO. Target {p}_t: (1,a,1),(2,b,2),(3,c,3); source {p}_s: (2,B,20),(3,C,30),(4,D,40)."""

SETUP = [
    "CREATE OR REPLACE TABLE {p}_t (id INT, v VARCHAR, n INT)",
    "INSERT INTO {p}_t VALUES (1, 'a', 1), (2, 'b', 2), (3, 'c', 3)",
    "CREATE OR REPLACE TABLE {p}_s (id INT, v VARCHAR, n INT)",
    "INSERT INTO {p}_s VALUES (2, 'B', 20), (3, 'C', 30), (4, 'D', 40)",
]
CLEANUP = ["DROP TABLE IF EXISTS {p}_t", "DROP TABLE IF EXISTS {p}_s"]
CHECK = "SELECT id, v, n FROM {p}_t ORDER BY id"
UPSERTED = [['1', 'a', '1'], ['2', 'B', '20'], ['3', 'C', '30'], ['4', 'D', '40']]


def m(id_, group, feature, merge, expect, db=None, note='', check=CHECK, **kw):
    sf = [merge, check] if check else [merge]
    c = dict(id=f'merge.{id_}', group=group, feature=feature, sf=sf, expect=expect, note=note,
             setup=SETUP, cleanup=CLEANUP)
    if db:
        c['db'] = [db, check] if check else [db]
    c.update(kw)
    return c


UPSERT = ("MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id "
          "WHEN MATCHED THEN UPDATE SET v = s.v, n = s.n "
          "WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n)")

CASES = [
    m('upsert', '基本', 'MATCHED UPDATE + NOT MATCHED INSERT', UPSERT, UPSERTED),
    m('output_counts', '基本', '返回 inserted / updated 行数', UPSERT, [['1', '2']], check=None,
      note='Snowflake 返回 "number of rows inserted", "number of rows updated" 两列'),
    m('update_only', '基本', '只有 WHEN MATCHED UPDATE',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id WHEN MATCHED THEN UPDATE SET v = s.v",
      [['1', 'a', '1'], ['2', 'B', '2'], ['3', 'C', '3']]),
    m('insert_only', '基本', '只有 WHEN NOT MATCHED INSERT',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n)",
      [['1', 'a', '1'], ['2', 'b', '2'], ['3', 'c', '3'], ['4', 'D', '40']]),
    m('insert_no_cols', '基本', 'INSERT VALUES 不写列名',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id WHEN NOT MATCHED THEN INSERT VALUES (s.id, s.v, s.n)",
      [['1', 'a', '1'], ['2', 'b', '2'], ['3', 'c', '3'], ['4', 'D', '40']]),
    m('alias_as', '基本', 'MERGE INTO t AS x USING s AS y',
      "MERGE INTO {p}_t AS t USING {p}_s AS s ON t.id = s.id WHEN MATCHED THEN UPDATE SET n = s.n",
      [['1', 'a', '1'], ['2', 'b', '20'], ['3', 'c', '30']]),
    m('no_alias', '基本', '不使用别名，用表名限定列',
      "MERGE INTO {p}_t USING {p}_s ON {p}_t.id = {p}_s.id WHEN MATCHED THEN UPDATE SET n = {p}_s.n",
      [['1', 'a', '1'], ['2', 'b', '20'], ['3', 'c', '30']]),
    # --- 条件与多子句 ---
    m('delete', '条件与多子句', 'WHEN MATCHED AND ... THEN DELETE',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id "
      "WHEN MATCHED AND s.n > 25 THEN DELETE WHEN MATCHED THEN UPDATE SET v = s.v",
      [['1', 'a', '1'], ['2', 'B', '2']]),
    m('multi_matched', '条件与多子句', '多个 WHEN MATCHED AND 条件',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id "
      "WHEN MATCHED AND s.id = 2 THEN UPDATE SET v = 'two' WHEN MATCHED AND s.id = 3 THEN UPDATE SET v = 'three'",
      [['1', 'a', '1'], ['2', 'two', '2'], ['3', 'three', '3']]),
    m('not_matched_cond', '条件与多子句', 'WHEN NOT MATCHED AND 条件',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id "
      "WHEN NOT MATCHED AND s.n > 100 THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n)",
      [['1', 'a', '1'], ['2', 'b', '2'], ['3', 'c', '3']]),
    m('multi_not_matched', '条件与多子句', '多个 WHEN NOT MATCHED',
      "MERGE INTO {p}_t t USING (SELECT * FROM {p}_s UNION ALL SELECT 5, 'E', 50) s ON t.id = s.id "
      "WHEN NOT MATCHED AND s.id = 4 THEN INSERT (id, v, n) VALUES (s.id, 'four', s.n) "
      "WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n)",
      [['1', 'a', '1'], ['2', 'b', '2'], ['3', 'c', '3'], ['4', 'four', '40'], ['5', 'E', '50']]),
    m('update_delete_insert', '条件与多子句', 'UPDATE + DELETE + INSERT 同一语句',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id "
      "WHEN MATCHED AND s.id = 3 THEN DELETE WHEN MATCHED THEN UPDATE SET v = s.v "
      "WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n)",
      [['1', 'a', '1'], ['2', 'B', '2'], ['4', 'D', '40']]),
    m('complex_on', '条件与多子句', 'ON 多条件',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id AND s.n > 25 WHEN MATCHED THEN UPDATE SET v = s.v",
      [['1', 'a', '1'], ['2', 'b', '2'], ['3', 'C', '3']]),
    m('update_expr', '条件与多子句', 'UPDATE SET 使用目标列表达式',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id WHEN MATCHED THEN UPDATE SET n = t.n + s.n",
      [['1', 'a', '1'], ['2', 'b', '22'], ['3', 'c', '33']]),
    m('insert_partial_cols', '条件与多子句', 'INSERT 部分列，其余取默认值',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id WHEN NOT MATCHED THEN INSERT (id) VALUES (s.id)",
      [['1', 'a', '1'], ['2', 'b', '2'], ['3', 'c', '3'], ['4', None, None]]),
    # --- 源表形式 ---
    m('src_subquery', '源表形式', 'USING (子查询)',
      "MERGE INTO {p}_t t USING (SELECT id, v, n FROM {p}_s WHERE id > 2) s ON t.id = s.id "
      "WHEN MATCHED THEN UPDATE SET v = s.v WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n)",
      [['1', 'a', '1'], ['2', 'b', '2'], ['3', 'C', '3'], ['4', 'D', '40']]),
    m('src_cte', '源表形式', 'USING (WITH ... SELECT)',
      "MERGE INTO {p}_t t USING (WITH x AS (SELECT * FROM {p}_s) SELECT * FROM x) s ON t.id = s.id "
      "WHEN MATCHED THEN UPDATE SET v = s.v, n = s.n WHEN NOT MATCHED THEN INSERT (id, v, n) VALUES (s.id, s.v, s.n)",
      UPSERTED),
    m('src_literal', '源表形式', 'USING (SELECT 常量)',
      "MERGE INTO {p}_t t USING (SELECT 1 AS id, 'z' AS v, 9 AS n) s ON t.id = s.id "
      "WHEN MATCHED THEN UPDATE SET v = s.v",
      [['1', 'z', '1'], ['2', 'b', '2'], ['3', 'c', '3']]),
    m('src_join', '源表形式', 'USING (JOIN 子查询)',
      "MERGE INTO {p}_t t USING (SELECT s.id, e.name AS v FROM {p}_s s JOIN emp e ON e.id = s.id) s ON t.id = s.id "
      "WHEN MATCHED THEN UPDATE SET v = s.v",
      [['1', 'a', '1'], ['2', 'Bob', '2'], ['3', 'Carol', '3']]),
    m('src_agg', '源表形式', 'USING (GROUP BY 子查询)',
      "MERGE INTO {p}_t t USING (SELECT id % 2 AS id, SUM(n) AS n FROM {p}_s GROUP BY 1) s ON t.id = s.id "
      "WHEN MATCHED THEN UPDATE SET n = s.n",
      [['1', 'a', '30'], ['2', 'b', '2'], ['3', 'c', '3']]),
    # --- 语义与扩展 ---
    m('nondeterministic', '语义与扩展', '源表重复键匹配同一行时报错',
      "MERGE INTO {p}_t t USING (SELECT 2 AS id, 'x' AS v UNION ALL SELECT 2, 'y') s ON t.id = s.id "
      "WHEN MATCHED THEN UPDATE SET v = s.v", None, check=None, expect_error=True,
      note='Snowflake 默认 ERROR_ON_NONDETERMINISTIC_MERGE = TRUE'),
    m('all_by_name', '语义与扩展', 'UPDATE ALL BY NAME / INSERT ALL BY NAME',
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id "
      "WHEN MATCHED THEN UPDATE ALL BY NAME WHEN NOT MATCHED THEN INSERT ALL BY NAME",
      UPSERTED,
      "MERGE INTO {p}_t t USING {p}_s s ON t.id = s.id WHEN MATCHED THEN UPDATE * WHEN NOT MATCHED THEN INSERT *",
      'Databend 写法是 UPDATE * / INSERT *'),
    dict(id='merge.in_txn', group='语义与扩展', feature='事务中 MERGE 后 ROLLBACK',
         sf=["BEGIN", UPSERT, "ROLLBACK", CHECK], expect=[['1', 'a', '1'], ['2', 'b', '2'], ['3', 'c', '3']],
         setup=SETUP, cleanup=CLEANUP, note=''),
    dict(id='merge.variant_src', group='语义与扩展', feature='源为 VARIANT 字段（JSON 增量）',
         sf=["MERGE INTO {p}_t t USING (SELECT v:id::INT AS id, v:v::STRING AS v FROM "
             "(SELECT PARSE_JSON('{\"id\":1,\"v\":\"json\"}') AS v)) s ON t.id = s.id "
             "WHEN MATCHED THEN UPDATE SET v = s.v", CHECK],
         expect=[['1', 'json', '1'], ['2', 'b', '2'], ['3', 'c', '3']], setup=SETUP, cleanup=CLEANUP, note=''),
]
