#!/usr/bin/env python3
"""Build the reports from cloud/results.json (or --results FILE; --suffix -980 names outputs compat-report-980.md etc.).

Outputs (in the parent directory):
  compat-report.md / compat-report.html  customer-facing, short; HTML has a filterable detail table
  internal-report.md                     internal: fix backlog, silent differences, version comparison, findings
  features.csv                           every check item
"""
import csv
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import backlog  # noqa: E402
import highlights  # noqa: E402

AREA_TITLE = {
    'types': '数据类型', 'select': 'SELECT 查询', 'dml': 'DML', 'ddl': 'DDL', 'stage': 'Stage', 'copy': 'COPY INTO',
    'task': 'TASK', 'merge': 'MERGE INTO', 'share': '数据共享', 'vector_bitmap': '向量与 Bitmap', 'functions': '常用函数',
}
ORDER = list(AREA_TITLE)
STATUS = {'native': '原样兼容', 'rewrite': '需改写', 'unsupported': '不支持', 'error': '测试错误'}
VERSIONS = [('Cloud v1.2.952', 'results-cloud-952.json'), ('Cloud v1.2.978', 'results-cloud-978-default.json'),
            ('Cloud v1.2.980', 'results-cloud-980.json'), ('自托管 v1.2.979', 'results-local.json')]
RESULTS = os.path.join(HERE, 'results.json')
EXTRAS = os.path.join(HERE, 'extras-results.json')
SUFFIX = ''


def pct(a, b):
    return f'{100.0 * a / b:.0f}%' if b else '-'


def counts(rows):
    c = {k: 0 for k in STATUS}
    for r in rows:
        c[r['status']] += 1
    return len(rows), c['native'], c['rewrite'], c['unsupported'] + c['error']


def sql_of(r, key):
    out = '; '.join(r.get(key) or []).replace('{p}', 't').replace('{tenant}', '<tenant>')
    return out.replace('sf_compat.', 'db.').replace('sf_compat', 'db')


def short_err(m, n=200):
    m = ' '.join((m or '').split())
    i = m.find('=> ')
    m = m[i + 3:] if i >= 0 else m
    m = re.sub(r'APIError: QueryFailed: |\[v\d+\.\d+\.\d+\]', '', m)
    m = re.sub(r'error: --> SQL:\d+:\d+ \| \d+ \| ', '', m)
    m = re.sub(r'expecting `[^.]*?(\.\.\.|$)', 'expecting ...', m)
    return m.strip()[:n]


def note_of(r):
    # Errors are kept only for unsupported items; a working rewrite needs no error text.
    if r['status'] in ('native', 'rewrite'):
        return r.get('note') or ''
    msg = r.get('note') or short_err(r.get('db_error') or r.get('sf_error'))
    return re.sub(r'\bc_[a-z0-9_]+?_(t|db|st|ext|log|child|root2|tmp|x|v)\b', r't_\1', msg).replace('sf_compat', 'db')


def rewrite_sql(r):
    # The Databend statements that differ from the Snowflake form (setup and result checks are shared).
    sf = set(r.get('sf_sql') or [])
    diff = [x for x in (r.get('db_sql') or []) if x not in sf]
    out = '; '.join(diff or r.get('db_sql') or []).replace('{p}', 't').replace('{tenant}', '<tenant>')
    return out.replace('sf_compat.', 'db.').replace('sf_compat', 'db')


def customer_note(r):
    """Plain-language note for the customer report; raw server errors stay in the internal report and CSV."""
    if r.get('note'):
        return r['note']
    if r['status'] == 'native':
        return ''
    m = r.get('db_error') or r.get('sf_error') or ''
    if r['status'] == 'rewrite':
        if re.search(r'result differs', r.get('sf_error') or ''):
            return 'Snowflake 写法可执行但结果不同，使用上面的 Databend 写法'
        return 'Snowflake 写法不可用，使用上面的 Databend 写法'
    if '[1005]' in m:
        return '暂不支持此语法'
    if '[1008]' in m or 'no function matches the given name' in m:
        return '暂不提供此函数'
    if 'not enabled in config' in m:
        return '当前测试环境未开启'
    return '暂不支持'


def load_extras():
    p = EXTRAS
    if not os.path.exists(p):
        return None, []
    d = json.load(open(p))
    m = re.search(r'v\d+\.\d+\.\d+[^\s(]*', d['version'])
    groups = []
    for r in d['results']:
        if not r['passed']:
            continue
        if not groups or groups[-1][0] != r['area']:
            groups.append((r['area'], []))
        groups[-1][1].append(r)
    return (m.group(0) if m else d['version']), groups


def load():
    data = json.load(open(RESULTS))
    m = re.search(r'v\d+\.\d+\.\d+[^\s(]*', data['version'])
    data['short_version'] = data.get('run_id') or (m.group(0) if m else data['version'])
    by = {a: [r for r in data['results'] if r['area'] == a] for a in ORDER}
    return data, by
def write_csv(data, suffix=''):
    with open(os.path.join(ROOT, f'features{suffix}.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'area', 'group', 'feature', 'status', 'snowflake_sql', 'databend_sql', 'note'])
        for r in data['results']:
            w.writerow([r['id'], AREA_TITLE[r['area']], r.get('group') or '', r.get('feature') or '',
                        STATUS[r['status']], sql_of(r, 'sf_sql'),
                        sql_of(r, 'db_sql') if r['status'] == 'rewrite' else '', note_of(r)])


def summary_numbers(by):
    core = [r for a in ORDER[:-1] for r in by[a]]
    allr = [r for a in ORDER for r in by[a]]
    return counts(core), counts(by['functions']), counts(allr)


def cell(s):
    return (s or '').replace('|', '\\|').replace('\n', ' ')


# ---------------------------------------------------------------- customer markdown
def overall_points(by):
    (n, nat, rew, uns), fn, tot = summary_numbers(by)
    rates = sorted(((counts(by[a])[1] / max(counts(by[a])[0], 1), a) for a in ORDER), reverse=True)
    top = '、'.join(f'{AREA_TITLE[a]}（{pct(counts(by[a])[1], counts(by[a])[0])}）' for _, a in rates[:4])
    return [
        f'**{tot[0]} 个检查项中，{tot[1]} 项（{pct(tot[1], tot[0])}）的 Snowflake 写法在 Databend 上原样可用，'
        f'{tot[1] + tot[2]} 项（{pct(tot[1] + tot[2], tot[0])}）可以迁移，{tot[3]} 项（{pct(tot[3], tot[0])}）暂不支持。**',
        f'原样兼容率最高的领域：{top}。查询、DML、MERGE INTO 和数据加载这类业务 SQL 的改动最少。',
        f'需改写的 {tot[2]} 项大多是名称和写法不同（类型名、函数名、`ALTER COLUMN`、TASK 和 Stage 的参数写法），'
        '功能本身都有，适合用 SQL 转换脚本批量替换。',
        '暂不支持的项集中在少数特性上，如 `TIME` 类型、`MATCH_RECOGNIZE`、`PIPE`、共享视图，日常迁移中较少用到。',
        '迁移前重点检查两处不报错但结果不同的写法（`ARRAY_CONTAINS` 参数顺序、`METADATA$FILE_ROW_NUMBER` 起始值），'
        '以及标识符大小写和时区设置。',
    ]


def groups_of(rows):
    out = []
    for r in rows:
        if r['group'] not in out:
            out.append(r['group'])
    return out


def customer_md(data, by):
    tot = summary_numbers(by)[2]
    o = []
    w = o.append
    w('# Databend 与 Snowflake SQL 兼容度报告\n')
    w(f"测试环境：Databend（{data['short_version']}），warehouse `{data['warehouse']}`，测试时间 {data['run_at']}。"
      f"共 {tot[0]} 个检查项，全部在目标环境执行。\n")
    w('## 1. 结论\n')
    for x in overall_points(by):
        w(f'- {x}')
    w('\n| 领域 | 检查项 | 原样兼容 | 需改写 | 不支持 | 原样可跑率 | 可迁移率 |')
    w('| --- | ---: | ---: | ---: | ---: | ---: | ---: |')
    for a in ORDER:
        n_, a_, b_, c_ = counts(by[a])
        w(f'| {AREA_TITLE[a]} | {n_} | {a_} | {b_} | {c_} | {pct(a_, n_)} | {pct(a_ + b_, n_)} |')
    w(f'| **合计** | **{tot[0]}** | **{tot[1]}** | **{tot[2]}** | **{tot[3]}** | **{pct(tot[1], tot[0])}** | '
      f'**{pct(tot[1] + tot[2], tot[0])}** |\n')
    w('“原样兼容”指 Snowflake 写法在 Databend 上不改一个字执行成功，且结果与 Snowflake 语义一致；'
      '“需改写”指 Snowflake 写法失败或结果不同，但有经过验证的 Databend 写法；“不支持”指两者都不可用。\n')
    w('### 主要优势\n')
    for x in highlights.STRENGTHS:
        w(f'- {x}')
    w('\n### 迁移时最需要注意的差异\n')
    for x in highlights.CAUTIONS:
        w(f'- {x}')
    w('\n## 2. 测试方法\n')
    for x in highlights.METHOD:
        w(f'- {x}')
    w('')
    for i, a in enumerate(ORDER, start=3):
        rows = by[a]
        n_, a_, b_, c_ = counts(rows)
        w(f'## {i}. {AREA_TITLE[a]}\n')
        w(f'{n_} 项：原样兼容 {a_}，需改写 {b_}，不支持 {c_}。{highlights.AREA_NOTE[a]}\n')
        w('| 分组 | 检查项 | 原样兼容 | 需改写 | 不支持 |')
        w('| --- | ---: | ---: | ---: | ---: |')
        for g in groups_of(rows):
            gn, ga, gb, gc = counts([r for r in rows if r['group'] == g])
            w(f'| {g} | {gn} | {ga} | {gb} | {gc} |')
        w('')
        nat = [r for r in rows if r['status'] == 'native']
        if nat:
            w('**原样兼容：** ' + '、'.join(f"`{cell(r['feature'])}`" for r in nat) + '\n')
        rw = [r for r in rows if r['status'] == 'rewrite']
        if rw:
            w('**需改写：**\n')
            w('| 特性 | Snowflake 写法 | Databend 写法 | 说明 |')
            w('| --- | --- | --- | --- |')
            for r in rw:
                w(f"| {cell(r['feature'])} | `{cell(sql_of(r, 'sf_sql'))}` | `{cell(rewrite_sql(r))}` | "
                  f"{cell(r.get('note') or '')} |")
            w('')
        un = [r for r in rows if r['status'] in ('unsupported', 'error')]
        if un:
            w('**不支持：**\n')
            w('| 特性 | Snowflake 写法 | 说明 |')
            w('| --- | --- | --- |')
            for r in un:
                w(f"| {cell(r['feature'])} | `{cell(sql_of(r, 'sf_sql'))}` | {cell(customer_note(r))} |")
            w('')
    w(f'## {len(ORDER) + 3}. Databend 额外能力（不计入兼容度）\n')
    ev, groups = load_extras()
    w(f'以下能力在 Snowflake SQL 中没有直接对应，不计入上面的检查项。每一项都在 Databend {ev} 上实测通过。\n')
    for area, items in groups:
        w(f'**{area}**\n')
        for r in items:
            w(f"- **{r['title']}**：{r['snowflake']}。\n\n  ```sql\n  " + r['show'].replace('\n', '\n  ') + '\n  ```')
        w('')
    w(f'## {len(ORDER) + 4}. 附录：Snowflake SQL 参考全量对照\n')
    for x in highlights.APPENDIX:
        w(x + '\n')
    return '\n'.join(o)


# ---------------------------------------------------------------- internal markdown
def load_version_results():
    out = []
    for label, fname in VERSIONS:
        p = os.path.join(HERE, 'baselines', fname)
        if os.path.exists(p):
            out.append((label, {r['id']: r for r in json.load(open(p))['results']}))
    return out


def internal_md(data, by):
    res = {r['id']: r for r in data['results']}
    total = len(res)
    native = sum(r['status'] == 'native' for r in res.values())
    o = []
    w = o.append
    w('# Snowflake 兼容性：内部改进清单\n')
    w(f"基于 Databend {data['short_version']}（warehouse `{data['warehouse']}`，{data['run_at']}）的 {total} 项实测。"
      f"当前原样兼容 {native} 项（{pct(native, total)}）。对外版本见 `compat-report{SUFFIX}.md`。\n")
    vers = load_version_results()
    if vers:
        w('## 1. 版本对比\n')
        w('| 领域 | ' + ' | '.join(lbl for lbl, _ in vers) + ' |')
        w('| --- |' + ' ---: |' * len(vers))
        for a in ORDER:
            ids = [r['id'] for r in by[a]]
            w(f'| {AREA_TITLE[a]} | ' + ' | '.join(
                str(sum(1 for i in ids if i in v and v[i]['status'] == 'native')) for _, v in vers) + ' |')
        w('\n表中为原样兼容项数。自托管 v1.2.979 没有 Cloud warehouse，TASK 无法执行；数据共享需单线程运行，见第 6 节。')
        if len(vers) >= 2:
            first, last = vers[0][1], vers[-2][1] if vers[-1][0].startswith('自托管') else vers[-1][1]
            fixed = [i for i in res if i in first and i in last and first[i]['status'] != 'native'
                     and last[i]['status'] == 'native']
            if fixed:
                w(f'\n{vers[0][0]} 之后已修复：' + '、'.join(f"`{res[i]['feature']}`" for i in fixed) + '。')
        w('')
    w('## 2. 静默结果差异（优先修）\n')
    w('不报错但结果和 Snowflake 不同，迁移后很难发现。\n')
    for title, repro, detail in backlog.SILENT:
        w(f'- **{title}**\n  ```sql\n  {repro}\n  ```\n  {detail}')
    w('\n## 3. 快速支持清单\n')
    w('按顺序做，每组完成后的原样兼容率为累计值。项数是当前版本上仍未原样兼容的数量。\n')
    w('| 组 | 改动 | 剩余项 | 完成后原样兼容率 |')
    w('| --- | --- | ---: | ---: |')
    cum = native
    for name, how, ids in backlog.BACKLOG:
        ids = [i for i in ids.split() if i in res]
        left = [i for i in ids if res[i]['status'] != 'native']
        cum += len(left)
        w(f'| {name} | {how} | {len(left)} | {pct(cum, total)} |')
    w('')
    for name, how, ids in backlog.BACKLOG:
        left = [res[i] for i in ids.split() if i in res and res[i]['status'] != 'native']
        if left:
            w(f'**{name}**：' + '、'.join(f"`{r['feature']}`" for r in left) + '\n')
    w('## 4. 需要排期的较大改动\n')
    for x in backlog.LARGER:
        w(f'- {x}')
    w('\n## 5. 不支持的项\n')
    w('| 领域 | 特性 | 返回 / 说明 |')
    w('| --- | --- | --- |')
    for a in ORDER:
        for r in by[a]:
            if r['status'] in ('unsupported', 'error'):
                w(f"| {AREA_TITLE[a]} | {cell(r['feature'])} | {cell(note_of(r)[:160])} |")
    w('\n## 6. 测试中的其他发现\n')
    for x in backlog.FINDINGS:
        w(f'- {x}')
    w(f'\n逐项 SQL 和报错见 `features{SUFFIX}.csv`；复现方法见 `cloud/README.md`。\n')
    return '\n'.join(o)
# ---------------------------------------------------------------- customer html
CSS = """
:root{--ink:#17212b;--muted:#5b6673;--line:#e4e8ee;--nat:#1f8a5b;--rew:#d29a2a;--uns:#b05a52}
*{box-sizing:border-box}body{margin:0;background:#f6f7f9;color:var(--ink);
font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:0 24px 64px}
header{background:#0f1b26;color:#f2f6fa;padding:40px 0 30px;margin-bottom:22px}
h1{font-size:30px;margin:4px 0 6px}.meta{color:#93a4b5;font-size:13px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:22px}
.card{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:10px;padding:14px 16px}
.card .v{font-size:30px;font-weight:700}.card .l{font-size:13px;color:#a9bccd}
section{background:#fff;border:1px solid var(--line);border-radius:12px;padding:22px 26px;margin-bottom:16px}
h2{font-size:20px;margin:0 0 12px}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{text-align:left;padding:7px 9px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;color:#8a95a3}td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px;background:#eef1f5;padding:1px 5px;
border-radius:4px;word-break:break-word}
.bar{display:flex;height:10px;border-radius:5px;overflow:hidden;background:#eee;width:180px}
.bar span{height:100%}.b-n{background:var(--nat)}.b-r{background:var(--rew)}.b-u{background:var(--uns)}
.tag{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;font-weight:700;white-space:nowrap}
.t-native{color:#136c45;background:#e3f4eb}.t-rewrite{color:#8a5d07;background:#fbf0d9}
.t-unsupported,.t-error{color:#8f3d36;background:#f8e4e1}
ul{padding-left:20px;margin:0}li{margin:4px 0}.muted{color:var(--muted);font-size:13px}
.toc{display:flex;flex-wrap:wrap;gap:6px 14px;margin:0 0 16px;font-size:13.5px}.toc a{color:#1a6fb5;text-decoration:none}
.areahead{display:flex;align-items:center;gap:14px;margin-bottom:6px;font-size:14px}
table.items td:nth-child(4),table.items td:nth-child(5){width:32%}h3{font-size:16px;margin:18px 0 8px}pre{margin:0;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px;background:#eef1f5;padding:6px 8px;border-radius:6px;white-space:pre-wrap;word-break:break-word}table.extras td:first-child{width:24%}table.extras td:last-child{width:28%}details{margin-top:10px}th select.sf{font:inherit;font-size:12px;font-weight:700;color:#5b6673;padding:2px 4px;border:1px solid var(--line);border-radius:6px;background:#fff;cursor:pointer}summary{cursor:pointer;font-weight:600}.meta{margin-top:6px}h2{scroll-margin-top:12px}
.filters input,.filters select{font:inherit;padding:6px 9px;border:1px solid var(--line);border-radius:7px}
.filters input{flex:1;min-width:220px}#count{align-self:center}
#detail td:nth-child(1){white-space:nowrap}#detail td:nth-child(2){width:170px}#detail td:nth-child(4),#detail td:nth-child(5){width:36%}
"""




def e(s):
    return html.escape(s or '')


def md_inline(s):
    s = e(s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    return re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)


def bar(a, b, c, n):
    if not n:
        return ''
    return (f'<div class="bar"><span class="b-n" style="width:{100 * a / n:.1f}%"></span>'
            f'<span class="b-r" style="width:{100 * b / n:.1f}%"></span>'
            f'<span class="b-u" style="width:{100 * c / n:.1f}%"></span></div>')
def customer_html(data, by):
    tot = summary_numbers(by)[2]
    h = []
    w = h.append
    w('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1">'
      f'<title>Databend 与 Snowflake SQL 兼容度报告</title><style>{CSS}</style></head><body>')
    w('<header><div class="wrap"><div style="color:#7fb4e2;font-weight:700;letter-spacing:.1em;font-size:12px">'
      'SNOWFLAKE → DATABEND</div><h1>Databend 与 Snowflake SQL 兼容度报告</h1>'
      '<div class="meta">按迁移时实际会用到的 SQL 领域逐项实测：数据类型、SELECT、DML、DDL、Stage、COPY INTO、TASK、'
      'MERGE INTO、数据共享、向量与 Bitmap，再加常用函数。每一项都用 Snowflake 写法在 Databend 上执行，并核对结果。</div>'
      f'<div class="meta">Databend {e(data["short_version"])} · warehouse {e(data["warehouse"])} · '
      f'{e(data["run_at"])} · {tot[0]} 个检查项</div><div class="cards">'
      f'<div class="card"><div class="v">{pct(tot[1] + tot[2], tot[0])}</div><div class="l">可迁移（{tot[1] + tot[2]}/{tot[0]}）</div></div>'
      f'<div class="card"><div class="v">{pct(tot[1], tot[0])}</div><div class="l">原样兼容（{tot[1]}/{tot[0]}）</div></div>'
      f'<div class="card"><div class="v">{tot[3]}</div><div class="l">不支持</div></div>'
      '</div></div></header><div class="wrap">')
    w('<nav class="toc"><a href="#summary">结论</a>' + ''.join(f'<a href="#{a}">{AREA_TITLE[a]}</a>' for a in ORDER)
      + '<a href="#extras">额外能力</a><a href="#method">测试方法</a><a href="#appendix">附录</a></nav>')
    w('<section id="summary"><h2>结论</h2><ul>' + ''.join(f'<li>{md_inline(x)}</li>' for x in overall_points(by))
      + '</ul><p class="muted"><span class="tag t-native">原样兼容</span> Snowflake 写法直接可用且结果一致　'
      '<span class="tag t-rewrite">需改写</span> 有经过验证的 Databend 写法　'
      '<span class="tag t-unsupported">不支持</span> 无等价实现</p>'
      '<table><tr><th>领域</th><th class="n">检查项</th><th class="n">原样兼容</th><th class="n">需改写</th>'
      '<th class="n">不支持</th><th class="n">原样可跑率</th><th class="n">可迁移率</th><th>分布</th></tr>')
    for a in ORDER:
        n_, a_, b_, c_ = counts(by[a])
        w(f'<tr><td><a href="#{a}">{AREA_TITLE[a]}</a></td><td class="n">{n_}</td><td class="n">{a_}</td>'
          f'<td class="n">{b_}</td><td class="n">{c_}</td><td class="n">{pct(a_, n_)}</td>'
          f'<td class="n"><b>{pct(a_ + b_, n_)}</b></td><td>{bar(a_, b_, c_, n_)}</td></tr>')
    w(f'<tr><td><b>合计</b></td><td class="n"><b>{tot[0]}</b></td><td class="n"><b>{tot[1]}</b></td>'
      f'<td class="n"><b>{tot[2]}</b></td><td class="n"><b>{tot[3]}</b></td><td class="n"><b>{pct(tot[1], tot[0])}</b></td>'
      f'<td class="n"><b>{pct(tot[1] + tot[2], tot[0])}</b></td><td>{bar(tot[1], tot[2], tot[3], tot[0])}</td></tr></table>')
    w('<h3>主要优势</h3><ul>' + ''.join(f'<li>{md_inline(x)}</li>' for x in highlights.STRENGTHS) + '</ul>')
    w('<h3>迁移时最需要注意的差异</h3><ul>' + ''.join(f'<li>{md_inline(x)}</li>' for x in highlights.CAUTIONS)
      + '</ul></section>')
    for a in ORDER:
        rows = by[a]
        n_, a_, b_, c_ = counts(rows)
        w(f'<section id="{a}"><h2>{AREA_TITLE[a]}</h2><p>{n_} 项：原样兼容 {a_}，需改写 {b_}，不支持 {c_}。'
          f'原样可跑率 {pct(a_, n_)}，可迁移率 {pct(a_ + b_, n_)}。{e(highlights.AREA_NOTE[a])}</p>')
        w('<table><tr><th>分组</th><th class="n">检查项</th><th class="n">原样兼容</th><th class="n">需改写</th>'
          '<th class="n">不支持</th><th>分布</th></tr>')
        for g in groups_of(rows):
            gn, ga, gb, gc = counts([r for r in rows if r['group'] == g])
            w(f'<tr><td>{e(g)}</td><td class="n">{gn}</td><td class="n">{ga}</td><td class="n">{gb}</td>'
              f'<td class="n">{gc}</td><td>{bar(ga, gb, gc, gn)}</td></tr>')
        w('</table><details open><summary>逐项结果</summary>'
          f'<table class="items" id="items-{a}"><tr><th>分组</th><th>特性</th>'
          f'<th><select class="sf" data-for="items-{a}" title="按状态筛选"><option value="">状态：全部（{n_}）</option>'
          f'<option value="native">原样兼容（{a_}）</option><option value="rewrite">需改写（{b_}）</option>'
          f'<option value="unsupported">不支持（{c_}）</option></select></th>'
          '<th>Snowflake 写法</th><th>Databend 写法 / 说明</th></tr>')
        for r in rows:
            st = r['status']
            if st == 'rewrite':
                right = f'<code>{e(rewrite_sql(r))}</code>' + (f'<div class="muted">{e(r["note"])}</div>' if r.get('note') else '')
            elif st in ('unsupported', 'error'):
                right = f'<div class="muted">{e(customer_note(r))}</div>'
            else:
                right = f'<div class="muted">{e(r.get("note") or "")}</div>'
            ds = 'unsupported' if st == 'error' else st
            w(f'<tr data-status="{ds}"><td>{e(r["group"])}</td><td>{e(r["feature"])}</td>'
              f'<td><span class="tag t-{st}">{STATUS[st] if st != "error" else "不支持"}</span></td>'
              f'<td><code>{e(sql_of(r, "sf_sql"))}</code></td><td>{right}</td></tr>')
        w('</table></details></section>')
    ev, groups = load_extras()
    w('<section id="extras"><h2>Databend 额外能力（不计入兼容度）</h2><p class="muted">以下能力在 Snowflake SQL 中'
      f'没有直接对应，不计入上面的检查项。每一项都在 Databend {e(ev)} 上实测通过。</p>')
    for area, items in groups:
        w(f'<h3>{e(area)}</h3><table class="extras"><tr><th>能力</th><th>示例</th><th>Snowflake</th></tr>')
        for r in items:
            w(f"<tr><td><b>{e(r['title'])}</b></td><td><pre>{e(r['show'])}</pre></td><td class=\"muted\">{e(r['snowflake'])}</td></tr>")
        w('</table>')
    w('</section>')
    w('<section id="method"><h2>测试方法</h2><ul>' + ''.join(f'<li>{md_inline(x)}</li>' for x in highlights.METHOD)
      + '</ul></section>')
    w('<section id="appendix"><h2>附录：Snowflake SQL 参考全量对照</h2>'
      + ''.join(f'<p>{md_inline(x)}</p>' for x in highlights.APPENDIX) + '</section></div>'
      '<script>document.querySelectorAll("select.sf").forEach(function(sel){sel.addEventListener("change",function(){'
      'var v=sel.value;document.querySelectorAll("#"+sel.dataset.for+" tr[data-status]").forEach(function(tr){'
      'tr.style.display=(!v||tr.dataset.status===v)?"":"none";});});});</script></body></html>')
    return '\n'.join(h)


def main():
    import argparse
    global RESULTS, EXTRAS, SUFFIX, ROOT
    ap = argparse.ArgumentParser()
    ap.add_argument('--lang', choices=('en', 'zh'), default='en', help='report language (default: en)')
    ap.add_argument('--results', default=RESULTS, help='results file (default: cloud/results.json)')
    ap.add_argument('--extras', default=EXTRAS, help='extras results file (default: cloud/extras-results.json)')
    ap.add_argument('--suffix', default='', help='output file suffix, e.g. -980 -> compat-report-980.md')
    ap.add_argument('--output', default=ROOT, help='report directory')
    a = ap.parse_args()
    ROOT = a.output
    os.makedirs(ROOT, exist_ok=True)
    RESULTS, EXTRAS, SUFFIX = a.results, a.extras, a.suffix
    data, by = load()
    s = a.suffix
    if a.lang == 'en':
        import baseline
        import report_en
        report_en.write(data, by, EXTRAS, ROOT, s, CSS, baseline.previous(data) + load_version_results())
        print(f'wrote English reports to {ROOT}')
        return
    write_csv(data, s)
    open(os.path.join(ROOT, f'compat-report{s}.md'), 'w').write(customer_md(data, by))
    open(os.path.join(ROOT, f'compat-report{s}.html'), 'w').write(customer_html(data, by))
    open(os.path.join(ROOT, f'internal-report{s}.md'), 'w').write(internal_md(data, by))
    print(f'wrote compat-report{s}.md, compat-report{s}.html, internal-report{s}.md, features{s}.csv')


if __name__ == '__main__':
    main()
