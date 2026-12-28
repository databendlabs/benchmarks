"""Text for the customer-facing compatibility report. Numbers are generated from results; text here is curated."""

AREA_NOTE = {
    'types': '常用类型齐全；Snowflake 的部分类型别名（NUMBER、NVARCHAR、TIMESTAMP_NTZ 等）需换成等价类型名。',
    'select': 'QUALIFY、PIVOT、LATERAL FLATTEN、GROUP BY ALL、EXCLUDE、时间旅行等 Snowflake 特有语法原样可用。',
    'dml': 'INSERT ALL / FIRST、INSERT OVERWRITE、UPDATE ... FROM 和事务原样可用。',
    'ddl': '建表、视图、STREAM、序列、SQL / Python / JavaScript UDF、存储过程都有；ALTER COLUMN 等写法需改为 MODIFY COLUMN。',
    'stage': '内部 stage 的创建、LIST / REMOVE、直接查询文件原样可用；外部 stage 的认证写法不同。',
    'copy': 'CSV / Parquet / NDJSON 加载、转换加载、去重、ON_ERROR、导出分区原样可用；部分选项名不同。',
    'task': '调度、DAG、WHEN 条件、手动执行都有；CREATE TASK 的 WAREHOUSE 和 SCHEDULE 写法需调整。',
    'merge': '多 MATCHED / NOT MATCHED 子句、DELETE、复杂源表、事务内回滚都与 Snowflake 一致。',
    'share': '提供方 / 消费方的主流程语法一致；share 需要先设置 CONNECTION，账号用租户 ID。',
    'vector_bitmap': '向量距离函数和 Top-K 检索都有，函数名不同；bitmap 去重计数不需要 Snowflake 的分桶换算。',
    'functions': '约 270 个常用函数中七成同名同义，其余多为改名或参数顺序不同。',
}

STRENGTHS = [
    '**MERGE INTO 与 DML 基本不用改**：多个 `WHEN MATCHED AND ...` 子句、`THEN DELETE`、子查询 / CTE 源表、'
    '`INSERT ALL / FIRST`、`UPDATE ... FROM`、事务提交和回滚与 Snowflake 写法相同。',
    '**Snowflake 特有的查询语法原样可用**：`QUALIFY`、`GROUP BY ALL`、`PIVOT`（含 `IN (ANY ...)`）、'
    '`LATERAL FLATTEN(input => ...)`、`v:a.b::type`、`SELECT * EXCLUDE`、引用同层别名、`AT(TIMESTAMP => ...)` 时间旅行。',
    '**半结构化数据**：`VARIANT`、`ARRAY`、`MAP`、`GEOGRAPHY`、`GEOMETRY` 类型和 `PARSE_JSON`、`OBJECT_CONSTRUCT`、'
    '`ARRAY_*`、`GET_PATH` 等函数大多同名同义。',
    '**数据加载**：`COPY INTO` 的常用选项（`PATTERN`、`FILES`、`FORCE`、`PURGE`、`ON_ERROR`、`$1` 转换加载、'
    '`METADATA$FILENAME`）和 stage 文件查询原样可用，重复加载自动去重。',
    '**管道与共享**：TASK 支持调度、DAG、`WHEN` 条件和多语句；STREAM 支持增量消费；数据共享支持 '
    '`CREATE SHARE`、`GRANT ... TO SHARE`、`CREATE DATABASE ... FROM SHARE`。',
    '**需改写的项大多是机械替换**，见下面的改写速查表，适合用 SQL 转换脚本批量处理。',
]

# (类别, Snowflake 写法, Databend 写法)
PATTERNS = [
    ('类型', '`NUMBER(p,s)` / `NUMERIC(p,s)` / `DEC(p,s)`', '`DECIMAL(p,s)`'),
    ('类型', '`TIMESTAMP_NTZ` / `TIMESTAMP_LTZ`', '`TIMESTAMP`（会话时区设为 UTC）'),
    ('类型', '`OBJECT` / 不带元素类型的 `ARRAY`', '`VARIANT` 或 `ARRAY(T)`'),
    ('名称', '`db.schema.table`、`@db.schema.stage`', '`db.table`、`@stage`（没有 schema 层级）'),
    ('名称', '`"NAME"`（按大写引用未加引号建的对象）', '`name`，或 `SET quoted_ident_case_sensitive = 0`'),
    ('DDL', '`ALTER COLUMN c SET DATA TYPE ...` / `DROP NOT NULL`', '`MODIFY COLUMN c ...`'),
    ('DDL', '`PRIMARY KEY` / `UNIQUE` / `FOREIGN KEY`', '删除（Snowflake 也不强制这些约束）'),
    ('DDL', '`seq.NEXTVAL`', '`NEXTVAL(seq)`'),
    ('查询', '`TABLE(FLATTEN(...))` / `TABLE(GENERATOR(ROWCOUNT => n))`', '`LATERAL FLATTEN(...)` / `numbers(n)`'),
    ('查询', '`FETCH FIRST n ROWS ONLY` / `MINUS`', '`LIMIT n` / `EXCEPT`'),
    ('函数', '`LEN` / `CHARINDEX` / `STARTSWITH`', "`LENGTH` / `POSITION(x IN s)` / `LIKE 'x%'`"),
    ('函数', '`TIMESTAMPADD` / `TIMESTAMPDIFF`', '`DATE_ADD` / `DATE_DIFF`'),
    ('函数', '`MAX_BY` / `MIN_BY` / `BOOLAND_AGG`', '`ARG_MAX` / `ARG_MIN` / `BOOL_AND`'),
    ('函数', '`ARRAY_CAT` / `TRANSFORM` / `FILTER`', '`ARRAY_CONCAT` / `ARRAY_TRANSFORM` / `ARRAY_FILTER`'),
    ('MERGE', '`UPDATE ALL BY NAME` / `INSERT ALL BY NAME`', '`UPDATE *` / `INSERT *`'),
    ('TASK', "`WAREHOUSE = wh SCHEDULE = '60 MINUTE'`", "`WAREHOUSE = 'wh' SCHEDULE = 60 MINUTE`（cron 为 6 段）"),
    ('Stage', '`CREDENTIALS = (AWS_KEY_ID ...)` / `STORAGE_INTEGRATION`', '`CONNECTION = (ACCESS_KEY_ID ...)` / CONNECTION 对象'),
    ('Stage', '`PUT` / `GET` / `GET_PRESIGNED_URL`', '`PRESIGN UPLOAD` / `PRESIGN DOWNLOAD` / `PRESIGN`'),
    ('COPY', '`TYPE = JSON` / `FIELD_OPTIONALLY_ENCLOSED_BY`', '`TYPE = NDJSON` / `QUOTE`'),
    ('共享', '账号写 `org.account`；直接授权表', '账号写租户 ID；share 先 `SET CONNECTION`'),
]

CAUTIONS = [
    '**两处不报错但结果不同**：`ARRAY_CONTAINS` 的参数顺序是 `(array, value)`，按 Snowflake 的 `(value, array)` '
    '写会返回 FALSE；`METADATA$FILE_ROW_NUMBER` 从 0 开始（Snowflake 从 1 开始）。',
    '**标识符大小写**：Snowflake 把未加引号的名字存成大写，Databend 存成小写。查 `INFORMATION_SCHEMA` 或带引号引用时要用小写。',
    '**时区**：Snowflake 的 `TIMESTAMP` 默认不带时区，Databend 的 `TIMESTAMP` 按会话时区显示；迁移时把会话时区固定为 UTC 即可一致。',
    '**Python / JavaScript UDF**：Databend Cloud 默认未开启，联系 Databend 官方开启后即可使用；写法上去掉 `RUNTIME_VERSION`，用 `HANDLER` 指定入口函数。',
    '**数据共享在 Databend Cloud 上**：共享的表需要建在提供方自己 bucket 的外部位置，消费方才能读取数据。',
]

METHOD = [
    '每个检查项先执行 Snowflake 原写法（依据 Snowflake 官方 SQL 文档），成功且结果符合 Snowflake 语义为“原样兼容”；'
    '否则执行经过验证的 Databend 写法，成功为“需改写”；两者都不可用为“不支持”。有确定结果的项都核对了返回值。',
    '所有语句在 Databend Cloud 国际站 `default` warehouse 上实际执行（TASK 的执行也在同一版本上），'
    '测试库、stage、任务、share 等对象用完即删。'
    '测试会话使用产品默认设置（账号级的全局设置改动在会话内恢复为默认值）。',
    '外部 stage 和 share 的 CONNECTION 使用占位凭据，只创建对象、不访问存储；数据共享在同一账号内自共享验证。',
    '覆盖迁移中常用的 SQL 和约 270 个常用函数，不含账号管理、Marketplace、Snowpark、Cortex 等平台功能；'
    '本次没有连接 Snowflake 实例。',
]

APPENDIX = [
    '本报告之前的版本按 Snowflake SQL 参考的全部条目（2190 条，排除平台功能后 1241 条）逐条对照，'
    '结果为 380 条同名支持、149 条部分支持、712 条不支持（自托管 v1.2.979）。',
    '两种口径的差别在分母：全量口径里 557 条是命令，其中 402 条不支持的命令多数是 Snowflake 平台对象'
    '（各类 policy、integration、replication / failover group、resource monitor、organization / account、'
    'Iceberg / hybrid / event table 等），迁移业务 SQL 时一般用不到。本报告按迁移中实际出现的 SQL 领域逐项实测并核对结果。',
]

# Databend capabilities with no Snowflake SQL counterpart; described in the report, not scored.
EXTRAS = [
    '**向量索引**：`CREATE VECTOR INDEX idx ON t(v) distance = \'cosine,l2\'`（HNSW），也可以在建表时声明；'
    '用于加速 `ORDER BY COSINE_DISTANCE(v, q) LIMIT k` 这类 Top-K 相似度查询。Snowflake 没有原生向量索引。',
    '**向量分析函数**：`VECTOR_NORM`（向量长度）、`VECTOR_DIMS`（维度）。',
    '**原生 BITMAP 类型**：64 位 roaring bitmap，值直接入 bitmap，不需要按 32768 分桶；支持 `TO_BITMAP`、`BUILD_BITMAP` 构建。',
    '**Bitmap 集合运算**：`BITMAP_AND / OR / XOR / AND_NOT`、`BITMAP_CONTAINS`、`BITMAP_HAS_ANY / HAS_ALL`、'
    '`BITMAP_AND_COUNT / OR_COUNT`、`INTERSECT_COUNT`，以及聚合 `BITMAP_AND_AGG`、`BITMAP_OR_AGG`、`BITMAP_INTERSECT`，'
    '适合留存、漏斗、人群圈选这类计算。',
]
