#!/usr/bin/env python3
"""Run Snowflake SQL first, then try a Databend rewrite if needed."""
import argparse
import concurrent.futures as cf
import datetime as dt
import importlib
import hashlib
import json
import math
import os
import re
import uuid
import sys
from contextlib import contextmanager
from urllib.parse import parse_qs, urlsplit

import connection
from cases import fixtures

HERE = os.path.dirname(os.path.abspath(__file__))
DB = None
TENANT = ''
DEFAULT_OVERRIDES = {}
AREAS = ['types', 'select', 'dml', 'ddl', 'stage', 'copy', 'task', 'merge', 'share', 'vector_bitmap', 'functions']


@contextmanager
def session(dsn, admin=False):
    # Bootstrap using the supplied database. All test SQL uses the fixture database.
    url = urlsplit(dsn)
    if not admin:
        if not DB:
            raise RuntimeError('No active benchmark database')
        dsn = url._replace(path='/' + DB).geturl()
    conn = connection.connect(dsn)
    try:
        try:
            conn.exec("SET timezone = 'UTC'")
        except Exception as exc:
            raise SystemExit('session setup failed: ' + connection.redact(exc, dsn)) from None
        for k, v in DEFAULT_OVERRIDES.items():
            try:
                conn.exec(f"SET {k} = '{v}'")
            except Exception:
                pass  # Global-only settings cannot be overridden per session.
        yield Session(conn, dsn)
    finally:
        conn.close()


class Session:
    def __init__(self, conn, dsn):
        self.conn = conn
        self.dsn = dsn

    @staticmethod
    def fmt(v, dtype):
        if v is None:
            return None
        if isinstance(v, bool):
            return 'true' if v else 'false'
        if isinstance(v, dt.datetime):
            s = v.strftime('%Y-%m-%d %H:%M:%S.%f')
            return s + v.strftime(' %z') if 'Tz' in dtype else s
        if isinstance(v, dt.timedelta) and v.seconds == 0 and v.microseconds == 0:
            return f"{v.days} day" + ('' if abs(v.days) == 1 else 's')
        if isinstance(v, (bytes, bytearray)):
            return bytes(v).hex().upper()
        if isinstance(v, (list, tuple, dict)):
            return json.dumps(v, default=str, ensure_ascii=False)
        return str(v)

    def run(self, sql):
        try:
            it = self.conn.query_iter(sql)
            types = [f.data_type for f in it.schema().fields()]
            rows = [[self.fmt(v, types[i] if i < len(types) else '') for i, v in enumerate(r.values())] for r in it]
            return True, '', rows
        except Exception as exc:
            return False, connection.redact(exc, self.dsn), []


TS_FRAC = re.compile(r'(\d{2}:\d{2}:\d{2})\.0+(?!\d)')


def norm(v):
    if v is None:
        return 'NULL'
    s = TS_FRAC.sub(r'\1', str(v).strip())
    if s.lower() in ('true', 'false'):
        return s.lower()
    try:
        j = json.loads(s)
        if isinstance(j, (dict, list)):
            return json.dumps(j, sort_keys=True, separators=(',', ':'))
    except ValueError:
        pass
    return s


def same(a, b):
    a, b = norm(a), norm(b)
    if a == b or {a, b} in ({'true', '1'}, {'false', '0'}):
        return True
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-6, abs_tol=1e-9)
    except ValueError:
        return False


def match(rows, expect):
    if expect is None:
        return True
    if len(rows) != len(expect):
        return False
    return all(len(r) >= len(e) and all(same(x, y) for x, y in zip(r, e)) for r, e in zip(rows, expect))


def run_block(sess, stmts, prefix):
    ok, msg, rows = True, '', []
    for s in stmts:
        s = re.sub(r'\bsf_compat\b', DB, s).replace('{p}', prefix).replace('{tenant}', TENANT)
        ok, msg, rows = sess.run(s)
        if not ok:
            return False, f'{s[:160]} => {msg[:400]}', rows
    return ok, msg, rows


def as_list(x):
    return [x] if isinstance(x, str) else list(x or [])


def run_case(dsn, c):
    name = re.sub(r'[^a-z0-9]+', '_', c['id'].lower())
    name += '_' + DB.split('_')[-1]
    res = {k: c.get(k) for k in ('id', 'area', 'group', 'feature', 'note', 'weight')}
    res.update(sf_sql=as_list(c.get('sf')), db_sql=as_list(c.get('db')), expect=c.get('expect'))
    for form in ('sf', 'db'):
        sql = res[form + '_sql']
        if form == 'db' and not sql:
            break
        # A new session alone does not isolate persistent objects such as shares.
        prefix = ('c_' if form == 'sf' else 'rw_') + name
        try:
            with session(dsn) as sess:
                ok, msg, _ = run_block(sess, as_list(c.get('setup')), prefix)
                if not ok:
                    res.update(status='error', setup_phase=form)
                    res[form + '_error'] = 'setup failed: ' + msg
                    return res
                ok, msg, rows = run_block(sess, sql, prefix)
            res[form + '_rows'] = rows[:5]
            if form == 'sf' and c.get('expect_error'):
                ok, msg, rows = not ok, 'statement succeeded, Snowflake raises an error', []
            expect = c.get('db_expect', c.get('expect')) if form == 'db' else c.get('expect')
            if ok and match(rows, expect):
                res['status'] = 'native' if form == 'sf' else 'rewrite'
                return res
            res[form + '_error'] = msg if not ok else f'result differs: got {rows[:3]}, expected {expect}'
        finally:
            cleanup_case(dsn, prefix, as_list(c.get('cleanup')), res)
    res['status'] = 'unsupported'
    return res


def cleanup_case(dsn, prefix, statements, result):
    pending = dict.fromkeys(statements)
    for _ in range(2):
        if not pending:
            return
        try:
            with session(dsn) as cleanup:
                for stmt in list(pending):
                    ok, msg, _ = run_block(cleanup, [stmt], prefix)
                    if ok:
                        del pending[stmt]
                    else:
                        pending[stmt] = msg
        except (Exception, SystemExit) as exc:
            for stmt in pending:
                pending[stmt] = f'{stmt.replace("{p}", prefix)} => {connection.redact(exc, dsn)}'
    for msg in pending.values():
        result.setdefault('cleanup_errors', []).append(msg)
        print(f'[WARN cleanup] {prefix}: {msg[:240]}', file=sys.stderr)


def load_cases(areas):
    cases = []
    for a in areas:
        if a not in AREAS:
            raise SystemExit(f'unknown area: {a}')
        for c in importlib.import_module(f'cases.{a}').CASES:
            c.setdefault('area', a)
            cases.append(c)
    ids = [c['id'] for c in cases]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f'duplicate case ids: {sorted(dup)}')
    return cases


@contextmanager
def benchmark(dsn):
    """Drop only a database created successfully by this invocation."""
    global DB
    if DB is not None:
        raise RuntimeError('A benchmark is already running')
    name = 'sf_compat_' + uuid.uuid4().hex[:12]
    with session(dsn, admin=True) as admin:
        ok, msg, _ = admin.run('CREATE DATABASE ' + name)
        if not ok:
            raise SystemExit(f'Cannot create test database {name}: {msg}')
        DB = name
        try:
            print('Test database:', name, flush=True)
            yield prepare(dsn)
        finally:
            DB = None
            ok, msg, _ = admin.run('DROP DATABASE IF EXISTS ' + name)
            if not ok:
                try:
                    with session(dsn, admin=True) as fresh:
                        ok, msg, _ = fresh.run('DROP DATABASE IF EXISTS ' + name)
                except (Exception, SystemExit) as exc:
                    msg = connection.redact(exc, dsn)
            if ok:
                print('[CLEANUP] Dropped test database:', name, flush=True)
            else:
                print(f'[WARN cleanup] Check test database {name}: {msg}', file=sys.stderr)


def prepare(dsn):
    global TENANT, DEFAULT_OVERRIDES
    started = dt.datetime.now(dt.timezone.utc)
    with session(dsn, admin=True) as admin:
        ok, msg, rows = admin.run('SELECT version()')
        if not ok or not rows:
            raise SystemExit(f'cannot query Databend: {msg}')
        version = rows[0][0]
        print('version:', version, flush=True)
        ok, _, rows = admin.run("SELECT name, value, default FROM system.settings WHERE level = 'GLOBAL' AND value <> default")
        DEFAULT_OVERRIDES = {r[0]: r[2] for r in rows} if ok else {}
        ok, _, rows = admin.run('SELECT CURRENT_TENANT_ID()')
        TENANT = rows[0][0] if ok and rows else ''
        ok, msg, _ = run_block(admin, fixtures.SETUP, 'fx')
        if not ok:
            raise SystemExit(f'fixture setup failed: {msg}')
    url = urlsplit(dsn)
    match = re.search(r'\bv?(\d+\.\d+\.\d+)', version, re.I)
    release = 'v' + match.group(1) if match else 'unknown'
    warehouse = parse_qs(url.query).get('warehouse', ['default'])[0]
    identity = json.dumps([url.hostname, url.port, TENANT, warehouse]).encode()
    return dict(version=version, test_database=DB, target=url.hostname, warehouse=warehouse,
                environment_id=hashlib.sha256(identity).hexdigest(),
                default_overrides=DEFAULT_OVERRIDES, run_at=started.strftime('%Y-%m-%d %H:%M:%S UTC'),
                run_id=f'{release}-{started:%Y%m%d-%H%M%S}')


def options(output):
    ap = argparse.ArgumentParser()
    connection.add_options(ap)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--out', default=os.path.join(HERE, output))
    return ap


def format_result(result):
    status = result['status']
    label = {
        'native': 'PASS native',
        'rewrite': 'PASS rewritten',
        'unsupported': 'FAIL unsupported',
        'error': 'ERROR setup failed',
    }[status]
    line = f"[{label}] {result['id']}"
    if status in ('native', 'rewrite'):
        return line
    reason = result.get('db_error') or result.get('sf_error', '')
    # run_block prefixes errors with the SQL, which can contain credentials.
    if not reason.startswith('result differs:'):
        reason = reason.rpartition(' => ')[-1]
    reason = ' '.join(reason.split())
    if result.get('db_error'):
        reason = ('Rewrite setup failed: ' if status == 'error' else 'Rewrite failed: ') + reason
    return line + (f' -- {reason[:160]}' if reason else '')


def main():
    ap = options('results.json')
    ap.add_argument('--only', help='comma-separated areas')
    ap.add_argument('--ids', help='comma-separated case ids')
    args = ap.parse_args()
    dsn = connection.resolve(ap, args)
    cases = load_cases(args.only.split(',') if args.only else AREAS)
    if args.ids:
        want = set(args.ids.split(','))
        cases = [c for c in cases if c['id'] in want]
    if not cases or args.workers < 1:
        ap.error('select at least one case and use a positive worker count')
    with benchmark(dsn) as data:
        run_selected(ap, args, dsn, cases, data)


def run_selected(ap, args, dsn, cases, data):
    old = {}
    if (args.ids or args.only) and os.path.exists(args.out):
        with open(args.out) as f:
            prev = json.load(f)
        if any(prev.get(k) != data[k] for k in ('target', 'version', 'warehouse')):
            ap.error('different target/version/warehouse: choose another --out file')
        old = {r['id']: r for r in prev['results']}
    execute(dsn, data, cases, args.workers, args.out, old)


def execute(dsn, data, cases, workers, output, old):
    by = {}
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        def record(r):
            old[r['id']] = r
            by[r['status']] = by.get(r['status'], 0) + 1
            print(format_result(r), flush=True)

        futures = [ex.submit(run_case, dsn, c) for c in cases if c['area'] != 'share']
        for f in cf.as_completed(futures):
            record(f.result())
        # Grants on different shares still update metadata on the same database.
        for c in cases:
            if c['area'] == 'share':
                record(run_case(dsn, c))
    data['results'] = [old[c['id']] for c in load_cases(AREAS) if c['id'] in old]
    with open(output, 'w') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print('summary:', by, '->', output)


if __name__ == '__main__':
    main()
