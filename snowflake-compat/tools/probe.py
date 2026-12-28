#!/usr/bin/env python3
"""Run SQL statements in one Databend Cloud or self-hosted session."""
import argparse
import os
from pathlib import Path
from urllib.parse import unquote, urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--dsn', help='Databend DSN (default: DATABEND_DSN)')
    source.add_argument('--dsn-file', type=Path, help='private file containing a DSN')
    parser.add_argument('sql', nargs='+', help='one quoted statement per argument')
    args = parser.parse_args()
    dsn = args.dsn if args.dsn is not None else os.getenv('DATABEND_DSN', '')
    if args.dsn_file:
        try:
            dsn = args.dsn_file.expanduser().read_text(encoding='utf-8')
        except (OSError, UnicodeError) as exc:
            parser.error(f'cannot read DSN file: {exc}')
    dsn = dsn.strip()
    if not dsn:
        parser.error('pass --dsn, --dsn-file or set DATABEND_DSN')

    from databend_driver import BlockingDatabendClient
    try:
        password = urlsplit(dsn).password
        conn = BlockingDatabendClient(dsn).get_conn()
    except Exception as exc:
        parser.exit(1, f'Connection failed ({type(exc).__name__}); check DSN and network.\n')

    failed = False
    try:
        for sql in args.sql:
            print('>>', sql[:160])
            try:
                rows = []
                # Drain the result before reusing the session, keeping only a preview.
                for row in conn.query_iter(sql):
                    if len(rows) < 6:
                        rows.append([None if v is None else str(v) for v in row.values()])
                print('    OK', rows)
            except Exception as exc:
                failed = True
                msg = str(exc).replace(dsn, '[REDACTED]')
                if password:
                    msg = msg.replace(password, '[REDACTED]').replace(unquote(password), '[REDACTED]')
                print('    ERR', ' '.join(msg.split())[:400])
    finally:
        conn.close()
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
