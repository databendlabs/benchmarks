"""Vector and bitmap. Only Snowflake features are scored here; Databend-only capabilities (vector index,
bitmap set operations) are described separately in the report.

Snowflake bitmap model (positive values): bucket = (x - 1) DIV 32768 + 1, bit position = (x - 1) % 32768,
BITMAP_CONSTRUCT_AGG builds a BINARY bitmap per bucket, BITMAP_OR_AGG merges, BITMAP_COUNT counts.
Databend has a native BITMAP type (64-bit roaring), so values are aggregated directly without buckets.
"""

E = 'emp'
DROP = ["DROP TABLE IF EXISTS {p}", "DROP TABLE IF EXISTS {p}_bm"]
EMB = ["CREATE OR REPLACE TABLE {p} (id INT, v VECTOR(3))",
       "INSERT INTO {p} VALUES (1, [1.0, 0.0, 0.0]), (2, [0.9, 0.1, 0.0]), (3, [0.0, 1.0, 0.0]), (4, [0.0, 0.0, 1.0])"]


def v(id_, group, feature, sf, expect=None, db=None, note='', setup=(), **kw):
    c = dict(id=f'vb.{id_}', group=group, feature=feature, sf=[sf] if isinstance(sf, str) else list(sf),
             expect=expect, note=note, setup=list(setup), cleanup=DROP)
    if db:
        c['db'] = [db] if isinstance(db, str) else list(db)
    c.update(kw)
    return c


CASES = [
    # --- 向量 ---
    v('vector_float', '向量', 'VECTOR(FLOAT, n) 列类型',
      ["CREATE OR REPLACE TABLE {p} (c VECTOR(FLOAT, 3))", "INSERT INTO {p} SELECT [1.0, 2.0, 3.0]::VECTOR(FLOAT, 3)",
       "SELECT COUNT(*) FROM {p}"], [['1']],
      ["CREATE OR REPLACE TABLE {p} (c VECTOR(3))", "INSERT INTO {p} SELECT [1.0, 2.0, 3.0]::VECTOR(3)",
       "SELECT COUNT(*) FROM {p}"], '写成 VECTOR(n)，元素类型固定为 Float32'),
    v('vector_int', '向量', 'VECTOR(INT, n) 列类型',
      ["CREATE OR REPLACE TABLE {p} (c VECTOR(INT, 3))", "INSERT INTO {p} SELECT [1, 2, 3]::VECTOR(INT, 3)",
       "SELECT COUNT(*) FROM {p}"], [['1']],
      ["CREATE OR REPLACE TABLE {p} (c VECTOR(3))", "INSERT INTO {p} SELECT [1, 2, 3]::VECTOR(3)",
       "SELECT COUNT(*) FROM {p}"], '没有整数向量，用 Float32 向量存储；2^24 以内的整数可以精确表示'),
    v('vector_cast', '向量', '数组转换为向量 ::VECTOR(FLOAT, n)',
      "SELECT [3.0, 4.0]::VECTOR(FLOAT, 2) IS NOT NULL", [['true']], "SELECT [3.0, 4.0]::VECTOR(2) IS NOT NULL"),
    v('cosine_similarity', '向量', 'VECTOR_COSINE_SIMILARITY',
      "SELECT VECTOR_COSINE_SIMILARITY([1.0, 0.0]::VECTOR(FLOAT, 2), [1.0, 1.0]::VECTOR(FLOAT, 2))", [['0.70710677']],
      "SELECT 1 - COSINE_DISTANCE([1.0, 0.0]::VECTOR(2), [1.0, 1.0]::VECTOR(2))",
      'Databend 提供余弦距离，相似度 = 1 - COSINE_DISTANCE'),
    v('l2_distance', '向量', 'VECTOR_L2_DISTANCE',
      "SELECT VECTOR_L2_DISTANCE([0.0, 0.0]::VECTOR(FLOAT, 2), [3.0, 4.0]::VECTOR(FLOAT, 2))", [['5']],
      "SELECT L2_DISTANCE([0.0, 0.0]::VECTOR(2), [3.0, 4.0]::VECTOR(2))"),
    v('l1_distance', '向量', 'VECTOR_L1_DISTANCE',
      "SELECT VECTOR_L1_DISTANCE([0.0, 0.0]::VECTOR(FLOAT, 2), [3.0, 4.0]::VECTOR(FLOAT, 2))", [['7']],
      "SELECT L1_DISTANCE([0.0, 0.0]::VECTOR(2), [3.0, 4.0]::VECTOR(2))"),
    v('inner_product', '向量', 'VECTOR_INNER_PRODUCT',
      "SELECT VECTOR_INNER_PRODUCT([1.0, 2.0]::VECTOR(FLOAT, 2), [3.0, 4.0]::VECTOR(FLOAT, 2))", [['11']],
      "SELECT INNER_PRODUCT([1.0, 2.0]::VECTOR(2), [3.0, 4.0]::VECTOR(2))"),
    v('topk', '向量', '相似度 Top-K 检索（ORDER BY 相似度 DESC LIMIT k）',
      "SELECT id FROM {p} ORDER BY VECTOR_COSINE_SIMILARITY(v, [1.0, 0.0, 0.0]::VECTOR(FLOAT, 3)) DESC LIMIT 2",
      [['1'], ['2']], "SELECT id FROM {p} ORDER BY COSINE_DISTANCE(v, [1.0, 0.0, 0.0]::VECTOR(3)) ASC LIMIT 2",
      '按距离升序排序，结果与按相似度降序相同', setup=EMB),
    v('topk_l2', '向量', '欧氏距离 Top-K 检索',
      "SELECT id FROM {p} ORDER BY VECTOR_L2_DISTANCE(v, [0.0, 0.9, 0.1]::VECTOR(FLOAT, 3)) LIMIT 1", [['3']],
      "SELECT id FROM {p} ORDER BY L2_DISTANCE(v, [0.0, 0.9, 0.1]::VECTOR(3)) LIMIT 1", setup=EMB),
    v('vector_avg', '向量', 'VECTOR_AVG 向量聚合',
      "SELECT VECTOR_AVG(v) IS NOT NULL FROM {p}", [['true']], note='没有向量聚合函数', setup=EMB),
    # --- Bitmap ---
    v('bucket_number', 'Bitmap', 'BITMAP_BUCKET_NUMBER', "SELECT BITMAP_BUCKET_NUMBER(32769)", [['2']],
      "SELECT FLOOR((32769 - 1) / 32768) + 1", '没有分桶函数；Databend 的 BITMAP 是 64 位，不需要分桶'),
    v('bit_position', 'Bitmap', 'BITMAP_BIT_POSITION', "SELECT BITMAP_BIT_POSITION(32769)", [['0']],
      "SELECT (32769 - 1) % 32768", '没有位位置函数；Databend 的 BITMAP 直接存值，不需要换算位位置'),
    v('construct_count', 'Bitmap', 'BITMAP_COUNT(BITMAP_CONSTRUCT_AGG(...)) 去重计数',
      f"SELECT BITMAP_COUNT(BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id))) FROM {E}", [['6']],
      f"SELECT BITMAP_COUNT(BITMAP_CONSTRUCT_AGG(id::UINT64)) FROM {E}", '直接对原值聚合，不用换算位位置；参数需是无符号整数，INT 列要转成 UINT64'),
    v('distinct_by_bucket', 'Bitmap', '按桶构建 bitmap 再汇总（Snowflake 去重计数标准写法）',
      "SELECT SUM(c) FROM (SELECT BITMAP_BUCKET_NUMBER(id) AS b, "
      f"BITMAP_COUNT(BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id))) AS c FROM {E} GROUP BY b)", [['6']],
      f"SELECT BITMAP_COUNT(BITMAP_CONSTRUCT_AGG(id::UINT64)) FROM {E}", '不需要分桶，一次聚合即可（INT 列转成 UINT64）'),
    v('or_agg_rollup', 'Bitmap', '预聚合 bitmap 表 + BITMAP_OR_AGG 上卷',
      ["CREATE OR REPLACE TABLE {p}_bm AS SELECT dept, BITMAP_BUCKET_NUMBER(id) AS b, "
       f"BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id)) AS bm FROM {E} GROUP BY dept, b",
       "SELECT SUM(c) FROM (SELECT b, BITMAP_COUNT(BITMAP_OR_AGG(bm)) AS c FROM {p}_bm GROUP BY b)"], [['6']],
      [f"CREATE OR REPLACE TABLE {{p}}_bm AS SELECT dept, BITMAP_CONSTRUCT_AGG(id::UINT64) AS bm FROM {E} GROUP BY dept",
       "SELECT BITMAP_COUNT(BITMAP_OR_AGG(bm)) FROM {p}_bm"], '预聚合表按维度存 BITMAP 列，上卷时直接 BITMAP_OR_AGG'),
    v('per_group_count', 'Bitmap', '预聚合 bitmap 按维度计数',
      ["CREATE OR REPLACE TABLE {p}_bm AS SELECT dept, BITMAP_BUCKET_NUMBER(id) AS b, "
       f"BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id)) AS bm FROM {E} GROUP BY dept, b",
       "SELECT dept, SUM(BITMAP_COUNT(bm)) FROM {p}_bm GROUP BY dept ORDER BY dept"],
      [['eng', '3'], ['hr', '1'], ['sales', '2']],
      [f"CREATE OR REPLACE TABLE {{p}}_bm AS SELECT dept, BITMAP_CONSTRUCT_AGG(id::UINT64) AS bm FROM {E} GROUP BY dept",
       "SELECT dept, BITMAP_COUNT(bm) FROM {p}_bm ORDER BY dept"]),
    v('binary_column', 'Bitmap', 'bitmap 存入 BINARY 列',
      ["CREATE OR REPLACE TABLE {p}_bm (dept VARCHAR, bm BINARY)",
       f"INSERT INTO {{p}}_bm SELECT dept, BITMAP_CONSTRUCT_AGG(BITMAP_BIT_POSITION(id)) FROM {E} GROUP BY dept",
       "SELECT COUNT(*) FROM {p}_bm"], [['3']],
      ["CREATE OR REPLACE TABLE {p}_bm (dept VARCHAR, bm BITMAP)",
       f"INSERT INTO {{p}}_bm SELECT dept, BITMAP_CONSTRUCT_AGG(id::UINT64) FROM {E} GROUP BY dept",
       "SELECT COUNT(*) FROM {p}_bm"], 'Snowflake 的 bitmap 是 BINARY；Databend 用 BITMAP 列类型'),
]
