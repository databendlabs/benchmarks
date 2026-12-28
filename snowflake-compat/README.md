# Snowflake SQL compatibility benchmark for Databend

Run Snowflake SQL against Databend Cloud or a self-hosted Databend instance. The benchmark checks which statements work unchanged, which pass after a rewrite, and which fail in your environment. It uses expected results defined in the test cases, not a live Snowflake connection.

You need Bash, Python 3, and a Databend DSN. No AI agent, saved Cloud profile, or separate API key is required.

## Published results

[Databend Cloud v1.2.981 · English report](results/v1.2.981-20261228-070306/compat-report.md) · [Interactive HTML (download and open locally)](results/v1.2.981-20261228-070306/compat-report.html) · [Case results (CSV)](results/v1.2.981-20261228-070306/features.csv) · [Status baseline (JSON)](cloud/baselines/results-cloud-981.json)

On build `v1.2.981-bb1359d261`, 536 of 770 checks passed unchanged and 210 passed with a rewrite (**746/770, 96.88%**). The other 24 did not pass. There were no setup errors. All 14 additional checks passed separately.

Cleanup issued 66 warnings across 52 cases: 64 for `DROP PIPE` and 2 for `DROP DYNAMIC TABLE`. These are not part of the compatibility score. The published files omit environment identifiers and raw server diagnostics.

## Quick start

> **Use a dedicated test tenant or instance.** The main and additional suites each create a private `sf_compat_<random>` database and drop it on exit. Tests also create tasks, stages, shares, and other objects. Do not run two suites against the same tenant at once. Cloud usage may incur charges.

From the `snowflake-compat` directory, install the driver once:

```bash
python3 -m pip install -r requirements.txt
```

### Databend Cloud

Copy the full DSN from the Databend Cloud console. The example below shows the format. Use your own SQL gateway hostname, credentials, database, and warehouse, and keep the TLS settings from the console.

```bash
./run.sh --dsn 'databend://<user>:<password>@<sql-gateway-host>:443/default?warehouse=<warehouse>'
```

To keep credentials out of shell history, save the DSN in `~/.config/databend.dsn` as a single line without quotes or `export`. Then run:

```bash
chmod 600 ~/.config/databend.dsn
./run.sh --dsn-file ~/.config/databend.dsn
```

If your environment already provides `DATABEND_DSN`, run **`./run.sh`** with no arguments.

### Self-hosted Databend

For a local instance with passwordless access and TLS disabled:

```bash
./run.sh --dsn 'databend://root:@127.0.0.1:8000/default?sslmode=disable'
```

### View the report

The `Output:` line identifies the run directory, for example `reports/v1.2.979-20261228-140151/`. The run ID combines the release from `SELECT version()` with the UTC start time (`YYYYMMDD-HHMMSS`). The full build string remains in `results.json`. An explicit `--output` path is used as supplied. When the command finishes, open **`compat-report.html`** in that directory.

## Options

| Option | Purpose | Default |
| --- | --- | --- |
| `--dsn DSN` | Full Databend connection string | `DATABEND_DSN` |
| `--dsn-file PATH` | Read the DSN from a private file instead of `--dsn` | None |
| `--lang en\|zh` | Language of the HTML, Markdown, and CSV reports | `en` |
| `--workers N` | Number of parallel workers per suite; must be positive | `6` |
| `--output DIR` | Write to this directory, replacing files with the same names | New directory under `reports/` |
| `-h`, `--help` | Show options without connecting | |

An explicit DSN or file takes precedence over the environment. The initial database in the DSN must be accessible. The runner uses that connection to create the isolated database. Test sessions use UTC.

```bash
# With DATABEND_DSN set, use four workers and a predictable output path.
./run.sh --workers 4 --output reports/test
```

## Read the results

The runner tries the Snowflake statement first. If it fails or returns unexpected rows, the runner tries the Databend rewrite when one is defined. Some checks expect an error. Checks without expected rows verify execution only; a passing rewrite does not guarantee identical behavior.

| JSON status | Meaning |
| --- | --- |
| `native` | The original SQL met the case's expectations. |
| `rewrite` | Only the Databend rewrite passed. |
| `unsupported` | The original SQL failed and no rewrite passed. Check permissions, licensing, and configuration before concluding the feature is unavailable. |
| `error` | Case setup failed. Inspect the error before interpreting the result. |

The **native rate** counts `native` cases. The **migration rate** counts `native` and `rewrite` cases. Both divide by all main checks, including setup errors. The additional Databend checks do not affect either rate.

| File | Contents |
| --- | --- |
| `compat-report.html` | Executive summary, area chapters, group breakdowns, searchable SQL comparisons, and status filters |
| `compat-report.md` | Summary and per-case SQL examples |
| `features.csv` | One row per main check for spreadsheet analysis |
| `internal-report.md` | Cases to review and historical comparisons |
| `results.json` | Main results, SQL, expected rows, samples, and diagnostics |
| `extras-results.json` | Additional Databend capabilities |

### Automatic baselines

After both suites and report generation finish successfully, `./run.sh` saves a local snapshot in `cloud/baselines/`, for example `v1.2.980-20261228-062035.json`. A suffix prevents collisions. Snapshots contain build and run metadata, an environment fingerprint, and per-case outcomes, not DSNs, SQL, result samples, or diagnostics. They include failed checks and setup errors. Generated snapshots are ignored by Git.

The English report compares against the most recent earlier snapshot for the same endpoint, port, tenant (when available), and warehouse. It distinguishes overall rates from shared checks without setup errors. When no matching run exists, a bundled Cloud reference for that release may be shown instead. Single-suite runs and report regeneration do not create baselines.

### Regenerate reports without a database

Use both JSON files from the same run. This example creates English and Chinese reports side by side without rerunning any SQL:

```bash
d=reports/test
python3 cloud/build_report.py --results "$d/results.json" --extras "$d/extras-results.json" --output "$d/en"
python3 cloud/build_report.py --lang zh --results "$d/results.json" --extras "$d/extras-results.json" --output "$d/zh"
```

## Coverage

The suite contains **770 main checks** in [11 areas](cloud/cases/) and **14 additional checks** in [extras.py](cloud/extras.py). These counts refer to test cases, not entries in the Snowflake SQL reference.

| Area | Checks | Area | Checks |
| --- | ---: | --- | ---: |
| Data types (`types`) | 56 | Queries (`select`) | 100 |
| `dml` | 29 | `ddl` | 87 |
| `stage` | 66 | `copy` | 51 |
| `task` | 28 | `merge` | 24 |
| Data sharing (`share`) | 39 | Vectors and bitmaps (`vector_bitmap`) | 17 |
| `functions` | 273 | | |

See the [runner guide](cloud/README.md) to rerun selected cases, compare versions, or add a test.

## CI

Inject `DATABEND_DSN` as a protected secret, serialize jobs targeting the same tenant, and collect `reports/ci/` as a build artifact. Restrict access to diagnostic files because they contain SQL and server errors.

```bash
set -e
python3 -m pip install -r requirements.txt
./run.sh --workers 4 --output reports/ci
```

Exit code `0` means the workflow completed, not that every check passed. To fail a job on setup errors, add this step:

```bash
python3 - <<'PY'
import json
from pathlib import Path
rows = json.loads(Path('reports/ci/results.json').read_text())['results']
errors = [r['id'] for r in rows if r['status'] == 'error']
if errors:
    raise SystemExit('Setup failed: ' + ', '.join(errors))
PY
```

## Troubleshooting

**Check connectivity without creating fixtures:**

```bash
python3 tools/probe.py --dsn-file ~/.config/databend.dsn 'SELECT version()'
```

**Fixture setup failed:** Check that the initial database exists and that the user can create and drop test databases, create tables, and insert rows. Tasks, stages, and sharing require additional privileges.

**Cleanup:** Each attempt cleans up its objects, retries failed statements once, and reports persistent failures as `[WARN cleanup]`. Each suite attempts to drop only its own database, even after setup errors or Ctrl+C. The database name is printed and recorded as `test_database` in the corresponding JSON. Check `cleanup_errors` on individual cases if present. A forced kill or lost connection can leave resources behind. Verify ownership before manual cleanup. Existing databases such as `sf_compat` are not removed.
