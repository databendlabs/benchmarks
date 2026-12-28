"""Local status snapshots; never copy SQL, row samples, DSNs or diagnostics."""
import json
import os
import re
import sys
import tempfile
from itertools import count
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'baselines'
NAME = re.compile(r'(?:v\d+\.\d+\.\d+|unknown)-(\d{8}-\d{6})(?:-(\d+))?')


def save(data, extras):
    run = data['run_id']
    if not NAME.fullmatch(run):
        raise ValueError('Invalid run ID')
    snapshot = {k: data[k] for k in ('version', 'run_at', 'run_id', 'environment_id')}
    snapshot['target'] = 'environment-' + data['environment_id'][:12]
    snapshot['results'] = [{k: r[k] for k in ('id', 'area', 'status')} for r in data['results']]
    snapshot['extras'] = [{'id': r['id'], 'passed': r['passed']} for r in extras['results']]
    ROOT.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=ROOT) as tmp:
        json.dump(snapshot, tmp, indent=1)
        tmp.flush()
        # Publish a complete file without replacing a concurrent run's snapshot.
        for n in count(1):
            dest = ROOT / (run + (f'-{n}' if n > 1 else '') + '.json')
            try:
                os.link(tmp.name, dest)
                return dest
            except FileExistsError:
                continue


def previous(data):
    match = NAME.fullmatch(data.get('run_id', ''))
    if not match or not data.get('environment_id'):
        return []
    candidates = []
    for path in ROOT.glob('*.json'):
        m = NAME.fullmatch(path.stem)
        if m and m[1] < match[1]:
            candidates.append((m[1], int(m[2] or 1), path))
    for _, _, path in sorted(candidates, reverse=True):
        try:
            snap = json.loads(path.read_text(encoding='utf-8'))
            if snap['environment_id'] != data['environment_id']:
                continue
            rows = {r['id']: r for r in snap['results']}
            if rows:
                return [('Previous run ' + path.stem, rows)]
        except (OSError, ValueError, KeyError, TypeError):
            print(f'[WARN] Skipping invalid baseline: {path.name}', file=sys.stderr)
    return []
