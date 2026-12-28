#!/usr/bin/env python3
"""Verify Databend-only capabilities with the same DSN as the main suite."""
import concurrent.futures as cf
import json

import connection
import extras
import run_cases as rc


def main():
    ap = rc.options('extras-results.json')
    args = ap.parse_args()
    dsn = connection.resolve(ap, args)
    if args.workers < 1:
        ap.error('use a positive worker count')
    with rc.benchmark(dsn) as data:
        execute(args, dsn, data)


def execute(args, dsn, data):
    out = []
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        results = ex.map(lambda c: rc.run_case(dsn, c), extras.EXTRAS)
        for c, r in zip(extras.EXTRAS, results):
            passed = r['status'] == 'native'
            error = r.get('sf_error', '')[:400]
            out.append(dict(id=r['id'], area=c['area'], title=c['feature'], passed=passed,
                            show=c['show'], snowflake=c['snowflake'], error=error,
                            cleanup_errors=r.get('cleanup_errors', [])))
            print(f"[{'ok' if passed else 'FAIL'}] {r['id']}" + ('' if passed else f'  {error[:200]}'))
    data['results'] = out
    with open(args.out, 'w') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
