"""Shared read-only tables in database sf_compat, created once per run."""

SETUP = [
    "CREATE OR REPLACE TABLE sf_compat.emp (id INT, name VARCHAR, dept VARCHAR, salary DECIMAL(10,2), hired DATE, mgr INT)",
    """INSERT INTO sf_compat.emp VALUES
        (1, 'Alice', 'eng', 120.00, '2020-01-15', NULL),
        (2, 'Bob', 'eng', 100.00, '2021-03-01', 1),
        (3, 'Carol', 'eng', 100.00, '2022-07-10', 1),
        (4, 'Dan', 'sales', 90.00, '2019-11-20', 1),
        (5, 'Eve', 'sales', 80.00, '2023-02-05', 4),
        (6, 'Frank', 'hr', 70.00, '2018-06-30', 1)""",
    "CREATE OR REPLACE TABLE sf_compat.sales (region VARCHAR, quarter VARCHAR, amount INT)",
    """INSERT INTO sf_compat.sales VALUES
        ('east', 'Q1', 10), ('east', 'Q2', 20), ('west', 'Q1', 30), ('west', 'Q2', 40), ('west', 'Q2', 5)""",
    "CREATE OR REPLACE TABLE sf_compat.j (id INT, v VARIANT)",
    """INSERT INTO sf_compat.j SELECT 1, parse_json('{"name":"a","tags":["x","y"],"addr":{"city":"SF"}}')
       UNION ALL SELECT 2, parse_json('{"name":"b","tags":[],"addr":{"city":"NY"}}')""",
    "CREATE OR REPLACE TABLE sf_compat.trades (sym VARCHAR, ts TIMESTAMP, qty INT)",
    "INSERT INTO sf_compat.trades VALUES ('A', '2024-01-01 10:00:05', 1), ('A', '2024-01-01 10:00:15', 2)",
    "CREATE OR REPLACE TABLE sf_compat.quotes (sym VARCHAR, ts TIMESTAMP, px INT)",
    "INSERT INTO sf_compat.quotes VALUES ('A', '2024-01-01 10:00:00', 100), ('A', '2024-01-01 10:00:10', 101)",
]
