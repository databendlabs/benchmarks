# Benchmark runner guide

For installation and the full suite, start with the [project README](../README.md). Run the commands below from `snowflake-compat/`, not from `cloud/`. Despite its name, this directory contains the runner for both Cloud and self-hosted Databend.

## Run selected cases

Set `DATABEND_DSN` or pass `--dsn-file PATH` to each test command. Even a single check creates and cleans up a dedicated `sf_compat_<random>` database. Within SQL templates, `sf_compat` is replaced by that database name. Use a dedicated test environment.

```bash
mkdir -p reports/debug
python3 cloud/run_cases.py --ids fn.median --out reports/debug/results.json
python3 cloud/run_cases.py --only copy,task --workers 2 --out reports/debug/results.json
```

`--ids` and `--only` merge results by case ID into the specified file. Use separate directories for different targets, versions, or configurations. A report built from a subset summarizes only the available cases.

## Refresh a complete report

Start with an existing full run. This example retests one area, reruns the additional checks, and rebuilds the English report:

```bash
d=reports/test
python3 cloud/run_cases.py --only select --out "$d/results.json"
python3 cloud/run_extras.py --out "$d/extras-results.json"
python3 cloud/build_report.py --results "$d/results.json" --extras "$d/extras-results.json" --output "$d"
```

Only the first two steps connect to Databend. For Chinese reports, add `--lang zh` to the last command. Use `--suffix=-zh` to keep both languages in the same directory. The suffix applies to the reports, not the input JSON files.

## Compare versions

```bash
python3 cloud/compare.py --old reports/before/results.json --new reports/after/results.json
```

This writes `cloud/compare.md`. You can also pass two auto-saved `baselines/<run-id>.json` files. They contain statuses only, so use full `results.json` files to inspect diagnostics and distinguish deployment restrictions from SQL regressions. Use comparable permissions, settings, and case selections. The internal report separately reads the [historical snapshots](baselines/) listed in `VERSIONS` in [build_report.py](build_report.py).

## Add a case

Each module in [cases/](cases/) defines a `CASES` list. For example, add the following entry to `CASES` in [select.py](cases/select.py):

```python
s('emp_count_demo', 'Basics', 'Count employees',
  'SELECT COUNT(*) FROM emp', [['6']]),
```

The `s()` helper adds the `sel.` prefix. Test the new case in isolation:

```bash
mkdir -p reports/debug
python3 cloud/run_cases.py --ids sel.emp_count_demo --out reports/debug/demo.json
```

- Keep IDs globally unique. Use English feature names, group labels, and notes for the default report.
- `sf` and optional `db` accept a statement or a list of statements. The last statement supplies the rows for comparison.
- `expect` is a list of rows. Use `None` for SQL `NULL` inside a row. Omitting `expect` checks execution only. Use `db_expect` if a rewrite has a different expected result.
- Use `expect_error=True` when the original statement should fail. The runner checks for an error, not a specific error code.
- Use `{p}` as an object-name prefix and provide `cleanup` statements. A rewrite runs in a fresh session with its own `setup`. Sharing cases use `{tenant}` for the current tenant ID.
- Shared data is defined in [fixtures.py](cases/fixtures.py). Additional, unscored checks live in [extras.py](extras.py).

## Inspect session behavior

[probe.py](../tools/probe.py) executes each quoted argument in one session and previews up to six rows per statement. It continues after a statement error and exits with code 1 if any statement failed.

```bash
python3 tools/probe.py "SET timezone = 'UTC'" 'SELECT now()'
```

To check whether temporary tables persist across statements, use the dedicated diagnostic:

```bash
python3 tools/check_temp_table.py --dsn-file ~/.config/databend.dsn --runs 10
```
