"""Stage: create / alter / drop / show, file operations, querying staged files, URLs, privileges.

Files are produced in setup by unloading the emp fixture with Databend syntax; only `sf` is the Snowflake form.
External stages are created with placeholder credentials and never accessed.
"""
import base64
import json

ST = "CREATE OR REPLACE STAGE {p}_st"
FF = "CREATE OR REPLACE FILE FORMAT {p}_ff TYPE = CSV"
PQFF = "CREATE OR REPLACE FILE FORMAT {p}_pqff TYPE = PARQUET"
JSFF = "CREATE OR REPLACE FILE FORMAT {p}_jsff TYPE = NDJSON"
SRC = "(SELECT id, name, salary FROM emp)"
CSV = f"COPY INTO @{{p}}_st/csv/ FROM {SRC} FILE_FORMAT = (TYPE = CSV)"
ONE = (f"COPY INTO @{{p}}_st/one/emp.csv FROM {SRC} FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE "
       "USE_RAW_PATH = TRUE INCLUDE_QUERY_ID = FALSE")
PQ = f"COPY INTO @{{p}}_st/pq/ FROM {SRC} FILE_FORMAT = (TYPE = PARQUET)"
JS = f"COPY INTO @{{p}}_st/js/ FROM {SRC} FILE_FORMAT = (TYPE = NDJSON)"
# Placeholder service-account JSON (no real key); Databend only checks the credential shape when creating the stage.
GCS_CRED = base64.b64encode(json.dumps({
    'type': 'service_account', 'project_id': 'example', 'private_key_id': '0', 'private_key': 'placeholder',
    'client_email': 'sa@example.iam.gserviceaccount.com', 'client_id': '0',
    'token_uri': 'https://oauth2.googleapis.com/token'}).encode()).decode()
AWS = "CREDENTIALS = (AWS_KEY_ID = 'AKIAEXAMPLE' AWS_SECRET_KEY = 'placeholder')"
DBAWS = "CONNECTION = (ACCESS_KEY_ID = 'AKIAEXAMPLE' SECRET_ACCESS_KEY = 'placeholder')"
CLEAN = ["DROP STAGE IF EXISTS {p}_st", "DROP STAGE IF EXISTS {p}_st2", "DROP STAGE IF EXISTS {p}_tmp",
         "DROP STAGE IF EXISTS {p}_ext", "DROP TABLE IF EXISTS {p}_x", "DROP FILE FORMAT IF EXISTS {p}_ff",
         "DROP FILE FORMAT IF EXISTS {p}_pqff", "DROP FILE FORMAT IF EXISTS {p}_jsff",
         "DROP CONNECTION IF EXISTS {p}_conn", "DROP ROLE IF EXISTS {p}_r"]


def s(id_, group, feature, sf, expect=None, db=None, note='', setup=(ST,), **kw):
    c = dict(id=f'stage.{id_}', group=group, feature=feature, sf=[sf] if isinstance(sf, str) else list(sf),
             expect=expect, note=note, setup=list(setup), cleanup=CLEAN)
    if db:
        c['db'] = [db] if isinstance(db, str) else list(db)
    c.update(kw)
    return c


FILES = (ST, CSV)
TRUE = [['true']]
SIX = [['6']]

CASES = [
    # --- 内部 Stage ---
    s('create', '内部 Stage', 'CREATE STAGE', "CREATE STAGE {p}_st2", setup=()),
    s('create_or_replace', '内部 Stage', 'CREATE OR REPLACE STAGE', "CREATE OR REPLACE STAGE {p}_st"),
    s('create_if_not_exists', '内部 Stage', 'CREATE STAGE IF NOT EXISTS',
      ["CREATE STAGE IF NOT EXISTS {p}_st", "CREATE STAGE IF NOT EXISTS {p}_st"]),
    s('create_temporary', '内部 Stage', 'CREATE TEMPORARY STAGE', "CREATE TEMPORARY STAGE {p}_tmp", None,
      "CREATE STAGE {p}_tmp", 'Databend 没有临时 stage，用普通 stage 并在会话结束时删除', setup=()),
    s('file_format_inline', '内部 Stage', 'FILE_FORMAT = (TYPE = CSV ...) + COMMENT',
      "CREATE OR REPLACE STAGE {p}_st FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1) COMMENT = 'demo'", setup=()),
    s('file_format_name', '内部 Stage', "FILE_FORMAT = (FORMAT_NAME = 'ff')",
      "CREATE OR REPLACE STAGE {p}_st FILE_FORMAT = (FORMAT_NAME = '{p}_ff')", setup=(FF,)),
    s('stage_format_used', '内部 Stage', 'COPY 时使用 Stage 上的 FILE_FORMAT',
      ["CREATE OR REPLACE STAGE {p}_st FILE_FORMAT = (TYPE = CSV)", CSV,
       "CREATE OR REPLACE TABLE {p}_x (id INT, name VARCHAR, salary DECIMAL(10,2))",
       "COPY INTO {p}_x FROM @{p}_st/csv/", "SELECT COUNT(*) FROM {p}_x"], SIX, setup=()),
    s('copy_options', '内部 Stage', 'COPY_OPTIONS = (ON_ERROR = CONTINUE)',
      "CREATE OR REPLACE STAGE {p}_st COPY_OPTIONS = (ON_ERROR = CONTINUE)", None, "CREATE OR REPLACE STAGE {p}_st",
      'Databend 的 stage 不保存 COPY 选项，写在每条 COPY INTO 上', setup=()),
    s('encryption', '内部 Stage', "ENCRYPTION = (TYPE = 'SNOWFLAKE_SSE')",
      "CREATE OR REPLACE STAGE {p}_st ENCRYPTION = (TYPE = 'SNOWFLAKE_SSE')", None, "CREATE OR REPLACE STAGE {p}_st",
      '内部 stage 不接受 ENCRYPTION 参数，去掉即可', setup=()),
    s('directory', '内部 Stage', 'DIRECTORY = (ENABLE = TRUE)',
      "CREATE OR REPLACE STAGE {p}_st DIRECTORY = (ENABLE = TRUE)", None, "CREATE OR REPLACE STAGE {p}_st",
      '没有目录表；文件清单用 LIST 或 LIST_STAGE() 实时读取', setup=()),
    s('clone', '内部 Stage', 'CREATE STAGE ... CLONE', "CREATE STAGE {p}_st2 CLONE {p}_st"),
    # --- 外部 Stage ---
    s('ext_s3_credentials', '外部 Stage', "URL = 's3://...' CREDENTIALS = (AWS_KEY_ID ...)",
      f"CREATE OR REPLACE STAGE {{p}}_ext URL = 's3://example-bucket/path/' {AWS}", None,
      f"CREATE OR REPLACE STAGE {{p}}_ext URL = 's3://example-bucket/path/' {DBAWS}",
      '凭据写在 CONNECTION = (ACCESS_KEY_ID ... SECRET_ACCESS_KEY ...)；只建 stage 不访问', setup=()),
    s('ext_storage_integration', '外部 Stage', 'URL + STORAGE_INTEGRATION = si',
      "CREATE OR REPLACE STAGE {p}_ext URL = 's3://example-bucket/path/' STORAGE_INTEGRATION = {p}_si", None,
      ["CREATE OR REPLACE CONNECTION {p}_conn STORAGE_TYPE = 's3' ACCESS_KEY_ID = 'AKIAEXAMPLE' "
       "SECRET_ACCESS_KEY = 'placeholder'",
       "CREATE OR REPLACE STAGE {p}_ext URL = 's3://example-bucket/path/' CONNECTION = (CONNECTION_NAME = '{p}_conn')"],
      'STORAGE INTEGRATION 对应 Databend 的 CONNECTION 对象', setup=()),
    s('ext_s3_role', '外部 Stage', 'CREDENTIALS = (AWS_ROLE = ...)',
      "CREATE OR REPLACE STAGE {p}_ext URL = 's3://example-bucket/path/' "
      "CREDENTIALS = (AWS_ROLE = 'arn:aws:iam::123456789012:role/demo')", None,
      "CREATE OR REPLACE STAGE {p}_ext URL = 's3://example-bucket/path/' "
      "CONNECTION = (ROLE_ARN = 'arn:aws:iam::123456789012:role/demo')", setup=()),
    s('ext_s3compat', '外部 Stage', "URL = 's3compat://...' ENDPOINT = '...'",
      f"CREATE OR REPLACE STAGE {{p}}_ext URL = 's3compat://example-bucket/path/' ENDPOINT = 'storage.googleapis.com' {AWS}",
      None,
      "CREATE OR REPLACE STAGE {p}_ext URL = 's3://example-bucket/path/' CONNECTION = (ENDPOINT_URL = "
      "'https://storage.googleapis.com' ACCESS_KEY_ID = 'AKIAEXAMPLE' SECRET_ACCESS_KEY = 'placeholder')", setup=()),
    s('ext_azure', '外部 Stage', "URL = 'azure://...' CREDENTIALS = (AZURE_SAS_TOKEN ...)",
      "CREATE OR REPLACE STAGE {p}_ext URL = 'azure://acct.blob.core.windows.net/container/path/' "
      "CREDENTIALS = (AZURE_SAS_TOKEN = 'placeholder')", None,
      "CREATE OR REPLACE STAGE {p}_ext URL = 'azblob://container/path/' CONNECTION = (ENDPOINT_URL = "
      "'https://acct.blob.core.windows.net' ACCOUNT_NAME = 'acct' ACCOUNT_KEY = 'cGxhY2Vob2xkZXI=')",
      'Azure 用 azblob:// 协议，ACCOUNT_NAME / ACCOUNT_KEY 认证', setup=()),
    s('ext_gcs', '外部 Stage', "URL = 'gcs://...' STORAGE_INTEGRATION = si",
      "CREATE OR REPLACE STAGE {p}_ext URL = 'gcs://example-bucket/path/' STORAGE_INTEGRATION = {p}_si", None,
      f"CREATE OR REPLACE STAGE {{p}}_ext URL = 'gcs://example-bucket/path/' CONNECTION = (CREDENTIAL = '{GCS_CRED}')",
      'GCS 用 base64 编码的 service_account JSON 凭据（这里是占位值）', setup=()),
    s('ext_file_format', '外部 Stage', '外部 Stage + FILE_FORMAT',
      f"CREATE OR REPLACE STAGE {{p}}_ext URL = 's3://example-bucket/path/' {AWS} FILE_FORMAT = (TYPE = PARQUET)", None,
      f"CREATE OR REPLACE STAGE {{p}}_ext URL = 's3://example-bucket/path/' {DBAWS} FILE_FORMAT = (TYPE = PARQUET)",
      setup=()),
    # --- 修改与删除 ---
    s('alter_file_format', '修改与删除', 'ALTER STAGE ... SET FILE_FORMAT',
      "ALTER STAGE {p}_st SET FILE_FORMAT = (TYPE = CSV)"),
    s('alter_comment', '修改与删除', 'ALTER STAGE ... SET COMMENT', "ALTER STAGE {p}_st SET COMMENT = 'x'"),
    s('alter_if_exists', '修改与删除', 'ALTER STAGE IF EXISTS', "ALTER STAGE IF EXISTS {p}_st SET COMMENT = 'x'"),
    s('alter_url', '修改与删除', 'ALTER STAGE ... SET URL / CREDENTIALS',
      f"ALTER STAGE {{p}}_ext SET URL = 's3://example-bucket/other/' {AWS}", None,
      f"ALTER STAGE {{p}}_ext SET URL = 's3://example-bucket/other/' {DBAWS}",
      setup=(f"CREATE OR REPLACE STAGE {{p}}_ext URL = 's3://example-bucket/path/' {DBAWS}",)),
    s('alter_rename', '修改与删除', 'ALTER STAGE ... RENAME TO', "ALTER STAGE {p}_st RENAME TO {p}_st2"),
    s('alter_refresh', '修改与删除', 'ALTER STAGE ... REFRESH（目录表）', "ALTER STAGE {p}_st REFRESH", None,
      "SELECT COUNT(*) >= 0 FROM LIST_STAGE(location => '@{p}_st')", '没有目录表需要刷新，LIST_STAGE 读取的是实时文件清单'),
    s('drop', '修改与删除', 'DROP STAGE', "DROP STAGE {p}_st"),
    s('drop_if_exists', '修改与删除', 'DROP STAGE IF EXISTS', "DROP STAGE IF EXISTS {p}_st2", setup=()),
    s('desc', '修改与删除', 'DESC STAGE', "DESC STAGE {p}_st"),
    s('describe', '修改与删除', 'DESCRIBE STAGE', "DESCRIBE STAGE {p}_st"),
    s('show', '修改与删除', 'SHOW STAGES', "SHOW STAGES"),
    s('show_like', '修改与删除', "SHOW STAGES LIKE '...'", "SHOW STAGES LIKE '{p}%'"),
    s('show_in', '修改与删除', 'SHOW STAGES IN SCHEMA db.schema', "SHOW STAGES IN SCHEMA sf_compat.public", None,
      "SHOW STAGES", 'Databend 的 stage 是账号级对象，不属于某个 database / schema'),
    s('qualified_name', '修改与删除', '@db.schema.stage 限定名', "LIST @sf_compat.public.{p}_st", None, "LIST @{p}_st",
      'stage 不属于 schema，去掉库名前缀'),
    # --- 文件操作 ---
    s('list', '文件操作', 'LIST @stage', "LIST @{p}_st", setup=FILES),
    s('list_path', '文件操作', 'LIST @stage/path/', "LIST @{p}_st/csv/", setup=FILES),
    s('list_pattern', '文件操作', "LIST @stage PATTERN = '...'", "LIST @{p}_st PATTERN = '.*[.]csv'", setup=FILES),
    s('ls', '文件操作', 'LS @stage（LIST 别名）', "LS @{p}_st", None, "LIST @{p}_st", setup=FILES),
    s('list_query', '文件操作', '对 LIST 结果做 SQL 查询',
      ["LIST @{p}_st/csv/", "SELECT COUNT(*) >= 1 FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))"], TRUE,
      "SELECT COUNT(*) >= 1 FROM LIST_STAGE(location => '@{p}_st/csv/')", '用 LIST_STAGE() 表函数直接查询文件清单',
      setup=FILES),
    s('remove', '文件操作', 'REMOVE @stage/path/', ["REMOVE @{p}_st/csv/", "LIST @{p}_st/csv/"], [], setup=FILES),
    s('remove_pattern', '文件操作', "REMOVE @stage PATTERN = '...'",
      ["REMOVE @{p}_st PATTERN = '.*[.]csv'", "LIST @{p}_st"], [], setup=FILES),
    s('rm', '文件操作', 'RM @stage（REMOVE 别名）', ["RM @{p}_st/csv/", "LIST @{p}_st/csv/"], [],
      ["REMOVE @{p}_st/csv/", "LIST @{p}_st/csv/"], setup=FILES),
    s('user_stage', '文件操作', '用户 Stage @~', ["COPY INTO @~/{p}/ FROM emp FILE_FORMAT = (TYPE = CSV)",
                                               "LIST @~/{p}/", "REMOVE @~/{p}/"], setup=(),
      cleanup=["REMOVE @~/{p}/"] + CLEAN),
    s('table_stage', '文件操作', '表 Stage @%table', "LIST @%emp", None, "LIST @{p}_st",
      '没有表 stage，改用命名 stage 或用户 stage @~'),
    s('put', '文件操作', 'PUT file://... @stage', "PUT file:///tmp/emp.csv @{p}_st/up/", None,
      "PRESIGN UPLOAD @{p}_st/up/emp.csv", 'PUT 是客户端命令；通过 HTTP API 时先 PRESIGN UPLOAD 生成上传 URL，再用 HTTP PUT 上传'),
    s('get', '文件操作', 'GET @stage file://...', "GET @{p}_st/one/emp.csv file:///tmp/", None,
      "PRESIGN DOWNLOAD @{p}_st/one/emp.csv", 'GET 是客户端命令；用 PRESIGN DOWNLOAD 生成下载 URL',
      setup=(ST, ONE)),
    # --- 文件 URL ---
    s('presigned_url', '文件 URL', "GET_PRESIGNED_URL(@stage, 'path')",
      "SELECT GET_PRESIGNED_URL(@{p}_st, 'one/emp.csv') IS NOT NULL", TRUE, "PRESIGN @{p}_st/one/emp.csv",
      '用 PRESIGN 语句代替函数', setup=(ST, ONE), db_expect=None),
    s('presign_expire', '文件 URL', 'GET_PRESIGNED_URL(..., expiration)',
      "SELECT GET_PRESIGNED_URL(@{p}_st, 'one/emp.csv', 600) IS NOT NULL", TRUE,
      "PRESIGN @{p}_st/one/emp.csv EXPIRE = 600", setup=(ST, ONE), db_expect=None),
    s('build_stage_file_url', '文件 URL', 'BUILD_STAGE_FILE_URL', "SELECT BUILD_STAGE_FILE_URL(@{p}_st, 'one/emp.csv')",
      setup=(ST, ONE)),
    s('build_scoped_file_url', '文件 URL', 'BUILD_SCOPED_FILE_URL',
      "SELECT BUILD_SCOPED_FILE_URL(@{p}_st, 'one/emp.csv')", setup=(ST, ONE)),
    s('get_stage_location', '文件 URL', 'GET_STAGE_LOCATION', "SELECT GET_STAGE_LOCATION(@{p}_st)", None,
      "SELECT url FROM system.stages WHERE name = '{p}_st'"),
    s('directory_table', '文件 URL', 'SELECT ... FROM DIRECTORY(@stage)',
      "SELECT COUNT(*) >= 1 FROM DIRECTORY(@{p}_st)", TRUE,
      "SELECT COUNT(*) >= 1 FROM LIST_STAGE(location => '@{p}_st')", setup=FILES),
    # --- 查询 Stage 文件 ---
    s('query_count', '查询 Stage 文件', "SELECT COUNT(*) FROM @stage (FILE_FORMAT => 'ff')",
      "SELECT COUNT(*) FROM @{p}_st/csv/ (FILE_FORMAT => '{p}_ff')", SIX,
      "SELECT COUNT($1) FROM @{p}_st/csv/ (FILE_FORMAT => '{p}_ff')", '查询 CSV 必须引用 $n 列，COUNT(*) 改为 COUNT($1)',
      setup=FILES + (FF,)),
    s('query_pattern', '查询 Stage 文件', "@stage (FILE_FORMAT => ..., PATTERN => ...)",
      "SELECT COUNT($1) FROM @{p}_st (FILE_FORMAT => '{p}_ff', PATTERN => '.*[.]csv')", SIX, setup=FILES + (FF,)),
    s('query_positional', '查询 Stage 文件', '按位置 $1 / $2 读取并过滤',
      "SELECT $2 FROM @{p}_st/csv/ (FILE_FORMAT => '{p}_ff') WHERE $1 = '1'", [['Alice']], setup=FILES + (FF,)),
    s('query_alias', '查询 Stage 文件', '表别名 t.$1',
      "SELECT t.$2 FROM @{p}_st/csv/ (FILE_FORMAT => '{p}_ff') t WHERE t.$1 = '2'", [['Bob']], setup=FILES + (FF,)),
    s('query_join', '查询 Stage 文件', 'Stage 文件与表 JOIN',
      "SELECT COUNT(*) FROM @{p}_st/csv/ (FILE_FORMAT => '{p}_ff') s JOIN emp e ON s.$1::INT = e.id", SIX,
      setup=FILES + (FF,)),
    s('query_metadata', '查询 Stage 文件', 'METADATA$FILENAME / METADATA$FILE_ROW_NUMBER',
      "SELECT MIN(METADATA$FILE_ROW_NUMBER), COUNT(DISTINCT METADATA$FILENAME), COUNT($1) FROM @{p}_st/one/ "
      "(FILE_FORMAT => '{p}_ff')", [['1', '1', '6']],
      "SELECT MIN(METADATA$FILE_ROW_NUMBER) + 1, COUNT(DISTINCT METADATA$FILENAME), COUNT($1) FROM @{p}_st/one/ "
      "(FILE_FORMAT => '{p}_ff')", 'METADATA$FILE_ROW_NUMBER 从 0 开始，Snowflake 从 1 开始', setup=(ST, ONE, FF)),
    s('query_last_modified', '查询 Stage 文件', 'METADATA$FILE_LAST_MODIFIED',
      "SELECT MAX(METADATA$FILE_LAST_MODIFIED) IS NOT NULL, COUNT($1) FROM @{p}_st/one/ (FILE_FORMAT => '{p}_ff')",
      [['true', '6']], "SELECT MAX(last_modified) IS NOT NULL FROM LIST_STAGE(location => '@{p}_st/one/')",
      '', setup=(ST, ONE, FF), db_expect=TRUE),
    s('query_parquet', '查询 Stage 文件', 'Parquet 文件 $1:col 访问',
      "SELECT $1:name::STRING FROM @{p}_st/pq/ (FILE_FORMAT => '{p}_pqff') WHERE $1:id = 1", [['Alice']],
      "SELECT name FROM @{p}_st/pq/ (FILE_FORMAT => '{p}_pqff') WHERE id = 1", 'Parquet 文件直接按列名访问',
      setup=(ST, PQ, PQFF)),
    s('query_json', '查询 Stage 文件', "JSON 文件 $1:field（FILE_FORMAT TYPE = JSON）",
      ["CREATE OR REPLACE FILE FORMAT {p}_jsff TYPE = JSON",
       "SELECT $1:name::STRING FROM @{p}_st/js/ (FILE_FORMAT => '{p}_jsff') WHERE $1:id = 1"], [['Alice']],
      [JSFF, "SELECT $1:name::STRING FROM @{p}_st/js/ (FILE_FORMAT => '{p}_jsff') WHERE $1:id = 1"],
      '每行一个 JSON 对象的文件用 NDJSON 格式', setup=(ST, JS)),
    s('ctas_from_stage', '查询 Stage 文件', 'CREATE TABLE AS SELECT ... FROM @stage',
      ["CREATE OR REPLACE TABLE {p}_x AS SELECT $1 AS id, $2 AS name FROM @{p}_st/csv/ (FILE_FORMAT => '{p}_ff')",
       "SELECT COUNT(*) FROM {p}_x"], SIX, setup=FILES + (FF,)),
    s('infer_schema', '查询 Stage 文件', 'TABLE(INFER_SCHEMA(LOCATION => ...))',
      "SELECT COUNT(*) FROM TABLE(INFER_SCHEMA(LOCATION => '@{p}_st/pq/', FILE_FORMAT => '{p}_pqff'))", [['3']],
      "SELECT COUNT(*) FROM INFER_SCHEMA(location => '@{p}_st/pq/', file_format => '{p}_pqff')",
      '去掉 TABLE(...) 包装', setup=(ST, PQ, PQFF)),
    s('using_template', '查询 Stage 文件', 'CREATE TABLE ... USING TEMPLATE (INFER_SCHEMA)',
      ["CREATE OR REPLACE TABLE {p}_x USING TEMPLATE (SELECT ARRAY_AGG(OBJECT_CONSTRUCT(*)) FROM "
       "TABLE(INFER_SCHEMA(LOCATION => '@{p}_st/pq/', FILE_FORMAT => '{p}_pqff')))", "SELECT COUNT(*) FROM {p}_x"],
      [['0']],
      ["CREATE OR REPLACE TABLE {p}_x AS SELECT * FROM @{p}_st/pq/ (FILE_FORMAT => '{p}_pqff') LIMIT 0",
       "SELECT COUNT(*) FROM {p}_x"], '用 CTAS ... LIMIT 0 按文件结构建表', setup=(ST, PQ, PQFF)),
    # --- 权限 ---
    s('grant_read_write', '权限', 'GRANT READ, WRITE ON STAGE（内部 Stage）',
      "GRANT READ, WRITE ON STAGE {p}_st TO ROLE {p}_r", setup=(ST, "CREATE ROLE IF NOT EXISTS {p}_r")),
    s('grant_usage', '权限', 'GRANT USAGE ON STAGE（外部 Stage）',
      "GRANT USAGE ON STAGE {p}_ext TO ROLE {p}_r", None, "GRANT READ ON STAGE {p}_ext TO ROLE {p}_r",
      '外部 stage 的读取权限用 READ',
      setup=(f"CREATE OR REPLACE STAGE {{p}}_ext URL = 's3://example-bucket/path/' {DBAWS}",
             "CREATE ROLE IF NOT EXISTS {p}_r")),
    s('revoke', '权限', 'REVOKE READ ON STAGE', ["GRANT READ ON STAGE {p}_st TO ROLE {p}_r",
                                                "REVOKE READ ON STAGE {p}_st FROM ROLE {p}_r"],
      setup=(ST, "CREATE ROLE IF NOT EXISTS {p}_r")),
    s('show_grants_on', '权限', 'SHOW GRANTS ON STAGE', ["GRANT READ ON STAGE {p}_st TO ROLE {p}_r",
                                                         "SHOW GRANTS ON STAGE {p}_st"],
      setup=(ST, "CREATE ROLE IF NOT EXISTS {p}_r")),
]
