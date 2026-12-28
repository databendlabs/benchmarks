"""Secure data sharing (provider and consumer).

The test account shares to itself: it is both provider and consumer ({tenant} is CURRENT_TENANT_ID()).
Databend needs a CONNECTION on the share before tables or accounts are added; the connection here uses
placeholder S3 credentials and is created in setup.
"""

TBL = ["CREATE OR REPLACE TABLE sf_compat.{p}_t (id INT, v VARCHAR)",
       "INSERT INTO sf_compat.{p}_t VALUES (1, 'a'), (2, 'b'), (3, 'c')"]
CONN = "CREATE OR REPLACE CONNECTION {p}_conn STORAGE_TYPE = 's3' ACCESS_KEY_ID = 'AKIAEXAMPLE' SECRET_ACCESS_KEY = 'placeholder'"
SHARE = "CREATE SHARE {p}"                                  # Snowflake-compatible form
DB_SHARE = "CREATE SHARE {p} CONNECTION = {p}_conn"          # Databend form with a connection
GRANTS = ["GRANT USAGE ON DATABASE sf_compat TO SHARE {p}", "GRANT SELECT ON TABLE sf_compat.{p}_t TO SHARE {p}"]
SELF = "ALTER SHARE {p} ADD ACCOUNTS = {tenant}"
CONSUMER = "CREATE DATABASE {p}_db FROM SHARE {tenant}.{p}"
# Provider side fully configured with Databend syntax, shared to the test account itself.
READY = TBL + [CONN, DB_SHARE] + GRANTS + [SELF]
CLEAN = ["DROP DATABASE IF EXISTS {p}_db", "DROP SHARE IF EXISTS {p}", "DROP SHARE IF EXISTS {p}_2",
         "DROP CONNECTION IF EXISTS {p}_conn", "DROP VIEW IF EXISTS sf_compat.{p}_v",
         "DROP TABLE IF EXISTS sf_compat.{p}_t", "DROP TABLE IF EXISTS sf_compat.{p}_t2", "DROP ROLE IF EXISTS {p}_r"]


def sh(id_, group, feature, sf, expect=None, db=None, note='', setup=(), **kw):
    c = dict(id=f'share.{id_}', group=group, feature=feature, sf=[sf] if isinstance(sf, str) else list(sf),
             expect=expect, note=note, setup=list(setup), cleanup=CLEAN)
    if db:
        c['db'] = [db] if isinstance(db, str) else list(db)
    c.update(kw)
    return c


CASES = [
    # --- 创建与管理 ---
    sh('create', '创建与管理', 'CREATE SHARE', SHARE),
    sh('create_or_replace', '创建与管理', 'CREATE OR REPLACE SHARE', "CREATE OR REPLACE SHARE {p}"),
    sh('create_if_not_exists', '创建与管理', 'CREATE SHARE IF NOT EXISTS',
       ["CREATE SHARE IF NOT EXISTS {p}", "CREATE SHARE IF NOT EXISTS {p}"]),
    sh('create_comment', '创建与管理', "CREATE SHARE ... COMMENT = '...'", "CREATE SHARE {p} COMMENT = 'demo'"),
    sh('alter_comment', '创建与管理', 'ALTER SHARE ... SET COMMENT', "ALTER SHARE {p} SET COMMENT = 'x'", setup=(SHARE,)),
    sh('alter_if_exists', '创建与管理', 'ALTER SHARE IF EXISTS', "ALTER SHARE IF EXISTS {p} SET COMMENT = 'x'",
       setup=(SHARE,)),
    sh('unset_comment', '创建与管理', 'ALTER SHARE ... UNSET COMMENT', "ALTER SHARE {p} UNSET COMMENT", None,
       "ALTER SHARE {p} SET COMMENT = ''", setup=("CREATE SHARE {p} COMMENT = 'x'",)),
    sh('drop', '创建与管理', 'DROP SHARE', "DROP SHARE {p}", setup=(SHARE,)),
    sh('drop_if_exists', '创建与管理', 'DROP SHARE IF EXISTS', "DROP SHARE IF EXISTS {p}_2"),
    sh('show', '创建与管理', 'SHOW SHARES', "SHOW SHARES", setup=(SHARE,)),
    sh('show_like', '创建与管理', "SHOW SHARES LIKE '...'", "SHOW SHARES LIKE '{p}'", setup=(SHARE,)),
    sh('desc', '创建与管理', 'DESC SHARE', "DESC SHARE {p}", setup=READY),
    sh('describe', '创建与管理', 'DESCRIBE SHARE', "DESCRIBE SHARE {p}", setup=READY),
    # --- 授权对象 ---
    sh('grant_database', '授权对象', 'GRANT USAGE ON DATABASE ... TO SHARE',
       "GRANT USAGE ON DATABASE sf_compat TO SHARE {p}", setup=(SHARE,)),
    sh('grant_schema', '授权对象', 'GRANT USAGE ON SCHEMA ... TO SHARE',
       ["GRANT USAGE ON DATABASE sf_compat TO SHARE {p}", "GRANT USAGE ON SCHEMA sf_compat.public TO SHARE {p}"], None,
       ["GRANT USAGE ON DATABASE sf_compat TO SHARE {p}"], '没有 schema 层级，授权 database 即可', setup=(SHARE,)),
    sh('grant_table', '授权对象', 'GRANT SELECT ON TABLE ... TO SHARE',
       GRANTS, None, ["ALTER SHARE {p} SET CONNECTION = {p}_conn"] + GRANTS,
       '授权表之前 share 必须先设置 CONNECTION（ALTER SHARE ... SET CONNECTION）；Snowflake 没有这一步',
       setup=TBL + [CONN, SHARE]),
    sh('grant_table_with_conn', '授权对象', 'GRANT SELECT ON TABLE（share 已有 CONNECTION）', GRANTS,
       setup=TBL + [CONN, DB_SHARE], note='前置的 CREATE SHARE ... CONNECTION 用 Databend 语法，只评估 GRANT 本身'),
    sh('grant_all_tables', '授权对象', 'GRANT SELECT ON ALL TABLES IN SCHEMA ... TO SHARE',
       ["GRANT USAGE ON DATABASE sf_compat TO SHARE {p}",
        "GRANT SELECT ON ALL TABLES IN SCHEMA sf_compat.public TO SHARE {p}"], None,
       ["GRANT USAGE ON DATABASE sf_compat TO SHARE {p}", "GRANT SELECT ON TABLE sf_compat.{p}_t TO SHARE {p}",
        "GRANT SELECT ON TABLE sf_compat.{p}_t2 TO SHARE {p}"], '只能逐个表授权',
       setup=TBL + ["CREATE OR REPLACE TABLE sf_compat.{p}_t2 (id INT)", CONN, DB_SHARE]),
    sh('grant_secure_view', '授权对象', 'GRANT SELECT ON VIEW（secure view）TO SHARE',
       ["GRANT USAGE ON DATABASE sf_compat TO SHARE {p}", "GRANT SELECT ON VIEW sf_compat.{p}_v TO SHARE {p}"],
       note='只能共享 FUSE 表，不能共享视图', setup=TBL + ["CREATE OR REPLACE VIEW sf_compat.{p}_v AS SELECT id FROM sf_compat.{p}_t",
                                             CONN, DB_SHARE]),
    sh('grant_reference_usage', '授权对象', 'GRANT REFERENCE_USAGE ON DATABASE ... TO SHARE',
       "GRANT REFERENCE_USAGE ON DATABASE sf_compat TO SHARE {p}", note='一个 share 只能授权一个 database，不支持跨库引用',
       setup=(CONN, DB_SHARE)),
    sh('grant_database_role', '授权对象', 'GRANT DATABASE ROLE ... TO SHARE',
       ["CREATE DATABASE ROLE sf_compat.{p}_dr", "GRANT DATABASE ROLE sf_compat.{p}_dr TO SHARE {p}"],
       note='没有 database role', setup=(CONN, DB_SHARE)),
    sh('revoke_table', '授权对象', 'REVOKE SELECT ON TABLE ... FROM SHARE',
       "REVOKE SELECT ON TABLE sf_compat.{p}_t FROM SHARE {p}", setup=TBL + [CONN, DB_SHARE] + GRANTS),
    sh('revoke_database', '授权对象', 'REVOKE USAGE ON DATABASE ... FROM SHARE',
       "REVOKE USAGE ON DATABASE sf_compat FROM SHARE {p}", setup=TBL + [CONN, DB_SHARE] + GRANTS),
    sh('show_grants_to_share', '授权对象', 'SHOW GRANTS TO SHARE', "SHOW GRANTS TO SHARE {p}", None, "DESC SHARE {p}",
       '用 DESC SHARE 查看 share 授权的对象', setup=READY),
    sh('show_grants_of_share', '授权对象', 'SHOW GRANTS OF SHARE（查看消费者账号）', "SHOW GRANTS OF SHARE {p}", None,
       "SHOW SHARES LIKE '{p}'", 'SHOW SHARES 的 to 列列出消费者账号', setup=READY),
    # --- 消费者账号 ---
    sh('add_accounts_org', '消费者账号', 'ADD ACCOUNTS = org.account', "ALTER SHARE {p} ADD ACCOUNTS = myorg.consumer1",
       None, "ALTER SHARE {p} ADD ACCOUNTS = consumer1",
       '账号用租户 ID（CURRENT_TENANT_ID()），不是 org.account 形式', setup=(CONN, DB_SHARE)),
    sh('add_accounts', '消费者账号', 'ADD ACCOUNTS = acct1, acct2',
       "ALTER SHARE {p} ADD ACCOUNTS = consumer1, consumer2", setup=(CONN, DB_SHARE)),
    sh('add_accounts_no_conn', '消费者账号', 'ADD ACCOUNTS（share 未设置 CONNECTION）',
       "ALTER SHARE {p} ADD ACCOUNTS = consumer1", None,
       ["ALTER SHARE {p} SET CONNECTION = {p}_conn", "ALTER SHARE {p} ADD ACCOUNTS = consumer1"],
       '添加账号前 share 必须有 CONNECTION', setup=(CONN, SHARE)),
    sh('remove_accounts', '消费者账号', 'REMOVE ACCOUNTS', "ALTER SHARE {p} REMOVE ACCOUNTS = consumer1",
       setup=(CONN, DB_SHARE, "ALTER SHARE {p} ADD ACCOUNTS = consumer1")),
    sh('set_accounts', '消费者账号', 'SET ACCOUNTS（替换全部账号）', "ALTER SHARE {p} SET ACCOUNTS = consumer1, consumer2",
       setup=(CONN, DB_SHARE)),
    sh('share_restrictions', '消费者账号', 'ADD ACCOUNTS ... SHARE_RESTRICTIONS = FALSE',
       "ALTER SHARE {p} ADD ACCOUNTS = consumer1 SHARE_RESTRICTIONS = FALSE", None,
       "ALTER SHARE {p} ADD ACCOUNTS = consumer1", '没有 SHARE_RESTRICTIONS（Business Critical 账号限制）参数',
       setup=(CONN, DB_SHARE)),
    sh('account_id', '消费者账号', '获取本账号标识 CURRENT_ACCOUNT()', "SELECT CURRENT_ACCOUNT() IS NOT NULL", [['true']],
       "SELECT CURRENT_TENANT_ID() IS NOT NULL", '用 CURRENT_TENANT_ID()'),
    # --- 消费者 ---
    sh('desc_inbound', '消费者', 'DESC SHARE provider.share', "DESC SHARE {tenant}.{p}", setup=READY),
    sh('create_db_from_share', '消费者', 'CREATE DATABASE ... FROM SHARE provider.share', CONSUMER, setup=READY),
    sh('show_tables_shared', '消费者', 'SHOW TABLES IN DATABASE shared_db',
       [CONSUMER, "SHOW TABLES IN DATABASE {p}_db"], None, [CONSUMER, "SHOW TABLES FROM {p}_db"], setup=READY),
    sh('shared_read_only', '消费者', '共享库只读（INSERT 报错）',
       [CONSUMER, "INSERT INTO {p}_db.{p}_t VALUES (9, 'z')"], expect_error=True, setup=READY),
    sh('imported_privileges', '消费者', 'GRANT IMPORTED PRIVILEGES ON DATABASE ... TO ROLE',
       [CONSUMER, "GRANT IMPORTED PRIVILEGES ON DATABASE {p}_db TO ROLE {p}_r"], None,
       [CONSUMER, "GRANT SELECT ON {p}_db.* TO ROLE {p}_r"], '共享库的所有者用普通 GRANT 给本账号其他角色授权',
       setup=READY + ["CREATE ROLE IF NOT EXISTS {p}_r"]),
    sh('stream_on_shared', '消费者', '在共享表上建 STREAM（提供方已开启变更跟踪）',
       [CONSUMER, "CREATE STREAM sf_compat.{p}_s ON TABLE {p}_db.{p}_t"],
       note='前置的开启变更跟踪用 Databend 语法（Snowflake 写法见 DDL 的 CHANGE_TRACKING 一项）。必须在授权表之前开启；'
            '授权后再开启，消费方建 STREAM 会报 Shared table binding is stale，需要重新授权该表',
       setup=TBL + ["ALTER TABLE sf_compat.{p}_t SET OPTIONS (change_tracking = true)", CONN, DB_SHARE] + GRANTS + [SELF],
       cleanup=["DROP STREAM IF EXISTS sf_compat.{p}_s"] + CLEAN),
    sh('drop_shared_db', '消费者', 'DROP DATABASE（共享库）', [CONSUMER, "DROP DATABASE {p}_db"], setup=READY),
]
