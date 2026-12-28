"""Run both suites and build reports without depending on an agent or saved target."""
import argparse
import json
import baseline
import os
from pathlib import Path
import subprocess
import sys
from itertools import count

import connection
import run_cases

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(prog='run.sh', description=__doc__,
                                     epilog='Use a test account: the benchmark creates and drops isolated test databases.')
    connection.add_options(parser)
    parser.add_argument('--lang', choices=('en', 'zh'), default='en', help='report language (default: en)')
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--output', type=Path, help='output directory (default: new directory under reports/)')
    args = parser.parse_args()
    dsn = connection.resolve(parser, args)
    if args.workers < 1:
        parser.error('--workers must be positive')
    base = args.output.expanduser().resolve() if args.output else HERE.parent / 'reports'
    base.mkdir(parents=True, exist_ok=True)
    cases = run_cases.load_cases(run_cases.AREAS)
    with run_cases.benchmark(dsn) as data:
        out = run_main(args, base, dsn, cases, data)
    extras = out / 'extras-results.json'
    env = dict(os.environ, DATABEND_DSN=dsn)
    rc = subprocess.call([sys.executable, HERE / 'run_extras.py', '--workers', str(args.workers), '--out', extras], env=env)
    if rc:
        return rc
    rc = subprocess.call([sys.executable, HERE / 'build_report.py', '--results', out / 'results.json',
                          '--extras', extras, '--output', out, '--lang', args.lang])
    if rc:
        return rc
    snapshot = baseline.save(data, json.loads(extras.read_text(encoding='utf-8')))
    print('Baseline:', snapshot)
    return 0


def run_main(args, base, dsn, cases, data):
    out = base
    if not args.output:
        for n in count(1):
            out = base / (data['run_id'] if n == 1 else f"{data['run_id']}-{n}")
            try:
                out.mkdir()
                break
            except FileExistsError:
                continue
    print('Output:', out, flush=True)
    run_cases.execute(dsn, data, cases, args.workers, out / 'results.json', {})
    return out


if __name__ == '__main__':
    sys.exit(main())
