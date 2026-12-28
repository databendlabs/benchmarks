#!/usr/bin/env python3
"""Check whether temporary tables survive across statements in one databend-driver session.

Reads the DSN from a private file (never printed) or from DATABEND_DSN:
  python3 tools/check_temp_table.py --dsn-file ~/.config/databend.dsn [--warehouse default] [--runs 10]
"""
import argparse
import os
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from databend_driver import BlockingDatabendClient


def load_dsn(args):
    if args.dsn_file:
        path = os.path.expanduser(args.dsn_file)
        mode = os.stat(path).st_mode & 0o777
        if mode & 0o077:
            print(f'warning: {path} is readable by others (mode {oct(mode)}); run chmod 600', file=sys.stderr)
        dsn = open(path).read().strip()
    else:
        dsn = os.environ.get('DATABEND_DSN', '')
    if not dsn:
        sys.exit('no DSN: pass --dsn-file or set DATABEND_DSN')
    if args.warehouse:
        u = urlsplit(dsn)
        q = dict(parse_qsl(u.query))
        q['warehouse'] = args.warehouse
        dsn = urlunsplit((u.scheme, u.netloc, u.path, urlencode(q), ''))
    return dsn


def redact(msg, dsn):
    pw = urlsplit(dsn).password
    msg = ' '.join(str(msg).split())
    return msg.replace(pw, '[REDACTED]') if pw else msg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dsn-file')
    ap.add_argument('--warehouse')
    ap.add_argument('--runs', type=int, default=10)
    a = ap.parse_args()
    dsn = load_dsn(a)
    host = urlsplit(dsn).hostname
    ok = 0
    for i in range(a.runs):
        conn = BlockingDatabendClient(dsn).get_conn()
        step = 'connect'
        try:
            if i == 0:
                print('version:', conn.query_row('SELECT version()').values()[0], '| host:', host)
            for step, sql in [('create', 'CREATE TEMP TABLE pr_tmp_drv (id INT)'),
                              ('insert', 'INSERT INTO pr_tmp_drv VALUES (1)')]:
                conn.exec(sql)
            step = 'select'
            n = conn.query_row('SELECT COUNT(*) FROM pr_tmp_drv').values()[0]
            ok += n == 1
            print(f'run {i}: ok (count={n})')
        except Exception as exc:  # noqa: BLE001
            code = re.search(r'\[(\d{4})\]', str(exc))
            print(f'run {i}: failed at {step}: [{code.group(1) if code else "?"}] {redact(exc, dsn)[:220]}')
        finally:
            conn.close()
    print(f'{ok}/{a.runs} runs kept the temp table across statements')


if __name__ == '__main__':
    main()
