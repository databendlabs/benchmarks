"""Internal report content: fix backlog groups, silent differences, environment findings.

Backlog groups list case ids; the report counts how many are still non-native in the current results and
projects the native rate after each group is done.
"""

BACKLOG = [
    ('静默结果差异', '修 bug 或加 setting', 'fn.array_contains stage.query_metadata copy.metadata_filename'),
    ('TASK 语法', '改一处 parser：接受带引号的 SCHEDULE、5 段 cron 字符串、不加引号的 WAREHOUSE / AFTER',
     'task.schedule_minute task.schedule_cron task.if_not_exists task.comment task.suspend_after_failures '
     'task.session_param task.script_body task.call_proc task.after task.when_stream task.add_after '
     'task.remove_after task.set_schedule task.modify_when'),
    ('类型名别名', 'parser 别名', 'type.number_ps type.number_bare type.numeric type.dec type.byteint type.float4 '
     'type.float8 type.nchar type.nvarchar type.nvarchar2 type.char_varying type.timestamp_ntz type.timestamp_ltz '
     'type.object type.array type.vector'),
    ('函数别名', '注册别名，少量包一层', 'fn.len fn.charindex fn.contains fn.startswith fn.endswith fn.regexp_count '
     'fn.regexp_substr_all fn.uuid_string fn.sysdate fn.getdate fn.to_timestamp_ntz fn.to_timestamp_ltz '
     'fn.timestampadd fn.timestampdiff fn.hour fn.minute fn.second fn.weekiso fn.dayname fn.monthname fn.to_double '
     'fn.try_to_double fn.to_array fn.zeroifnull fn.nullifzero fn.div0null fn.booland fn.square fn.random '
     'fn.bitand fn.bitor fn.bitxor fn.max_by fn.min_by fn.booland_agg fn.boolor_agg fn.skew fn.object_agg '
     'fn.array_cat fn.arrays_overlap fn.as_varchar fn.transform fn.filter fn.current_schema fn.current_version '
     'fn.position fn.strtok fn.ratio_to_report fn.corr fn.regr_slope fn.percentile_cont fn.percentile_disc '
     'fn.array_to_string fn.var_pop fn.var_samp fn.variance fn.covar_pop fn.covar_samp fn.current_account '
     'share.account_id'),
    ('DDL 语法', 'parser 映射到已有语句', 'ddl.alter_type ddl.alter_type_short ddl.drop_not_null ddl.set_not_null '
     'ddl.drop_default ddl.column_comment_alter ddl.add_columns_multi ddl.drop_clustering_key ddl.set_comment '
     'ddl.primary_key ddl.table_constraint ddl.foreign_key ddl.copy_grants ddl.data_retention ddl.set_retention '
     'ddl.change_tracking ddl.view_comment ddl.sequence ddl.sequence_default ddl.use_database ddl.use_schema '
     'ddl.show_tables_in ddl.show_columns ddl.ctas_columns ddl.sql_udf ddl.sql_udtf ddl.stream_has_data '
     'dml.truncate_if_exists dml.txn_start'),
    ('SELECT / DML 语法', 'parser 改写', 'sel.fetch_first sel.offset_fetch sel.values_table sel.values_column1 '
     'sel.identifier sel.session_var sel.minus sel.union sel.except sel.flatten_table sel.flatten_recursive '
     'sel.generator sel.result_scan sel.sample sel.tablesample sel.asof_join sel.rename sel.replace sel.ilike_star '
     'sel.union_by_name sel.unpivot_nulls dml.delete_using merge.all_by_name'),
    ('Stage / COPY 选项', '选项名映射', 'stage.ls stage.rm stage.ext_s3_credentials stage.ext_s3_role '
     'stage.ext_storage_integration stage.ext_gcs stage.ext_file_format stage.alter_url stage.query_count '
     'stage.presigned_url stage.presign_expire stage.infer_schema stage.query_json stage.create_temporary '
     'copy.enclosed_by copy.null_if copy.empty_field_as_null copy.parquet_match copy.json_match copy.json_variant '
     'copy.json_path copy.unload_header copy.unload_single copy.unload_overwrite copy.parquet_variant'),
]

LARGER = [
    '**标识符大小写**：未加引号的名字按大写处理。它是 `"NAME"` 引用、`INFORMATION_SCHEMA` 查询、`UNPIVOT` 输出、'
    '`OBJECT_CONSTRUCT(*)` 键名几类差异的共同原因，影响面最大，需要设计。',
    '**Schema 层级**：Snowflake 写法下把 `db.public.t`、`@db.public.stage` 里的 `public` 当作可忽略的一层。',
    '**COPY 能力**：`ON_ERROR = SKIP_FILE`、`VALIDATION_MODE`、`PIPE`。',
    '**数据共享**：共享视图（含 secure view）；share 不先设置 CONNECTION 也能授权表。',
    '**其他**：`TIME` 类型、`MATCH_RECOGNIZE`、`UPDATE SET = (子查询)`、`INITCAP`、`EDITDISTANCE`、'
    '`BITAND_AGG` / `BITOR_AGG`、`CURRENT_WAREHOUSE`。',
]

SILENT = [
    ('`ARRAY_CONTAINS(value, array)` 参数顺序相反',
     "SELECT ARRAY_CONTAINS(2::VARIANT, ARRAY_CONSTRUCT(1, 2));  -- Snowflake TRUE，Databend FALSE",
     'VARIANT 版本的 `contains` 在第一个参数不是数组时把它当成单元素数组（`src/query/functions/src/scalars/variant.rs`），'
     '于是比较 `2` 和 `[1,2]`。建议第一个参数不是数组时报错。'),
    ('`METADATA$FILE_ROW_NUMBER` 从 0 开始',
     "SELECT MIN(METADATA$FILE_ROW_NUMBER) FROM @s (FILE_FORMAT => 'CSV');  -- Snowflake 1，Databend 0",
     '`src/query/storages/common/stage/src/read/columnar/internal_columns.rs` 从 `start_row = 0` 生成；'
     'sqllogictest `stage/formats/arrow/arrow_copy.test` 按 0 写了期望值。直接改会影响现有用户，建议加 setting。'),
]

FINDINGS = [
    '**全局设置会改变结果**：例如 `quoted_ident_case_sensitive` 会影响带引号的标识符匹配。测试会话会尝试在会话级恢复默认值。',
    '**api.databend.com 偶尔丢 session_id cookie（Cloud 入口问题，不是 SQL 问题）**：通过 personal token 入口 '
    '执行 `CREATE TEMP TABLE` 后，下一条语句约半数报 5110（`temporary tables in session ... expired after idle '
    'for more than 14400 seconds`）。失败的那次响应只返回 `last_refresh_time` cookie，没有 `session_id`；成功的都带 '
    '`session_id`。同样的请求直接发到租户 SQL 网关（`<tenant>.gw...databend.com`）6/6 成功，两个 cookie 都在；'
    'databend-driver 走 SQL 网关 10/10 成功。需要 Cloud 团队看一下 api.databend.com 转发 Set-Cookie 的逻辑。',
    '**Python / JavaScript UDF**：Cloud 默认未开启（报 `UDF python script is not enabled in config`），客户联系官方开启即可；Databend 写法已在自托管 v1.2.979 验证。是否默认开启值得评估。',
    '**BITMAP_CONSTRUCT_AGG 不接受有符号整数**：INT 列直接聚合报 `expect unsigned integer`，必须先转 UINT64。业务主键大多是 INT / BIGINT，建议接受非负的有符号整数。',
    '**额外能力验证中未通过的项**：快照标签（`ALTER TABLE ... CREATE TAG`）在 978 上仍需 `enable_experimental_table_ref = 1`；`CREATE AGGREGATING INDEX` 按文档写法报语法错误（parser 已不识别，`enable_aggregating_index_scan` 也在 #21555 中列为退役 setting，但文档 `07-aggregating-index` 和 `system.indexes` 示例还在）；对已有数据建倒排索引后直接 `MATCH` 报索引缺失，需要先 `REFRESH INVERTED INDEX`。',
    '**其他偶发失败**：HTTP 偶尔 SSL EOF，单独重跑通过。',
    '**数据共享（Cloud）并发**：978 上 8 个会话并发时，`DESC SHARE` 的前置授权也出现过一次 '
    '`Failed to update share after 20 concurrent retries`，单独重跑通过。',
    '**数据共享（自托管 979）**：8–10 个 share 并发对同一个 database 执行 `GRANT USAGE ... TO SHARE` 时报 '
    '`Failed to update share after 20 concurrent retries`；单线程运行正常。',
    '**数据共享（Cloud）**：默认托管存储的表可以授权给 share，但消费方读数据文件返回 PermissionDenied；'
    '提供方在授权后才开启 `change_tracking`，消费方建 STREAM 报 `Shared table binding is stale`。',
    '**外部 stage 创建时的检查**：Cloud 会解析 endpoint 域名（不存在的域名被 egress 策略拒绝）；'
    'GCS 的 `CREDENTIAL` 必须是 service_account 形式的 JSON。',
    '**MEDIAN / QUANTILE_CONT 的 DECIMAL 插值**：v1.2.959（#20897）已修复，952 上仍返回错误结果。',
]
