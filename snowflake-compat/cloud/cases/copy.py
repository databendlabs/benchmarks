"""COPY INTO <table> / COPY INTO <location>. Stage objects and stage queries are in stage.py.

Setup prepares files in an internal stage by unloading the emp fixture with
Databend syntax; only the statement under test (`sf`) is the Snowflake form.
"""

TBL = "CREATE OR REPLACE TABLE {p}_t (id INT, name VARCHAR, salary DECIMAL(10,2))"
STAGE = "CREATE OR REPLACE STAGE {p}_st"
FF = "CREATE OR REPLACE FILE FORMAT {p}_ff TYPE = CSV"
SRC = "(SELECT id, name, salary FROM emp)"
CSV = f"COPY INTO @{{p}}_st/csv/ FROM {SRC} FILE_FORMAT = (TYPE = CSV)"
CSV_HDR = f"COPY INTO @{{p}}_st/hdr/ FROM {SRC} FILE_FORMAT = (TYPE = CSV FIELD_DELIMITER = '|' OUTPUT_HEADER = TRUE)"
CSV_HDR_COMMA = f"COPY INTO @{{p}}_st/hdr2/ FROM {SRC} FILE_FORMAT = (TYPE = CSV OUTPUT_HEADER = TRUE)"
CSV_GZ = f"COPY INTO @{{p}}_st/gz/ FROM {SRC} FILE_FORMAT = (TYPE = CSV COMPRESSION = GZIP)"
PQ = f"COPY INTO @{{p}}_st/pq/ FROM {SRC} FILE_FORMAT = (TYPE = PARQUET)"
JS = f"COPY INTO @{{p}}_st/js/ FROM {SRC} FILE_FORMAT = (TYPE = NDJSON)"
BAD = ("COPY INTO @{p}_st/bad/ FROM (SELECT 'x' AS id, 'n' AS name, '1' AS salary UNION ALL "
       "SELECT '1', 'm', '2') FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE")
# TSV with a comma delimiter writes fields unquoted, so the CSV reader sees NULL / empty / padded values as-is.
NULLS = ("COPY INTO @{p}_st/nul/ FROM (SELECT '1' AS id, 'NULL' AS name, '1' AS salary UNION ALL "
         "SELECT '2', '', '2' UNION ALL SELECT '3', ' sp ', '3') FILE_FORMAT = (TYPE = TSV FIELD_DELIMITER = ',') "
         "SINGLE = TRUE")
ONE = (f"COPY INTO @{{p}}_st/one/emp.csv FROM {SRC} FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE "
       "USE_RAW_PATH = TRUE INCLUDE_QUERY_ID = FALSE")
COUNT = "SELECT COUNT(*) FROM {p}_t"
CLEAN = ["DROP TABLE IF EXISTS {p}_t", "DROP TABLE IF EXISTS {p}_v", "DROP TABLE IF EXISTS {p}_x",
         "DROP STAGE IF EXISTS {p}_st", "DROP FILE FORMAT IF EXISTS {p}_ff", "DROP FILE FORMAT IF EXISTS {p}_pqff",
         "DROP STAGE IF EXISTS {p}_ext", "DROP PIPE IF EXISTS {p}_pipe"]


def c(id_, group, feature, sf, expect=None, db=None, note='', files=(CSV,), extra=(), check=COUNT, **kw):
    setup = [STAGE, TBL, *extra, *files]
    sf = [sf] if isinstance(sf, str) else list(sf)
    case = dict(id=f'copy.{id_}', group=group, feature=feature, sf=sf + ([check] if check else []),
                expect=expect, note=note, setup=setup, cleanup=CLEAN)
    if db:
        db = [db] if isinstance(db, str) else list(db)
        case['db'] = db + ([check] if check else [])
    case.update(kw)
    return case


SIX = [['6']]

CASES = [
    # --- CSV 加载 ---
    c('csv', 'CSV 加载', "FILE_FORMAT = (TYPE = CSV)",
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)", SIX),
    c('csv_quoted_type', 'CSV 加载', "FILE_FORMAT = (TYPE = 'CSV')",
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = 'CSV')", SIX),
    c('skip_header_delim', 'CSV 加载', 'SKIP_HEADER + FIELD_DELIMITER',
      "COPY INTO {p}_t FROM @{p}_st/hdr/ FILE_FORMAT = (TYPE = CSV FIELD_DELIMITER = '|' SKIP_HEADER = 1)", SIX,
      files=(CSV_HDR,)),
    c('enclosed_by', 'CSV 加载', "FIELD_OPTIONALLY_ENCLOSED_BY = '\"'",
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV FIELD_OPTIONALLY_ENCLOSED_BY = '\"')", SIX,
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV QUOTE = '\"')"),
    c('null_if', 'CSV 加载', "NULL_IF = ('NULL')",
      "COPY INTO {p}_t FROM @{p}_st/nul/ FILE_FORMAT = (TYPE = CSV NULL_IF = ('NULL'))", [['1']],
      "COPY INTO {p}_t FROM @{p}_st/nul/ FILE_FORMAT = (TYPE = CSV NULL_DISPLAY = 'NULL')",
      files=(NULLS,), check="SELECT COUNT(*) FROM {p}_t WHERE id = 1 AND name IS NULL"),
    c('empty_field_as_null', 'CSV 加载', 'EMPTY_FIELD_AS_NULL = TRUE',
      "COPY INTO {p}_t FROM @{p}_st/nul/ FILE_FORMAT = (TYPE = CSV EMPTY_FIELD_AS_NULL = TRUE)", [['1']],
      "COPY INTO {p}_t FROM @{p}_st/nul/ FILE_FORMAT = (TYPE = CSV EMPTY_FIELD_AS = null)",
      files=(NULLS,), check="SELECT COUNT(*) FROM {p}_t WHERE id = 2 AND name IS NULL"),
    c('trim_space', 'CSV 加载', 'TRIM_SPACE = TRUE',
      "COPY INTO {p}_t FROM @{p}_st/nul/ FILE_FORMAT = (TYPE = CSV TRIM_SPACE = TRUE)", [['sp']],
      files=(NULLS,), check="SELECT name FROM {p}_t WHERE id = 3"),
    c('column_count_mismatch', 'CSV 加载', 'ERROR_ON_COLUMN_COUNT_MISMATCH = FALSE',
      "COPY INTO {p}_x FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV ERROR_ON_COLUMN_COUNT_MISMATCH = FALSE)", SIX,
      extra=("CREATE OR REPLACE TABLE {p}_x (id INT, name VARCHAR, salary DECIMAL(10,2), extra INT)",),
      check="SELECT COUNT(*) FROM {p}_x"),
    c('date_format', 'CSV 加载', "DATE_FORMAT / TIMESTAMP_FORMAT = 'AUTO'",
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV DATE_FORMAT = 'AUTO' TIMESTAMP_FORMAT = 'AUTO')", SIX,
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)",
      'Databend 没有 DATE_FORMAT/TIMESTAMP_FORMAT 选项，自定义格式需在 COPY 转换中用 TO_DATE/TO_TIMESTAMP'),
    c('encoding', 'CSV 加载', "ENCODING = 'UTF8'",
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV ENCODING = 'UTF8')", SIX,
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV ENCODING = 'UTF-8')"),
    c('compression', 'CSV 加载', 'COMPRESSION = AUTO（gzip 文件）',
      "COPY INTO {p}_t FROM @{p}_st/gz/ FILE_FORMAT = (TYPE = CSV COMPRESSION = AUTO)", SIX, files=(CSV_GZ,)),
    c('parse_header', 'CSV 加载', 'PARSE_HEADER + MATCH_BY_COLUMN_NAME',
      "COPY INTO {p}_t FROM @{p}_st/hdr2/ FILE_FORMAT = (TYPE = CSV PARSE_HEADER = TRUE) "
      "MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE", SIX,
      "COPY INTO {p}_t FROM @{p}_st/hdr2/ FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1)", files=(CSV_HDR_COMMA,)),
    c('named_format', 'CSV 加载', "FILE_FORMAT = (FORMAT_NAME = 'ff')",
      ["CREATE OR REPLACE FILE FORMAT {p}_ff TYPE = CSV FIELD_DELIMITER = ','",
       "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (FORMAT_NAME = '{p}_ff')"], SIX),
    c('stage_format', 'CSV 加载', '使用 Stage 上定义的 FILE_FORMAT',
      ["CREATE OR REPLACE STAGE {p}_st FILE_FORMAT = (TYPE = CSV)", CSV, "COPY INTO {p}_t FROM @{p}_st/csv/"], SIX,
      files=()),
    # --- 文件选择 ---
    c('pattern', '文件选择', "PATTERN = '正则'",
      "COPY INTO {p}_t FROM @{p}_st PATTERN = '.*[.]csv' FILE_FORMAT = (TYPE = CSV)", SIX),
    c('files', '文件选择', "FILES = ('...')",
      "COPY INTO {p}_t FROM @{p}_st/one/ FILES = ('emp.csv') FILE_FORMAT = (TYPE = CSV)", SIX, files=(ONE,)),
    c('dedupe', '文件选择', '重复执行不重复加载（加载元数据）',
      ["COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)",
       "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)"], SIX),
    c('force', '文件选择', 'FORCE = TRUE',
      ["COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)",
       "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV) FORCE = TRUE"], [['12']]),
    c('purge', '文件选择', 'PURGE = TRUE',
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV) PURGE = TRUE", [],
      check="LIST @{p}_st/csv/"),
    c('size_limit', '文件选择', 'SIZE_LIMIT = n',
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV) SIZE_LIMIT = 100000000", SIX,
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV) MAX_FILES = 1000",
      'Databend 按文件数限制（MAX_FILES），不是按字节数'),
    # --- 错误处理 ---
    c('on_error_continue', '错误处理', 'ON_ERROR = CONTINUE',
      "COPY INTO {p}_t FROM @{p}_st/bad/ FILE_FORMAT = (TYPE = CSV) ON_ERROR = CONTINUE", [['1']], files=(BAD,)),
    c('on_error_skip_file', '错误处理', 'ON_ERROR = SKIP_FILE',
      "COPY INTO {p}_t FROM @{p}_st/bad/ FILE_FORMAT = (TYPE = CSV) ON_ERROR = SKIP_FILE", [['0']], files=(BAD,)),
    c('on_error_abort', '错误处理', '默认 ON_ERROR = ABORT_STATEMENT 报错',
      "COPY INTO {p}_t FROM @{p}_st/bad/ FILE_FORMAT = (TYPE = CSV)", None, files=(BAD,), check=None,
      expect_error=True),
    c('on_error_abort_explicit', '错误处理', 'ON_ERROR = ABORT_STATEMENT',
      "COPY INTO {p}_t FROM @{p}_st/bad/ FILE_FORMAT = (TYPE = CSV) ON_ERROR = ABORT_STATEMENT", None, files=(BAD,),
      check=None, expect_error=True),
    c('validation_mode', '错误处理', 'VALIDATION_MODE = RETURN_ERRORS',
      "COPY INTO {p}_t FROM @{p}_st/bad/ FILE_FORMAT = (TYPE = CSV) VALIDATION_MODE = RETURN_ERRORS", None,
      files=(BAD,), check=None),
    c('return_failed_only', '错误处理', 'RETURN_FAILED_ONLY = TRUE',
      "COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV) RETURN_FAILED_ONLY = TRUE", SIX),
    # --- 转换加载 ---
    c('transform', '转换加载', 'COPY INTO t (cols) FROM (SELECT $1, $2 FROM @stage)',
      "COPY INTO {p}_t (id, name) FROM (SELECT $1, $2 FROM @{p}_st/csv/) FILE_FORMAT = (TYPE = CSV)", SIX),
    c('transform_expr', '转换加载', 'FROM (SELECT t.$1, UPPER(t.$2) FROM @stage t)',
      "COPY INTO {p}_t FROM (SELECT t.$1, UPPER(t.$2), t.$3 FROM @{p}_st/csv/ t) FILE_FORMAT = (TYPE = CSV)", [['1']],
      check="SELECT COUNT(*) FROM {p}_t WHERE name = 'ALICE'"),
    c('metadata_filename', '转换加载', 'METADATA$FILENAME / METADATA$FILE_ROW_NUMBER',
      "COPY INTO {p}_x FROM (SELECT METADATA$FILENAME, METADATA$FILE_ROW_NUMBER, $1 FROM @{p}_st/csv/) "
      "FILE_FORMAT = (TYPE = CSV)", [['6']],
      "COPY INTO {p}_x FROM (SELECT METADATA$FILENAME, METADATA$FILE_ROW_NUMBER + 1, $1 FROM @{p}_st/csv/) "
      "FILE_FORMAT = (TYPE = CSV)", 'Databend 的 METADATA$FILE_ROW_NUMBER 从 0 开始，Snowflake 从 1 开始',
      extra=("CREATE OR REPLACE TABLE {p}_x (f VARCHAR, n INT, id INT)",),
      check="SELECT COUNT(*) FROM {p}_x WHERE f LIKE '%csv%' AND n >= 1"),
    # --- Parquet / JSON ---
    c('parquet_match', 'Parquet / JSON', 'PARQUET + MATCH_BY_COLUMN_NAME',
      "COPY INTO {p}_t FROM @{p}_st/pq/ FILE_FORMAT = (TYPE = PARQUET) MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE", SIX,
      "COPY INTO {p}_t FROM @{p}_st/pq/ FILE_FORMAT = (TYPE = PARQUET)", 'Databend 默认按列名匹配 Parquet',
      files=(PQ,)),
    c('parquet_path', 'Parquet / JSON', 'PARQUET 转换 $1:col',
      "COPY INTO {p}_t FROM (SELECT $1:id, $1:name, $1:salary FROM @{p}_st/pq/) FILE_FORMAT = (TYPE = PARQUET)", SIX,
      "COPY INTO {p}_t FROM (SELECT id, name, salary FROM @{p}_st/pq/) FILE_FORMAT = (TYPE = PARQUET)", files=(PQ,)),
    c('parquet_variant', 'Parquet / JSON', 'PARQUET 加载到单个 VARIANT 列',
      "COPY INTO {p}_v FROM @{p}_st/pq/ FILE_FORMAT = (TYPE = PARQUET)", SIX,
      "COPY INTO {p}_v FROM (SELECT $1 FROM @{p}_st/pq/) FILE_FORMAT = (TYPE = PARQUET)",
      '用转换加载 SELECT $1 把整行读成 VARIANT（文档：Load Data → Transform → Query rows as Variants）',
      files=(PQ,), extra=("CREATE OR REPLACE TABLE {p}_v (v VARIANT)",),
      check="SELECT COUNT(*) FROM {p}_v"),
    c('json_variant', 'Parquet / JSON', 'JSON 加载到单个 VARIANT 列',
      "COPY INTO {p}_v FROM @{p}_st/js/ FILE_FORMAT = (TYPE = JSON)", SIX,
      "COPY INTO {p}_v FROM (SELECT $1 FROM @{p}_st/js/) FILE_FORMAT = (TYPE = NDJSON)", files=(JS,),
      extra=("CREATE OR REPLACE TABLE {p}_v (v VARIANT)",), check="SELECT COUNT(*) FROM {p}_v"),
    c('json_match', 'Parquet / JSON', 'JSON + MATCH_BY_COLUMN_NAME',
      "COPY INTO {p}_t FROM @{p}_st/js/ FILE_FORMAT = (TYPE = JSON) MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE", SIX,
      "COPY INTO {p}_t FROM @{p}_st/js/ FILE_FORMAT = (TYPE = NDJSON)", 'Snowflake 的 JSON 对应 Databend NDJSON',
      files=(JS,)),
    c('json_path', 'Parquet / JSON', 'JSON 转换 $1:field::type',
      "COPY INTO {p}_t (id, name) FROM (SELECT $1:id::INT, $1:name::STRING FROM @{p}_st/js/) FILE_FORMAT = (TYPE = JSON)",
      SIX, "COPY INTO {p}_t (id, name) FROM (SELECT $1:id::INT, $1:name::STRING FROM @{p}_st/js/) "
           "FILE_FORMAT = (TYPE = NDJSON)", files=(JS,)),
    # --- 导出 COPY INTO <location> ---
    c('unload_table', '导出', 'COPY INTO @stage FROM table',
      "COPY INTO @{p}_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV)", SIX, files=(), extra=(FF,),
      check="SELECT COUNT($1) FROM @{p}_st/out/ (FILE_FORMAT => '{p}_ff')"),
    c('unload_query', '导出', 'COPY INTO @stage FROM (SELECT ...)',
      "COPY INTO @{p}_st/out/ FROM (SELECT id, name FROM emp WHERE dept = 'eng') FILE_FORMAT = (TYPE = CSV)", [['3']],
      files=(), extra=(FF,), check="SELECT COUNT($1) FROM @{p}_st/out/ (FILE_FORMAT => '{p}_ff')"),
    c('unload_header', '导出', 'HEADER = TRUE',
      "COPY INTO @{p}_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV) HEADER = TRUE", [['7']],
      "COPY INTO @{p}_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV OUTPUT_HEADER = TRUE)", files=(), extra=(FF,),
      check="SELECT COUNT($1) FROM @{p}_st/out/ (FILE_FORMAT => '{p}_ff')"),
    c('unload_parquet', '导出', 'TYPE = PARQUET',
      "COPY INTO @{p}_st/out/ FROM emp FILE_FORMAT = (TYPE = PARQUET)", SIX, files=(),
      extra=("CREATE OR REPLACE FILE FORMAT {p}_pqff TYPE = PARQUET",),
      check="SELECT COUNT(*) FROM @{p}_st/out/ (FILE_FORMAT => '{p}_pqff')"),
    c('unload_json', '导出', 'TYPE = JSON（OBJECT_CONSTRUCT(*)）',
      "COPY INTO @{p}_st/out/ FROM (SELECT OBJECT_CONSTRUCT(*) FROM emp) FILE_FORMAT = (TYPE = JSON)", None,
      "COPY INTO @{p}_st/out/ FROM emp FILE_FORMAT = (TYPE = NDJSON)", files=(), check="LIST @{p}_st/out/"),
    c('unload_single', '导出', 'SINGLE = TRUE 指定文件名',
      "COPY INTO @{p}_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE", [['1']],
      "COPY INTO @{p}_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE USE_RAW_PATH = TRUE "
      "INCLUDE_QUERY_ID = FALSE", files=(),
      check="SELECT COUNT(*) FROM LIST_STAGE(location => '@{p}_st/out/', pattern => 'emp[.]csv')",
      note='Databend 需加 USE_RAW_PATH = TRUE INCLUDE_QUERY_ID = FALSE 才使用给定文件名'),
    c('unload_max_size', '导出', 'MAX_FILE_SIZE = n',
      "COPY INTO @{p}_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV) MAX_FILE_SIZE = 1000000", None, files=(), check=None),
    c('unload_overwrite', '导出', 'OVERWRITE = TRUE',
      ["COPY INTO @{p}_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE",
       "COPY INTO @{p}_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE OVERWRITE = TRUE"], None,
      ["COPY INTO @{p}_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE USE_RAW_PATH = TRUE "
       "INCLUDE_QUERY_ID = FALSE",
       "COPY INTO @{p}_st/out/emp.csv FROM emp FILE_FORMAT = (TYPE = CSV) SINGLE = TRUE USE_RAW_PATH = TRUE "
       "INCLUDE_QUERY_ID = FALSE OVERWRITE = TRUE"], files=(), check=None),
    c('unload_partition', '导出', 'PARTITION BY (表达式)',
      "COPY INTO @{p}_st/out/ FROM emp PARTITION BY ('dept=' || dept) FILE_FORMAT = (TYPE = PARQUET)", [['3']],
      files=(), check="SELECT COUNT(DISTINCT SPLIT_PART(name, '/', 2)) FROM LIST_STAGE(location => '@{p}_st/out/')"),
    c('unload_gzip', '导出', 'COMPRESSION = GZIP',
      "COPY INTO @{p}_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV COMPRESSION = GZIP)", None, files=(), check=None),
    c('unload_detailed', '导出', 'DETAILED_OUTPUT = TRUE',
      "COPY INTO @{p}_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV) DETAILED_OUTPUT = TRUE", None, files=(), check=None),
    c('unload_query_id', '导出', 'INCLUDE_QUERY_ID = TRUE',
      "COPY INTO @{p}_st/out/ FROM emp FILE_FORMAT = (TYPE = CSV) INCLUDE_QUERY_ID = TRUE", None, files=(), check=None),
    # --- 文件格式 ---
    c('show_file_formats', '文件格式', 'SHOW FILE FORMATS', "SHOW FILE FORMATS", None, files=(), extra=(FF,), check=None),
    # --- 历史与 Pipe ---
    c('copy_history', '历史与 Pipe', 'INFORMATION_SCHEMA.COPY_HISTORY()',
      ["COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)",
       "SELECT COUNT(*) FROM TABLE(INFORMATION_SCHEMA.COPY_HISTORY(TABLE_NAME => '{p}_t', "
       "START_TIME => DATEADD(hours, -1, CURRENT_TIMESTAMP())))"], [['1']],
      ["COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)",
       "SELECT COUNT(*) FROM COPY_HISTORY('{p}_t')"], check=None),
    c('load_history', '历史与 Pipe', '查看表已加载文件',
      ["COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)",
       "SELECT COUNT(*) FROM information_schema.load_history WHERE table_name = '{p}_T'"], [['1']],
      ["COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)",
       "SELECT COUNT(*) FROM COPY_HISTORY('{p}_t')"], check=None),
    c('pipe', '历史与 Pipe', 'CREATE PIPE ... AS COPY INTO',
      "CREATE OR REPLACE PIPE {p}_pipe AS COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)", None,
      "CREATE PIPE IF NOT EXISTS {p}_pipe AS COPY INTO {p}_t FROM @{p}_st/csv/ FILE_FORMAT = (TYPE = CSV)", check=None),
]
