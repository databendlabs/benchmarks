"""Offline English reports. Keep the raw benchmark data unchanged."""
import csv
import json
import re
from collections import Counter
from html import escape
from pathlib import Path

AREAS = dict(types='Data types', select='Queries', dml='DML', ddl='DDL', stage='Stages',
             copy='COPY INTO', task='Tasks', merge='MERGE INTO', share='Data sharing',
             vector_bitmap='Vectors and bitmaps', functions='Functions')
STATUS = dict(native='Native', rewrite='Pass with rewrite', unsupported='Not supported', error='Setup error')
GROUPS = {
    '半结构化':'Semi-structured', '字符串':'Strings', '布尔':'Boolean', '数值':'Numeric', '日期时间':'Date and time',
    '空间':'Spatial', '其他':'Other', '半结构化查询':'Semi-structured queries', '基础':'Basics', '子查询与 CTE':'Subqueries and CTEs',
    '时间旅行':'Time travel', '星号扩展':'Wildcard modifiers', '窗口':'Window functions', '聚合与分组':'Aggregation and grouping',
    '表达式':'Expressions', '集合运算':'Set operations', '事务':'Transactions', 'UDF 与存储过程':'UDFs and stored procedures',
    '修改表':'ALTER TABLE', '元数据':'Metadata', '删除与恢复':'Drop and restore', '序列':'Sequences', '建表':'CREATE TABLE',
    '数据库与 Schema':'Databases and schemas', '视图':'Views', '修改与删除':'Alter and drop', '内部 Stage':'Internal stages',
    '外部 Stage':'External stages', '文件 URL':'File URLs', '文件操作':'File operations', '权限':'Privileges',
    '查询 Stage 文件':'Query staged files', 'CSV 加载':'Load CSV', '历史与 Pipe':'History and pipes', '导出':'Unload',
    '文件格式':'File formats', '文件选择':'File selection', '转换加载':'Load with transformations', '错误处理':'Error handling',
    'DAG 与条件':'DAGs and conditions', '修改与运行':'Alter and execute', '创建':'Creation', '查看与历史':'Inspection and history',
    '基本':'Basics', '条件与多子句':'Conditions and multiple clauses', '源表形式':'Source relations', '语义与扩展':'Semantics and extensions',
    '创建与管理':'Creation and management', '授权对象':'Object grants', '消费者':'Consumers', '消费者账号':'Consumer accounts',
    '向量':'Vectors', '上下文':'Context', '条件':'Conditional', '聚合':'Aggregation', '转换':'Conversion',
}
EXTRAS = dict(unsigned='Unsigned integers', decimal76='DECIMAL with 76 digits of precision', interval_col='INTERVAL columns',
              snapshot_query='Query a snapshot by ID', flashback='Restore a table to a snapshot', replace_into='Upsert with REPLACE INTO',
              inverted_index='Full-text inverted indexes', ngram_index='N-gram indexes', vector_index='Vector indexes',
              https_file='Query a remote HTTPS file', task_seconds='Schedule tasks in seconds', agg_if='Conditional aggregates',
              agg_state='Merge partial aggregate states', bitmap_retention='Measure retention with bitmap intersections')


GUIDANCE = {
    'types': 'Check numeric ranges and precision. Test timestamp casts around midnight with the session time zone used by your application.',
    'select': 'Check column aliases and ordering when replacing wildcard modifiers or pagination syntax.',
    'dml': 'Compare affected rows for UPDATE and DELETE, then verify transaction boundaries.',
    'ddl': 'Review object names, constraints and retention settings before applying rewritten DDL.',
    'stage': 'Validate storage credentials and permissions separately. Creating a stage does not verify file access.',
    'copy': 'Load representative files and compare rejected rows, null values and date parsing.',
    'task': 'Verify warehouse availability, schedules and parent–child dependencies before enabling tasks.',
    'merge': 'Check column mapping and duplicate source keys before running a merge against production data.',
    'share': 'Verify grants with a consumer account. Resolve fixture or permission errors before evaluating SQL support.',
    'vector_bitmap': 'Check vector dimensions, distance ordering and bitmap membership against known results.',
    'functions': 'Compare argument order, indexing, NULL handling and return types for renamed functions.',
}
HINTS = {
    'type.int_range': 'Check the required integer range before choosing a replacement type.',
    'type.decfloat': 'A fixed-scale decimal is an approximation. Test rounding and overflow.',
    'type.object_typed': 'Map named fields to a typed tuple and check nested access.',
    'sel.three_part': 'Map catalog, database and schema names explicitly; the namespace levels differ.',
    'sel.rename': 'Use an explicit column list and aliases instead of a wildcard rename.',
    'sel.replace': 'List the projected columns and replacement expressions explicitly.',
    'stage.directory': 'The rewrite creates a stage without a directory table. Use LIST or LIST_STAGE() to inspect files.',
    'merge.all_by_name': 'Check the source and target column mapping, including columns added later.',
    'fn.collate': 'Test case handling and locale-specific comparisons before substituting LOWER or ILIKE.',
}


def english(text, fallback):
    return fallback if not text or re.search('[一-鿿]', text) else text


def sql(statements):
    return '; '.join(statements or []).replace('{p}', 't').replace('{tenant}', '<tenant>')


def fields(r):
    key = r['id']
    group = r.get('group')
    name = english(r.get('feature'), key.split('.')[-1].replace('_', ' ').capitalize())
    note = english(r.get('note'), '')
    if r['status'] == 'rewrite':
        note = HINTS.get(key, note)
        if key.startswith('type.tz_sh_'):
            note = 'Check whether the cast preserves the local wall time or converts the instant to Asia/Shanghai.'
        if not note:
            note = 'Rewrite matched the expected result.' if r.get('expect') is not None else 'Rewrite executed; no result comparison.'
    elif r['status'] in ('unsupported', 'error'):
        msg = r.get('db_error') or r.get('sf_error') or ''
        note = english(' '.join(msg.partition(' => ')[-1].split())[:240], 'See results.json for diagnostics.')
    return [key, AREAS[r['area']], GROUPS.get(group, english(group, 'Other')), name, STATUS[r['status']],
            sql(r['sf_sql']), sql(r.get('db_sql')), note]


def summary(rows):
    counts = Counter(r['status'] for r in rows)
    n = len(rows)
    native, rewrite = counts['native'], counts['rewrite']
    rates = [f'{v/n:.2%}' if n else 'N/A' for v in (native, native + rewrite)]
    return [str(n), str(native), str(rewrite), str(counts['unsupported']), str(counts['error']), *rates]


def markdown(headers, rows):
    def line(row):
        return '| ' + ' | '.join(escape(v, quote=False).replace('|', r'\|').replace('\n', '<br>') for v in row) + ' |'
    return '\n'.join([line(headers), line(['---'] * len(headers)), *map(line, rows)])


def findings(data, history):
    current = {r['id']: r for r in data['results']}
    counts = Counter(r['status'] for r in current.values())
    passed = counts['native'] + counts['rewrite']
    lines = [f"{passed} of {len(current)} checks passed: {counts['native']} unchanged and {counts['rewrite']} after a rewrite. "
             f"{counts['unsupported']} did not pass. {counts['error']} could not complete setup."]
    errors = Counter(AREAS[r['area']] for r in current.values() if r['status'] == 'error')
    if errors:
        lines.append('Retest setup failures before drawing conclusions about SQL support: ' +
                     ', '.join(f'{k} ({n})' for k, n in errors.most_common()) + '.')
    version = re.search(r'v\d+\.\d+\.\d+', data['version'])
    for label, old in history:
        if not label.startswith('Previous run ') and (not version or label != 'Cloud ' + version.group()):
            continue
        common = current.keys() & old.keys()
        valid = [i for i in common if 'error' not in (current[i]['status'], old[i]['status'])]
        if not valid:
            continue
        def score(records, ids):
            n = sum(records[i]['status'] in ('native', 'rewrite') for i in ids)
            return f'{n}/{len(ids)} ({n/len(ids):.2%})'
        lines.append(f'{label} baseline: {score(old, old)}. This run: {score(current, current)}. '
                     f'{len(current)-len(common)} new checks, {len(old)-len(common)} removed. '
                     f'Excluding {len(common)-len(valid)} shared checks with setup errors in either run, '
                     f'the same {len(valid)} checks passed at {score(old, valid)} before and {score(current, valid)} now.')
        break
    return lines


def analyze(by):
    chapters = []
    for area, rows in by.items():
        if not rows:
            continue
        groups = {}
        for row in rows:
            group = row.get('group')
            groups.setdefault(GROUPS.get(group, english(group, 'Other')), []).append(row)
        stats = [[label, *summary(items)] for label, items in groups.items()]
        counts = Counter(r['status'] for r in rows)
        text = (f"{counts['native']} of {len(rows)} checks passed unchanged. "
                f"{counts['rewrite']} passed with a rewrite, {counts['unsupported']} did not pass, "
                f"and {counts['error']} had setup errors.")
        if counts['rewrite']:
            top = max(stats, key=lambda s: int(s[3]))
            text += f' {top[0]} accounted for {top[3]} of the rewrites.'
        chapters.append(dict(id=area, name=AREAS[area], text=text, guidance=GUIDANCE[area], groups=stats,
                             totals=summary(rows), counts=counts))
    ranked = sorted(chapters, key=lambda c: c['counts']['native'] / int(c['totals'][0]), reverse=True)
    strengths = [f"{c['name']}: {c['totals'][1]} of {c['totals'][0]} checks passed unchanged ({c['totals'][-2]})."
                 for c in ranked[:3] if c['counts']['native']]
    priorities = sorted(chapters, key=lambda c: sum(c['counts'].values()) - c['counts']['native'], reverse=True)
    risks = [f"{c['name']}: {c['guidance']}" for c in priorities[:3] if int(c['totals'][0]) != c['counts']['native']]
    return chapters, strengths, risks


def write(data, by, extras, root, suffix, css, history):
    root = Path(root)
    rows = data['results']
    records = [fields(r) for r in rows]
    with (root / f'features{suffix}.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'area', 'group', 'feature', 'status', 'snowflake_sql', 'databend_sql', 'note'])
        writer.writerows(records)
    title = 'Snowflake SQL Compatibility Report'
    meta = f"Databend {data['short_version']} · Warehouse: {data['warehouse']} · {data['run_at']}"
    method = ('Native checks pass without changes. The migration rate includes checks that pass after a rewrite. '
              'Both rates include setup errors in the denominator. Checks without expected rows test execution only; '
              'a successful rewrite does not guarantee identical semantics. SQL examples omit case setup and cleanup.')
    headers = ['Area', 'Checks', 'Native', 'Rewritten', 'Unsupported', 'Errors', 'Native rate', 'Migration rate']
    totals = summary(rows)
    overview = [[AREAS[a], *summary(rs)] for a, rs in by.items() if rs] + [['Total', *totals]]
    notes = findings(data, history)
    chapters, strengths, risks = analyze(by)
    md = [f'# {title}', meta, '## Executive Summary', notes[0], markdown(headers, overview)]
    for heading, points in [('Key Strengths', strengths), ('Migration Considerations', risks)]:
        if points:
            md += [f'### {heading}', '\n'.join('- ' + p for p in points)]
    md.extend(notes[1:])
    internal = ['# Compatibility review', *md[1:]]
    if history:
        labels = [label.replace('自托管', 'Self-hosted') for label, _ in history]
        comparison = [[AREAS[a], *[str(sum(old.get(r['id'], {}).get('status') == 'native' for r in rs))
                                   for _, old in history], summary(rs)[1]] for a, rs in by.items() if rs]
        internal += ['## Native checks by version (current case IDs)', markdown(['Area', *labels, 'Current'], comparison)]
    internal += ['## Checks requiring review', markdown(['Case', 'Status', 'Note', 'Databend SQL'],
                 [[v[0], v[4], v[7], v[6]] for v in records if v[4] != STATUS['native']])]
    extra_items = []
    cols = ['Case', 'Feature', 'Status', 'Snowflake SQL', 'Databend SQL', 'Note']
    for index, chapter in enumerate(chapters, 1):
        items = [[v[0], v[2] + ': ' + v[3], *v[4:]] for v in records if v[1] == chapter['name']]
        md += [f"## {index:02}. {chapter['name']}", chapter['text'], chapter['guidance'],
               markdown(['Group', *headers[1:]], chapter['groups']), markdown(cols, items)]

    if Path(extras).is_file():
        extra_rows = json.loads(Path(extras).read_text(encoding='utf-8'))['results']
        items = [[EXTRAS.get(r['id'].split('.')[-1], r['id']), 'Pass' if r['passed'] else 'Fail',
                  re.sub(r' *--[^\n]*', '', r['show'])] for r in extra_rows]
        cols = ['Databend capability', 'Result', 'Example SQL']
        heading = 'Additional capabilities (excluded from rates)'
        md += ['## ' + heading, markdown(cols, items)]
        extra_items = items
    appendix = ('Counts refer to benchmark cases, not SQL reference entries. Only Databend is queried. '
                'Native includes expected errors. A setup error means the check could not be completed. '
                'Historical comparisons use shared case IDs and may reflect different environments or case definitions.')
    md += ['## Testing Methodology', method, '## Appendix', appendix, 'Build: `' + data['version'] + '`']
    payload = dict(meta=meta, notes=notes, method=method, overview=overview, records=records,
                   chapters=chapters, strengths=strengths, risks=risks, appendix=appendix, version=data['version'],
                   statuses=list(STATUS.values()), extras=extra_items)
    template = Path(__file__).with_name('report_en.html').read_text(encoding='utf-8')
    html = [template.replace('/*BASE*/', css).replace('/*DATA*/', json.dumps(payload).replace('<', r'\u003c'))]
    for filename, parts in [('compat-report.html', html), ('compat-report.md', md), ('internal-report.md', internal)]:
        base, ext = filename.split('.')
        (root / f'{base}{suffix}.{ext}').write_text('\n\n'.join(parts) + '\n', encoding='utf-8')
