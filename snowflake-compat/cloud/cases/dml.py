"""DML: INSERT / UPDATE / DELETE / TRUNCATE / transactions. Each case owns table {p}."""

T = ["CREATE OR REPLACE TABLE {p} (id INT, v VARCHAR)"]
T6 = T + ["INSERT INTO {p} SELECT id, name FROM emp"]
DROP = ["DROP TABLE IF EXISTS {p}"]


def d(id_, group, feature, sf, expect=None, db=None, note='', setup=T, cleanup=DROP, **kw):
    c = dict(id=f'dml.{id_}', group=group, feature=feature, sf=sf, expect=expect, note=note,
             setup=setup, cleanup=cleanup)
    if db:
        c['db'] = db
    c.update(kw)
    return c


CASES = [
    # --- INSERT ---
    d('insert_values', 'INSERT', 'INSERT VALUES 多行',
      ["INSERT INTO {p} VALUES (1, 'a'), (2, 'b')", "SELECT COUNT(*) FROM {p}"], [['2']]),
    d('insert_columns', 'INSERT', 'INSERT 指定列顺序',
      ["INSERT INTO {p} (v, id) VALUES ('a', 1)", "SELECT id, v FROM {p}"], [['1', 'a']]),
    d('insert_select', 'INSERT', 'INSERT ... SELECT',
      ["INSERT INTO {p} SELECT id, name FROM emp", "SELECT COUNT(*) FROM {p}"], [['6']]),
    d('insert_cte', 'INSERT', 'INSERT ... WITH ... SELECT',
      ["INSERT INTO {p} WITH s AS (SELECT 1 AS id, 'a' AS v) SELECT * FROM s", "SELECT COUNT(*) FROM {p}"], [['1']]),
    d('insert_overwrite', 'INSERT', 'INSERT OVERWRITE INTO',
      ["INSERT INTO {p} VALUES (1, 'a')", "INSERT OVERWRITE INTO {p} VALUES (2, 'b')", "SELECT id FROM {p}"], [['2']],
      ["INSERT INTO {p} VALUES (1, 'a')", "INSERT OVERWRITE {p} VALUES (2, 'b')", "SELECT id FROM {p}"]),
    d('insert_default_kw', 'INSERT', 'VALUES 中使用 DEFAULT',
      ["INSERT INTO {p} VALUES (1, DEFAULT)", "SELECT v FROM {p}"], [['x']],
      setup=["CREATE OR REPLACE TABLE {p} (id INT, v VARCHAR DEFAULT 'x')"]),
    d('insert_default_omit', 'INSERT', '省略列取 DEFAULT',
      ["INSERT INTO {p} (id) VALUES (1)", "SELECT v FROM {p}"], [['x']],
      setup=["CREATE OR REPLACE TABLE {p} (id INT, v VARCHAR DEFAULT 'x')"]),
    d('insert_variant', 'INSERT', 'INSERT ... SELECT PARSE_JSON',
      ["INSERT INTO {p} SELECT 1, PARSE_JSON('{\"a\":1}')", "SELECT v:a FROM {p}"], [['1']],
      setup=["CREATE OR REPLACE TABLE {p} (id INT, v VARIANT)"]),
    d('insert_all', 'INSERT', 'INSERT ALL（无条件多表）',
      ["INSERT ALL INTO {p}_a INTO {p}_b SELECT id, name FROM emp",
       "SELECT (SELECT COUNT(*) FROM {p}_a), (SELECT COUNT(*) FROM {p}_b)"], [['6', '6']],
      setup=["CREATE OR REPLACE TABLE {p}_a (id INT, v VARCHAR)", "CREATE OR REPLACE TABLE {p}_b (id INT, v VARCHAR)"],
      cleanup=["DROP TABLE IF EXISTS {p}_a", "DROP TABLE IF EXISTS {p}_b"]),
    d('insert_first', 'INSERT', 'INSERT FIRST WHEN ... THEN INTO',
      ["INSERT FIRST WHEN salary >= 100 THEN INTO {p}_a (id, v) VALUES (id, name) "
       "WHEN salary >= 80 THEN INTO {p}_b (id, v) VALUES (id, name) "
       "ELSE INTO {p}_c (id, v) VALUES (id, name) SELECT id, name, salary FROM emp",
       "SELECT (SELECT COUNT(*) FROM {p}_a), (SELECT COUNT(*) FROM {p}_b), (SELECT COUNT(*) FROM {p}_c)"],
      [['3', '2', '1']],
      setup=["CREATE OR REPLACE TABLE {p}_a (id INT, v VARCHAR)", "CREATE OR REPLACE TABLE {p}_b (id INT, v VARCHAR)",
             "CREATE OR REPLACE TABLE {p}_c (id INT, v VARCHAR)"],
      cleanup=["DROP TABLE IF EXISTS {p}_a", "DROP TABLE IF EXISTS {p}_b", "DROP TABLE IF EXISTS {p}_c"]),
    d('insert_all_when', 'INSERT', 'INSERT ALL WHEN（条件多表）',
      ["INSERT ALL WHEN dept = 'eng' THEN INTO {p}_a (id, v) VALUES (id, name) "
       "WHEN salary < 100 THEN INTO {p}_b (id, v) VALUES (id, name) SELECT id, name, dept, salary FROM emp",
       "SELECT (SELECT COUNT(*) FROM {p}_a), (SELECT COUNT(*) FROM {p}_b)"], [['3', '3']],
      setup=["CREATE OR REPLACE TABLE {p}_a (id INT, v VARCHAR)", "CREATE OR REPLACE TABLE {p}_b (id INT, v VARCHAR)"],
      cleanup=["DROP TABLE IF EXISTS {p}_a", "DROP TABLE IF EXISTS {p}_b"]),
    d('insert_not_null', 'INSERT', 'NOT NULL 约束拒绝 NULL',
      ["INSERT INTO {p} VALUES (NULL, 'a')"], expect_error=True,
      setup=["CREATE OR REPLACE TABLE {p} (id INT NOT NULL, v VARCHAR)"]),
    # --- UPDATE ---
    d('update', 'UPDATE', 'UPDATE ... WHERE',
      ["UPDATE {p} SET v = 'z' WHERE id = 1", "SELECT COUNT(*) FROM {p} WHERE v = 'z'"], [['1']], setup=T6),
    d('update_multi', 'UPDATE', 'UPDATE 多列 + 表达式',
      ["UPDATE {p} SET id = id + 10, v = UPPER(v) WHERE id = 1", "SELECT id, v FROM {p} WHERE id = 11"],
      [['11', 'ALICE']], setup=T6),
    d('update_from', 'UPDATE', 'UPDATE ... FROM（关联更新）',
      ["UPDATE {p} t SET v = e.dept FROM emp e WHERE t.id = e.id", "SELECT v FROM {p} WHERE id = 4"], [['sales']],
      setup=T6),
    d('update_subquery', 'UPDATE', 'UPDATE SET = (子查询)',
      ["UPDATE {p} SET v = (SELECT dept FROM emp WHERE emp.id = {p}.id)", "SELECT v FROM {p} WHERE id = 6"], [['hr']],
      ["UPDATE {p} SET v = e.dept FROM emp e WHERE {p}.id = e.id", "SELECT v FROM {p} WHERE id = 6"],
      'Databend 的 UPDATE SET 不能含子查询，改写为 UPDATE ... FROM', setup=T6),
    d('update_cte_from', 'UPDATE', 'UPDATE ... FROM (WITH ... 子查询)',
      ["UPDATE {p} SET v = s.d FROM (WITH x AS (SELECT id, dept AS d FROM emp) SELECT * FROM x) s WHERE {p}.id = s.id",
       "SELECT v FROM {p} WHERE id = 1"], [['eng']], setup=T6),
    # --- DELETE ---
    d('delete', 'DELETE', 'DELETE ... WHERE',
      ["DELETE FROM {p} WHERE id > 4", "SELECT COUNT(*) FROM {p}"], [['4']], setup=T6),
    d('delete_all', 'DELETE', 'DELETE 全表', ["DELETE FROM {p}", "SELECT COUNT(*) FROM {p}"], [['0']], setup=T6),
    d('delete_using', 'DELETE', 'DELETE ... USING（关联删除）',
      ["DELETE FROM {p} USING emp e WHERE {p}.id = e.id AND e.dept = 'eng'", "SELECT COUNT(*) FROM {p}"], [['3']],
      ["DELETE FROM {p} WHERE id IN (SELECT id FROM emp WHERE dept = 'eng')", "SELECT COUNT(*) FROM {p}"],
      setup=T6),
    d('delete_subquery', 'DELETE', 'DELETE ... WHERE IN (子查询)',
      ["DELETE FROM {p} WHERE id IN (SELECT id FROM emp WHERE dept = 'eng')", "SELECT COUNT(*) FROM {p}"], [['3']],
      setup=T6),
    d('delete_exists', 'DELETE', 'DELETE ... WHERE EXISTS',
      ["DELETE FROM {p} WHERE EXISTS (SELECT 1 FROM emp e WHERE e.id = {p}.id AND e.salary < 90)",
       "SELECT COUNT(*) FROM {p}"], [['4']], setup=T6),
    # --- TRUNCATE ---
    d('truncate', 'TRUNCATE', 'TRUNCATE TABLE', ["TRUNCATE TABLE {p}", "SELECT COUNT(*) FROM {p}"], [['0']], setup=T6),
    d('truncate_if_exists', 'TRUNCATE', 'TRUNCATE TABLE IF EXISTS',
      ["TRUNCATE TABLE IF EXISTS {p}", "SELECT COUNT(*) FROM {p}"], [['0']],
      ["TRUNCATE TABLE {p}", "SELECT COUNT(*) FROM {p}"], setup=T6),
    # --- 事务 ---
    d('txn_commit', '事务', 'BEGIN ... COMMIT',
      ["BEGIN", "INSERT INTO {p} VALUES (1, 'a')", "INSERT INTO {p} VALUES (2, 'b')", "COMMIT",
       "SELECT COUNT(*) FROM {p}"], [['2']]),
    d('txn_rollback', '事务', 'BEGIN TRANSACTION ... ROLLBACK',
      ["BEGIN TRANSACTION", "INSERT INTO {p} VALUES (1, 'a')", "ROLLBACK", "SELECT COUNT(*) FROM {p}"], [['0']]),
    d('txn_start', '事务', 'START TRANSACTION',
      ["START TRANSACTION", "INSERT INTO {p} VALUES (1, 'a')", "COMMIT", "SELECT COUNT(*) FROM {p}"], [['1']],
      ["BEGIN", "INSERT INTO {p} VALUES (1, 'a')", "COMMIT", "SELECT COUNT(*) FROM {p}"]),
    d('txn_multi_dml', '事务', '事务内 INSERT + UPDATE + DELETE 回滚',
      ["BEGIN", "INSERT INTO {p} VALUES (7, 'g')", "UPDATE {p} SET v = 'z'", "DELETE FROM {p} WHERE id = 1",
       "ROLLBACK", "SELECT COUNT(*), COUNT_IF(v = 'z') FROM {p}"], [['6', '0']], setup=T6),
    d('txn_read_own_writes', '事务', '事务内读到自己的写入',
      ["BEGIN", "INSERT INTO {p} VALUES (1, 'a')", "SELECT COUNT(*) FROM {p}"], [['1']],
      ),
]
