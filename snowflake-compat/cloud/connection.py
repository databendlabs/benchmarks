"""Standalone Databend connection options for the benchmark CLIs."""
import os
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit


def add_options(parser):
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--dsn', help='Databend DSN (default: DATABEND_DSN)')
    group.add_argument('--dsn-file', type=Path, help='private file containing a Databend DSN')


def resolve(parser, args):
    dsn = args.dsn if args.dsn is not None else os.getenv('DATABEND_DSN', '')
    if args.dsn_file:
        try:
            dsn = args.dsn_file.expanduser().read_text(encoding='utf-8')
        except (OSError, UnicodeError) as exc:
            parser.error(f'cannot read DSN file: {exc}')
    dsn = dsn.strip()
    if not dsn:
        parser.error('pass --dsn, --dsn-file or set DATABEND_DSN')
    try:
        url = urlsplit(dsn)
        if not url.scheme or not url.hostname:
            raise ValueError
        url.port  # validate port
    except ValueError:
        parser.error('invalid Databend DSN')
    return dsn


def connect(dsn):
    try:
        from databend_driver import BlockingDatabendClient
    except ImportError:
        raise SystemExit('Install the driver: python3 -m pip install databend-driver') from None
    try:
        return BlockingDatabendClient(dsn).get_conn()
    except Exception as exc:
        raise SystemExit(f'Connection failed ({type(exc).__name__}); check DSN and network.') from None


def redact(exc, dsn):
    url = urlsplit(dsn)
    secrets = [url.password, unquote(url.password or '')]
    secrets.extend(v for k, v in parse_qsl(url.query) if any(s in k.lower() for s in ('token', 'password', 'secret', 'key')))
    msg = str(exc).replace(dsn, '[REDACTED]')
    for value in secrets:
        if value:
            msg = msg.replace(value, '[REDACTED]')
    return ' '.join(msg.split())
