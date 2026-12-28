#!/usr/bin/env python3
"""Compare two results.json files by case ID.

Prints per-area counts side by side, then the cases whose status changed. A change on the newer
side is classified as:
  fixed       Snowflake SQL now runs unchanged (non-native -> native)
  improved    unsupported -> rewrite
  regressed   native -> non-native, or rewrite -> unsupported
  gated       the newer side failed because of the deployment (license, Cloud-only, disabled config),
              not because of SQL support; excluded from fixed / regressed
Writes compare.md next to this script.
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ['types', 'select', 'dml', 'ddl', 'stage', 'copy', 'task', 'merge', 'share', 'vector_bitmap', 'functions']
RANK = {'native': 2, 'rewrite': 1, 'unsupported': 0, 'error': 0}
GATE = re.compile(r'license|enterprise|only available in databend cloud|cloud control|not enabled in config|'
                  r'not yet implemented|task.*(not supported|unsupported)|requires .*edition|'
                  r'warehouse \S+ not exists', re.I)


def load(p):
    d = json.load(open(p))
    return d, {r['id']: r for r in d['results']}


def err(r):
    return ' '.join(((r.get('sf_error') or '') + ' ' + (r.get('db_error') or '')).split())


def short(m, n=160):
    m = ' '.join((m or '').split())
    i = m.find('=> ')
    m = m[i + 3:] if i >= 0 else m
    m = re.sub(r'APIError: QueryFailed: ', '', m)
    m = re.sub(r'error: --> SQL:\d+:\d+ \| \d+ \| ', '', m)
    return m[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--old', required=True)
    ap.add_argument('--new', required=True)
    ap.add_argument('--out', default=os.path.join(HERE, 'compare.md'))
    a = ap.parse_args()
    od, o = load(a.old)
    nd, n = load(a.new)
    def label(data):
        match = re.search(r'v\d+\.\d+\.\d+[^\s(]*', data['version'])
        return data.get('run_id') or (match.group(0) if match else data['version'])
    vo, vn = label(od), label(nd)
    out = [f'# Compatibility comparison: {vo} ({od["target"]}) to {vn} ({nd["target"]})\n']
    out.append(f'| Area | Shared checks | Native in {vo} | Native in {vn} | Fixed | Regressions | Environment limits |')
    out.append('| --- | ---: | ---: | ---: | ---: | ---: | ---: |')
    changes = {'fixed': [], 'improved': [], 'regressed': [], 'gated': []}
    for area in ORDER:
        ids = [i for i, r in o.items() if r['area'] == area and i in n]
        c = {k: 0 for k in changes}
        for i in ids:
            so, sn = o[i]['status'], n[i]['status']
            if so == sn:
                continue
            if RANK[sn] < RANK[so] and GATE.search(err(n[i])):
                kind = 'gated'
            elif sn == 'native':
                kind = 'fixed'
            elif RANK[sn] > RANK[so]:
                kind = 'improved'
            else:
                kind = 'regressed'
            c[kind] += 1
            changes[kind].append((area, o[i], n[i]))
        no = sum(o[i]['status'] == 'native' for i in ids)
        nn = sum(n[i]['status'] == 'native' for i in ids)
        out.append(f'| {area} | {len(ids)} | {no} | {nn} | {c["fixed"]} | {c["regressed"]} | {c["gated"]} |')
    titles = {'fixed': 'Now native', 'improved': 'Now passes with a rewrite',
              'regressed': 'Possible regressions', 'gated': 'Possible license or environment restrictions'}
    for kind, title in titles.items():
        items = changes[kind]
        out.append(f'\n## {title}: {len(items)}\n')
        if not items:
            continue
        out.append(f'| Case | Area | {vo} | {vn} | Diagnostic for {vn} |')
        out.append('| --- | --- | --- | --- | --- |')
        for area, ro, rn in items:
            msg = short(err(rn)) if rn['status'] != 'native' else ''
            out.append(f"| `{ro['id']}` | {area} | {ro['status']} | {rn['status']} | {msg.replace('|', '/')} |")
    text = '\n'.join(out) + '\n'
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(text)
    print(text)


if __name__ == '__main__':
    main()
