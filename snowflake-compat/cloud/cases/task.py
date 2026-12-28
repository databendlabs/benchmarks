"""TASK. Each case creates its own task(s) and drops them in cleanup; none is left resumed."""

LOG = "CREATE OR REPLACE TABLE sf_compat.{p}_log (ts TIMESTAMP)"
BODY = "INSERT INTO sf_compat.{p}_log SELECT CURRENT_TIMESTAMP()"
CLEAN = ["ALTER TASK IF EXISTS {p}_child SUSPEND", "ALTER TASK IF EXISTS {p} SUSPEND",
         "DROP TASK IF EXISTS {p}_child", "DROP TASK IF EXISTS {p}_root2", "DROP TASK IF EXISTS {p}",
         "DROP TABLE IF EXISTS sf_compat.{p}_log", "DROP STREAM IF EXISTS sf_compat.{p}_s",
         "DROP PROCEDURE IF EXISTS {p}_proc()"]
SF_BASE = f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = default SCHEDULE = '60 MINUTE' AS {BODY}"
DB_BASE = f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS {BODY}"


def k(id_, group, feature, sf, expect=None, db=None, note='', setup=(LOG,), **kw):
    # Statements after the base task are what is tested; the base task itself is created in
    # setup with Databend syntax so ALTER / SHOW / EXECUTE are scored on their own syntax.
    if isinstance(sf, list) and sf and sf[0] == SF_BASE:
        setup = tuple(setup) + (DB_BASE,)
        sf = sf[1:]
        if isinstance(db, list) and db and db[0] == DB_BASE:
            db = db[1:]
    c = dict(id=f'task.{id_}', group=group, feature=feature, sf=[sf] if isinstance(sf, str) else sf,
             expect=expect, note=note, setup=list(setup), cleanup=CLEAN)
    if db:
        c['db'] = [db] if isinstance(db, str) else db
    c.update(kw)
    return c


CASES = [
    # --- 创建 ---
    k('schedule_minute', '创建', "WAREHOUSE = wh SCHEDULE = 'n MINUTE'", SF_BASE, None, DB_BASE,
      "Databend: WAREHOUSE 写成字符串 'wh'，SCHEDULE 不加引号（SCHEDULE = 60 MINUTE）"),
    k('schedule_cron', '创建', "SCHEDULE = 'USING CRON <expr> <tz>'",
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = default SCHEDULE = 'USING CRON 0 3 * * * UTC' AS {BODY}", None,
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = 'default' SCHEDULE = USING CRON '0 0 3 * * *' 'UTC' AS {BODY}",
      'Databend 的 cron 有 6 个字段（含秒），表达式和时区分别加引号'),
    k('if_not_exists', '创建', 'CREATE TASK IF NOT EXISTS',
      f"CREATE TASK IF NOT EXISTS {{p}} WAREHOUSE = default SCHEDULE = '60 MINUTE' AS {BODY}", None,
      f"CREATE TASK IF NOT EXISTS {{p}} WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS {BODY}"),
    k('comment', '创建', "COMMENT = '...'",
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = default SCHEDULE = '60 MINUTE' COMMENT = 'demo' AS {BODY}", None,
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = 'default' SCHEDULE = 60 MINUTE COMMENT = 'demo' AS {BODY}"),
    k('suspend_after_failures', '创建', 'SUSPEND_TASK_AFTER_NUM_FAILURES = n',
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = default SCHEDULE = '60 MINUTE' SUSPEND_TASK_AFTER_NUM_FAILURES = 3 "
      f"AS {BODY}", None,
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = 'default' SCHEDULE = 60 MINUTE SUSPEND_TASK_AFTER_NUM_FAILURES = 3 "
      f"AS {BODY}"),
    k('session_param', '创建', "会话参数 TIMEZONE = 'UTC'",
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = default SCHEDULE = '60 MINUTE' TIMEZONE = 'UTC' AS {BODY}", None,
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = 'default' SCHEDULE = 60 MINUTE timezone = 'UTC' AS {BODY}"),
    k('timeout', '创建', 'USER_TASK_TIMEOUT_MS = n',
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = default SCHEDULE = '60 MINUTE' USER_TASK_TIMEOUT_MS = 60000 AS {BODY}",
      None, f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS {BODY}",
      'Databend 没有任务级超时参数，可通过语句或仓库超时设置控制'),
    k('allow_overlap', '创建', 'ALLOW_OVERLAPPING_EXECUTION = TRUE',
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = default SCHEDULE = '60 MINUTE' ALLOW_OVERLAPPING_EXECUTION = TRUE "
      f"AS {BODY}", None),
    k('serverless', '创建', 'Serverless 任务（不指定 WAREHOUSE）',
      f"CREATE OR REPLACE TASK {{p}} SCHEDULE = '60 MINUTE' USER_TASK_MANAGED_INITIAL_WAREHOUSE_SIZE = 'XSMALL' AS {BODY}",
      None, DB_BASE, 'Databend 任务必须指定 WAREHOUSE'),
    k('script_body', '创建', 'AS BEGIN ... END 多语句',
      f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = default SCHEDULE = '60 MINUTE' AS BEGIN {BODY}; {BODY}; END",
      None, f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS BEGIN {BODY}; {BODY}; END;"),
    k('call_proc', '创建', 'AS CALL procedure()',
      ["CREATE OR REPLACE PROCEDURE {p}_proc() RETURNS VARCHAR LANGUAGE SQL AS $$ BEGIN RETURN 'ok'; END; $$",
       "CREATE OR REPLACE TASK {p} WAREHOUSE = default SCHEDULE = '60 MINUTE' AS CALL {p}_proc()"], None,
      ["CREATE OR REPLACE PROCEDURE {p}_proc() RETURNS VARCHAR LANGUAGE SQL AS $$ BEGIN RETURN 'ok'; END; $$",
       "CREATE OR REPLACE TASK {p} WAREHOUSE = 'default' SCHEDULE = 60 MINUTE AS CALL PROCEDURE {p}_proc()"]),
    # --- DAG 与条件 ---
    k('after', 'DAG 与条件', 'AFTER 前置任务（DAG）',
      [f"CREATE OR REPLACE TASK {{p}}_child WAREHOUSE = default AFTER {{p}} AS {BODY}"], None,
      [f"CREATE OR REPLACE TASK {{p}}_child WAREHOUSE = 'default' AFTER '{{p}}' AS {BODY}"], setup=(LOG, DB_BASE)),
    k('when_stream', 'DAG 与条件', "WHEN SYSTEM$STREAM_HAS_DATA('s')",
      [f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = default SCHEDULE = '1 MINUTE' "
       f"WHEN SYSTEM$STREAM_HAS_DATA('sf_compat.{{p}}_s') AS {BODY}"], None,
      [f"CREATE OR REPLACE TASK {{p}} WAREHOUSE = 'default' SCHEDULE = 1 MINUTE "
       f"WHEN STREAM_STATUS('sf_compat.{{p}}_s') AS {BODY}"], 'Databend 用 STREAM_STATUS(\'db.stream\')',
      setup=(LOG, "CREATE OR REPLACE STREAM sf_compat.{p}_s ON TABLE sf_compat.{p}_log")),
    k('add_after', 'DAG 与条件', 'ALTER TASK ... ADD AFTER（多前置任务）',
      [f"CREATE OR REPLACE TASK {{p}}_root2 WAREHOUSE = default AFTER {{p}} AS {BODY}",
       f"CREATE OR REPLACE TASK {{p}}_child WAREHOUSE = default AFTER {{p}} AS {BODY}",
       "ALTER TASK {p}_child ADD AFTER {p}_root2"], None,
      [f"CREATE OR REPLACE TASK {{p}}_root2 WAREHOUSE = 'default' AFTER '{{p}}' AS {BODY}",
       f"CREATE OR REPLACE TASK {{p}}_child WAREHOUSE = 'default' AFTER '{{p}}' AS {BODY}",
       "ALTER TASK {p}_child ADD AFTER '{p}_root2'"], setup=(LOG, DB_BASE)),
    k('remove_after', 'DAG 与条件', 'ALTER TASK ... REMOVE AFTER',
      ["ALTER TASK {p}_child REMOVE AFTER {p}"], None, ["ALTER TASK {p}_child REMOVE AFTER '{p}'"],
      setup=(LOG, DB_BASE, f"CREATE OR REPLACE TASK {{p}}_child WAREHOUSE = 'default' AFTER '{{p}}' AS {BODY}")),
    k('finalize', 'DAG 与条件', 'FINALIZE = root（收尾任务）',
      [f"CREATE OR REPLACE TASK {{p}}_child WAREHOUSE = default FINALIZE = {{p}} AS {BODY}"], None,
      setup=(LOG, DB_BASE)),
    # --- 修改与运行 ---
    k('resume_suspend', '修改与运行', 'ALTER TASK RESUME / SUSPEND',
      [SF_BASE, "ALTER TASK {p} RESUME", "ALTER TASK {p} SUSPEND"], None,
      [DB_BASE, "ALTER TASK {p} RESUME", "ALTER TASK {p} SUSPEND"]),
    k('set_schedule', '修改与运行', 'ALTER TASK SET SCHEDULE',
      [SF_BASE, "ALTER TASK {p} SET SCHEDULE = '120 MINUTE'"], None,
      [DB_BASE, "ALTER TASK {p} SET SCHEDULE = 120 MINUTE"]),
    k('set_warehouse', '修改与运行', 'ALTER TASK SET WAREHOUSE',
      [SF_BASE, "ALTER TASK {p} SET WAREHOUSE = default"], None,
      [DB_BASE, "ALTER TASK {p} SET WAREHOUSE = 'default'"]),
    k('set_comment', '修改与运行', "ALTER TASK SET COMMENT", [SF_BASE, "ALTER TASK {p} SET COMMENT = 'x'"], None,
      [DB_BASE, "ALTER TASK {p} SET COMMENT = 'x'"]),
    k('modify_as', '修改与运行', 'ALTER TASK MODIFY AS', [SF_BASE, f"ALTER TASK {{p}} MODIFY AS {BODY}"], None,
      [DB_BASE, f"ALTER TASK {{p}} MODIFY AS {BODY}"]),
    k('modify_when', '修改与运行', 'ALTER TASK MODIFY WHEN',
      ["ALTER TASK {p} MODIFY WHEN SYSTEM$STREAM_HAS_DATA('sf_compat.{p}_s')"], None,
      ["ALTER TASK {p} MODIFY WHEN STREAM_STATUS('sf_compat.{p}_s')"],
      setup=(LOG, "CREATE OR REPLACE STREAM sf_compat.{p}_s ON TABLE sf_compat.{p}_log", DB_BASE)),
    k('execute', '修改与运行', 'EXECUTE TASK（手动运行一次）', [SF_BASE, "EXECUTE TASK {p}"], None,
      [DB_BASE, "EXECUTE TASK {p}"]),
    # --- 查看与历史 ---
    k('show', '查看与历史', 'SHOW TASKS LIKE', [SF_BASE, "SHOW TASKS LIKE '{p}'"], None,
      [DB_BASE, "SHOW TASKS LIKE '{p}'"]),
    k('desc', '查看与历史', 'DESCRIBE TASK', [SF_BASE, "DESC TASK {p}"], None, [DB_BASE, "DESC TASK {p}"]),
    k('drop', '查看与历史', 'DROP TASK', [SF_BASE, "DROP TASK {p}"], None, [DB_BASE, "DROP TASK {p}"]),
    k('history', '查看与历史', 'INFORMATION_SCHEMA.TASK_HISTORY()',
      [SF_BASE, "EXECUTE TASK {p}", "SELECT * FROM TABLE(INFORMATION_SCHEMA.TASK_HISTORY(TASK_NAME => '{p}'))"], None,
      [DB_BASE, "EXECUTE TASK {p}", "SELECT * FROM TASK_HISTORY(task_name => '{p}')"]),
    k('dependents', '查看与历史', 'INFORMATION_SCHEMA.TASK_DEPENDENTS()',
      [SF_BASE, "SELECT COUNT(*) FROM TABLE(INFORMATION_SCHEMA.TASK_DEPENDENTS(TASK_NAME => '{p}'))"], None),
]
