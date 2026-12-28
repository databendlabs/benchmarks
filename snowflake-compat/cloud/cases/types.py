"""Data types: create a column with the Snowflake type name, insert, read back."""


def t(id_, group, sf_type, value_sql, expect, db_type=None, note='', select='c'):
    def stmts(tp):
        return [f"CREATE OR REPLACE TABLE {{p}} (c {tp})",
                f"INSERT INTO {{p}} SELECT {value_sql}",
                f"SELECT {select} FROM {{p}}"]
    c = dict(id=f'type.{id_}', group=group, feature=sf_type, sf=stmts(sf_type),
             expect=[[expect]], note=note)
    if db_type:
        c['db'] = stmts(db_type)
    return c


CASES = [
    # numeric
    t('number_ps', '数值', 'NUMBER(10,2)', '12.345', '12.35', 'DECIMAL(10,2)',
      'Snowflake 舍入到 scale；Databend 用 DECIMAL(p,s)'),
    t('number_bare', '数值', 'NUMBER', '123', '123', 'DECIMAL(38,0)', 'NUMBER 默认 NUMBER(38,0)'),
    t('decimal', '数值', 'DECIMAL(10,2)', '12.345', '12.35'),
    t('numeric', '数值', 'NUMERIC(10,2)', '12.345', '12.35', 'DECIMAL(10,2)'),
    t('dec', '数值', 'DEC(10,2)', '12.345', '12.35', 'DECIMAL(10,2)'),
    t('int', '数值', 'INT', '42', '42'),
    t('integer', '数值', 'INTEGER', '42', '42'),
    t('bigint', '数值', 'BIGINT', '9000000000', '9000000000'),
    t('smallint', '数值', 'SMALLINT', '42', '42'),
    t('tinyint', '数值', 'TINYINT', '42', '42'),
    t('byteint', '数值', 'BYTEINT', '42', '42', 'TINYINT'),
    t('int_range', '数值', 'INT', '9000000000', '9000000000', 'BIGINT',
      'Snowflake 的 INT 是 NUMBER(38,0) 的别名，可存 38 位整数；Databend INT 是 32 位，超出范围需用 BIGINT 或 DECIMAL(38,0)'),
    t('float', '数值', 'FLOAT', '1.5', '1.5'),
    t('float4', '数值', 'FLOAT4', '1.5', '1.5', 'FLOAT'),
    t('float8', '数值', 'FLOAT8', '1.5', '1.5', 'DOUBLE'),
    t('double', '数值', 'DOUBLE', '1.5', '1.5'),
    t('double_precision', '数值', 'DOUBLE PRECISION', '1.5', '1.5'),
    t('real', '数值', 'REAL', '1.5', '1.5'),
    t('decfloat', '数值', 'DECFLOAT', '1.5', '1.5', 'DECIMAL(38,10)', 'DECFLOAT 无对应类型，可用 DECIMAL 近似'),
    # string / binary
    t('varchar_n', '字符串', 'VARCHAR(100)', "'abc'", 'abc'),
    t('varchar', '字符串', 'VARCHAR', "'abc'", 'abc'),
    t('string', '字符串', 'STRING', "'abc'", 'abc'),
    t('text', '字符串', 'TEXT', "'abc'", 'abc'),
    t('char', '字符串', 'CHAR(10)', "'abc'", 'abc'),
    t('character', '字符串', 'CHARACTER', "'a'", 'a'),
    t('nchar', '字符串', 'NCHAR(10)', "'abc'", 'abc', 'VARCHAR'),
    t('nvarchar', '字符串', 'NVARCHAR(10)', "'abc'", 'abc', 'VARCHAR'),
    t('nvarchar2', '字符串', 'NVARCHAR2(10)', "'abc'", 'abc', 'VARCHAR'),
    t('char_varying', '字符串', 'CHAR VARYING(10)', "'abc'", 'abc', 'VARCHAR'),
    t('binary', '字符串', 'BINARY', "TO_BINARY('616263', 'HEX')", '616263', None,
      '结果以 HEX 显示'),
    t('varbinary', '字符串', 'VARBINARY', "TO_BINARY('616263', 'HEX')", '616263'),
    # boolean
    t('boolean', '布尔', 'BOOLEAN', 'TRUE', 'true'),
    # date / time
    t('date', '日期时间', 'DATE', "'2024-03-15'::DATE", '2024-03-15'),
    t('datetime', '日期时间', 'DATETIME', "'2024-03-15 10:20:30'::DATETIME", '2024-03-15 10:20:30'),
    t('time', '日期时间', 'TIME', "'10:20:30'::TIME", '10:20:30', None, 'Databend 没有 TIME 类型'),
    t('timestamp', '日期时间', 'TIMESTAMP', "'2024-03-15 10:20:30'::TIMESTAMP", '2024-03-15 10:20:30'),
    t('timestamp_p', '日期时间', 'TIMESTAMP(3)', "'2024-03-15 10:20:30'::TIMESTAMP", '2024-03-15 10:20:30', 'TIMESTAMP',
      'Databend 不接受精度参数，固定微秒精度'),
    t('timestamp_ntz', '日期时间', 'TIMESTAMP_NTZ', "'2024-03-15 10:20:30'", '2024-03-15 10:20:30', 'TIMESTAMP',
      'Databend TIMESTAMP_NTZ 需开启实验开关；会话时区为 UTC 时 TIMESTAMP 行为一致'),
    t('timestamp_ltz', '日期时间', 'TIMESTAMP_LTZ', "'2024-03-15 10:20:30'::TIMESTAMP", '2024-03-15 10:20:30', 'TIMESTAMP',
      'Databend TIMESTAMP 即 UTC 时刻 + 会话时区显示，对应 Snowflake TIMESTAMP_LTZ'),
    t('timestamp_tz', '日期时间', 'TIMESTAMP_TZ', "'2024-03-15 10:20:30 +08:00'", '2024-03-15 10:20:30 +0800', None,
      '保存偏移量；输出格式可能不同', select='c::VARCHAR'),
    dict(id='type.timestamp_default_ntz', group='日期时间', feature='TIMESTAMP 默认无时区语义',
         sf=["CREATE OR REPLACE TABLE {p} (c TIMESTAMP)",
             "INSERT INTO {p} VALUES ('2024-03-15 10:00:00')",
             "ALTER SESSION SET TIMEZONE = 'Asia/Shanghai'",
             "SELECT c::VARCHAR FROM {p}"],
         expect=[['2024-03-15 10:00:00']],
         db=["CREATE OR REPLACE TABLE {p} (c TIMESTAMP)",
             "INSERT INTO {p} VALUES ('2024-03-15 10:00:00')",
             "SET timezone = 'UTC'",
             "SELECT c::VARCHAR FROM {p}"],
         note='Snowflake 的 TIMESTAMP 默认映射 TIMESTAMP_NTZ，不随会话时区变化；Databend TIMESTAMP 按会话时区显示，迁移时固定 timezone=UTC 或改用 TIMESTAMP_NTZ'),
    # Non-UTC session: ISO strings with Z / offsets. setup is the Databend form of the Snowflake precondition
    # ALTER SESSION SET TIMEZONE = 'Asia/Shanghai'; Snowflake results assume TIMESTAMP_TYPE_MAPPING = TIMESTAMP_NTZ.
    *[dict(id=f'type.tz_sh_{id_}', group='日期时间', feature=feat, setup=["SET timezone = 'Asia/Shanghai'"],
           sf=[sf], expect=[[exp]], db=db, note=note) for id_, feat, sf, exp, db, note in [
        ('iso_z_timestamp', "Asia/Shanghai 会话：'...Z'::TIMESTAMP",
         "SELECT LEFT('2026-12-19T21:38:00.302Z'::TIMESTAMP::VARCHAR, 23)", '2026-12-19 21:38:00.302',
         ["SELECT LEFT(REPLACE('2026-12-19T21:38:00.302Z', 'Z', '')::TIMESTAMP::VARCHAR, 23)"],
         'Snowflake 默认 NTZ 丢弃 Z；Databend 按 UTC 解析后换算到会话时区，得到 2026-12-20 05:38'),
        ('iso_z_datetime', "Asia/Shanghai 会话：'...Z'::DATETIME",
         "SELECT LEFT('2026-12-19T21:38:00.302Z'::DATETIME::VARCHAR, 23)", '2026-12-19 21:38:00.302',
         ["SELECT LEFT(REPLACE('2026-12-19T21:38:00.302Z', 'Z', '')::DATETIME::VARCHAR, 23)"],
         'DATETIME 在 Snowflake 是 TIMESTAMP_NTZ 的别名，在 Databend 是 TIMESTAMP 的别名'),
        ('iso_z_to_date', "Asia/Shanghai 会话：'...Z'::TIMESTAMP::DATE",
         "SELECT '2026-12-19T21:38:00.302Z'::TIMESTAMP::DATE", '2026-12-19',
         ["SELECT REPLACE('2026-12-19T21:38:00.302Z', 'Z', '')::TIMESTAMP::DATE"],
         'Databend 先换算时区再取日期，得到 2026-12-20，按天分区和汇总会错一天'),
        ('iso_offset', "Asia/Shanghai 会话：'...-05:00'::TIMESTAMP",
         "SELECT LEFT('2026-12-19T21:38:00.302-05:00'::TIMESTAMP::VARCHAR, 23)", '2026-12-19 21:38:00.302',
         ["SELECT LEFT(LEFT('2026-12-19T21:38:00.302-05:00', 23)::TIMESTAMP::VARCHAR, 23)"],
         'Snowflake 默认 NTZ 丢弃偏移；Databend 按偏移换算，得到 2026-12-20 10:38'),
        ('ltz', "Asia/Shanghai 会话：'...Z'::TIMESTAMP_LTZ",
         "SELECT LEFT('2026-12-19T21:38:00.302Z'::TIMESTAMP_LTZ::VARCHAR, 23)", '2026-12-20 05:38:00.302', None,
         'LTZ 两边语义一致，作为对照'),
        ('ntz_offset', "Asia/Shanghai 会话：'...-05:00'::TIMESTAMP_NTZ",
         "SELECT LEFT('2026-12-19T21:38:00.302-05:00'::TIMESTAMP_NTZ::VARCHAR, 23)", '2026-12-19 21:38:00.302',
         ["SET enable_timestamp_ntz = 1",
          "SELECT LEFT(LEFT('2026-12-19T21:38:00.302-05:00', 23)::TIMESTAMP_NTZ::VARCHAR, 23)"],
         'Databend TIMESTAMP_NTZ 为实验特性，且拒绝带偏移的输入（接受 Z）；Snowflake 忽略偏移'),
    ]],
    t('interval', '日期时间', 'INTERVAL', "TO_INTERVAL('1 day')", '1 day', None,
      'Snowflake 没有 INTERVAL 列类型（只能做常量），这里记录 Databend 的扩展'),
    # semi-structured
    t('variant', '半结构化', 'VARIANT', """PARSE_JSON('{"a":1}')""", '{"a":1}'),
    t('object', '半结构化', 'OBJECT', """PARSE_JSON('{"a":1}')""", '{"a":1}', 'VARIANT', 'OBJECT 列用 VARIANT 存储'),
    t('array', '半结构化', 'ARRAY', "PARSE_JSON('[1,2]')", '[1,2]', 'VARIANT', '无元素类型的 ARRAY 用 VARIANT 或 ARRAY(T)'),
    t('array_typed', '半结构化', 'ARRAY(INT)', '[1, 2]', '[1,2]'),
    t('object_typed', '半结构化', 'OBJECT(a INT, b VARCHAR)', "OBJECT_CONSTRUCT('a', 1, 'b', 'x')", '{"a":1,"b":"x"}',
      'TUPLE(a INT, b VARCHAR)', '结构化 OBJECT 对应 Databend TUPLE', select='c::VARIANT'),
    t('map', '半结构化', 'MAP(VARCHAR, INT)', "OBJECT_CONSTRUCT('a', 1)::MAP(VARCHAR, INT)", '{"a":1}', None, '',
      select='c::VARIANT'),
    # geo / vector
    t('geography', '空间', 'GEOGRAPHY', "TO_GEOGRAPHY('POINT(1 2)')", 'POINT(1 2)', None, '', select='ST_ASWKT(c)'),
    t('geometry', '空间', 'GEOMETRY', "TO_GEOMETRY('POINT(1 2)')", 'POINT(1 2)', None, '', select='ST_ASWKT(c)'),
]

# The db rewrite for VECTOR also has to drop the element type in the cast.
for c in CASES:
    if c['id'] == 'type.object_typed':
        c['db'] = ["CREATE OR REPLACE TABLE {p} (c TUPLE(a INT, b VARCHAR))",
                   "INSERT INTO {p} SELECT (1, 'x')",
                   "SELECT c:a, c:b FROM {p}"]
        c['db_expect'] = [['1', 'x']]
    if c['id'] == 'type.map':
        c['db'] = ["CREATE OR REPLACE TABLE {p} (c MAP(VARCHAR, INT))",
                   "INSERT INTO {p} SELECT MAP(['a'], [1])",
                   "SELECT c['a'] FROM {p}"]
        c['db_expect'] = [['1']]
