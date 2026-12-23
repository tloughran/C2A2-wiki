#!/usr/bin/env python3
"""Build formal/c2a2_formal.html: the C2A2 Formal site, one self-contained page.

Reads ~/C2A2-Formal READ-ONLY (theory files, ROOT, the generated PRS-Formal
links json, the rulings ledger, git log). Writes only beside this script.
No model pass: everything on the page is parsed or counted here.

    python3 formal/build_formal_site.py

C2A2_FORMAL_OUT=<path> writes the page there instead (scripts/publish_formal.sh).

Exits 1, writing nothing, if a proposition cites a PRS id the links json does
not hold, or if the page's proposition count differs from the links json.
"""
import datetime, glob, hashlib, html, itertools, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FORMAL = os.environ.get('C2A2_FORMAL', os.path.expanduser('~/C2A2-Formal'))
FORMAL_REPO = 'https://github.com/tloughran/C2A2-Formal'
VAULT_REPO = 'https://github.com/tloughran/C2A2-wiki'
DOCS = [
    ['Accounting doc', 'https://claude.ai/artifact/AcJozfPGD61sLoDoLA6kjG'],
    ['PRS-Formal links doc', 'https://claude.ai/artifact/8p94DHzLEfRNNtfERHw95b'],
    ['Thinker whiteboard', 'https://claude.ai/artifact/WpoNjVNiQPjAQMevVZV8nb'],
]
# Palette: wiki/c2a2-wiki-narration/scripts/generate_visualization.py
COLORS = {'levin': '#C45B5B', 'friston': '#5A8EAF', 'hoffman': '#C08B3E', 'kastrup': '#8B5DAB',
          'mcgilchrist': '#3D9E89', 'hawkins': '#B87D3E', 'wolfram': '#4A5E6D', 'carroll': '#4E8A5E',
          'arkanihamed': '#A85D3A', 'fredrickson': '#C47A9A', 'stump': '#A8923A', 'rohr': '#9A7A5A',
          'wright': '#5A72A8', 'loughran': '#4A8A7A', 'macintyre': '#7A6B8A', 'fields': '#7C8F3E'}
NAMES = {'arkanihamed': 'Arkani-Hamed', 'mcgilchrist': 'McGilchrist', 'macintyre': 'MacIntyre'}
SYM = {'forall': '\u2200', 'exists': '\u2203', 'nexists': '\u2204', 'and': '\u2227', 'or': '\u2228',
       'not': '\u00ac', 'longrightarrow': '\u27f6', 'longleftrightarrow': '\u27f7',
       'Longrightarrow': '\u27f9', 'Rightarrow': '\u21d2', 'rightarrow': '\u2192', 'noteq': '\u2260',
       'equiv': '\u2261', 'in': '\u2208', 'notin': '\u2209', 'le': '\u2264', 'ge': '\u2265',
       'lambda': '\u03bb', 'And': '\u22c0', 'subseteq': '\u2286', 'comment': '\u2014',
       'open': '\u2039', 'close': '\u203a', 'times': '\u00d7'}


def name_of(k):
    return NAMES.get(k, k.capitalize())


def sym(s):
    return re.sub(r'\\<([A-Za-z]+)>', lambda m: SYM.get(m.group(1), m.group(0)), s)


def read(rel):
    with open(os.path.join(FORMAL, rel), encoding='utf-8') as f:
        return f.read()


def git(*args):
    return subprocess.run(['git', '-C', FORMAL] + list(args), capture_output=True, text=True).stdout


links = json.loads(read('prs-formal-links/prs_formal_links.json'))
trip_raw = json.loads(read('prs-formal-links/trip.json'))
trip_f = {tk: {t['id']: t['f'] for t in lst} for tk, lst in trip_raw.items()}
keys = list(links['stats'].keys())
src_lines = {}
missing = []
unlocated = []
used = {}


def lines_of(fname):
    if fname not in src_lines:
        src_lines[fname] = read(fname).split('\n')
    return src_lines[fname]


def snippet(fname, line):
    try:
        L = lines_of(fname)
    except OSError:
        return ''
    i = line - 1
    if i < 0 or i >= len(L):
        return ''
    out = [L[i]]
    while i + 1 < len(L) and len(out) < 6 and L[i + 1].strip() and L[i + 1][:1] in ' \t':
        i += 1
        out.append(L[i])
    return sym('\n'.join(out))


def ref(owner, r):
    r = str(r)
    tk, i = r.split(':', 1) if ':' in r else (owner, r)
    if not i.startswith('PRS-'):
        i = 'PRS-%02d' % int(i)
    meta = links['triplets'].get(tk, {}).get(i)
    if meta is None:
        missing.append('%s:%s' % (tk, i))
        return [tk, i]
    f = trip_f.get(tk, {}).get(i, {})
    used.setdefault(tk, {})[i] = {'url': meta.get('url', ''), 'about': meta.get('about', ''),
                                   'P': f.get('Problem', ''), 'R': f.get('Resource', ''),
                                   'S': f.get('Solution', '')}
    return [tk, i]


def prop(owner, p):
    fname, line = p.get('file') or '', p.get('line') or 0   # gen.py leaves these empty when it cannot locate the row
    if not fname:
        unlocated.append('%s:%s' % (owner, p['id']))
    return {'id': p['id'], 'kind': p['kind'], 'plain': p['plain'], 'file': fname,
            'line': line, 'code': snippet(fname, line) if fname else '',
            'src': [ref(owner, r) for r in p['src']], 'qual': [ref(owner, r) for r in p['qual']]}


thinkers = []
own_file = {}
for k in keys:
    props = [prop(k, p) for p in links['sections'].get(k, [])]
    files = sorted({p['file'] for p in props if p['file'] and not p['file'].startswith('C2A2_')})
    for f in files:
        own_file[f[:-4]] = k
    tdir = ''
    for t in links['triplets'].get(k, {}).values():
        m = re.search(r'/wiki/traditions/([^/]+)/', t.get('url', ''))
        if m:
            tdir = m.group(1)
            break
    thinkers.append({'key': k, 'name': name_of(k), 'color': COLORS.get(k, '#888888'),
                     'props': props, 'files': files, 'st': links['stats'][k], 'dir': tdir})

# ---- theories: ROOT order, imports, header title, counts -------------------
root_names = re.findall(r'^\s{4}(\w+)\s*$', read('ROOT'), re.M)
theories = {}
for n in root_names:
    txt = read(n + '.thy')
    m = re.search(r'^\s*imports\s+(.+)$', txt, re.M)
    imports = [x for x in (m.group(1).split() if m else []) if x != 'Main']
    t = re.search(r'text \\<open>(.*?)\\<close>', txt, re.S)
    if not t:
        t = re.search(r'\(\*[\s=]*(.*?)\*\)', txt, re.S)
    title = re.sub(r'\s+', ' ', sym(t.group(1))).strip() if t else ''
    title = re.sub(r'^=+\s*', '', re.sub(r'^C2A2( v[\d.]+)? -- ', '', title))
    models = len(re.findall(r'nitpick\s*\[\s*satisfy', txt))
    theories[n] = {'name': n, 'imports': imports, 'title': title[:420],
                   'models': models, 'counter': len(re.findall(r'nitpick\s*\[', txt)) - models,
                   'theorems': len(re.findall(r'^(?:theorem|lemma)\s+\w+\s*:', txt, re.M)),
                   'lines': txt.count('\n') + 1}


def depth(n):
    t = theories[n]
    if 'depth' not in t:
        t['depth'] = 1 + max([depth(i) for i in t['imports'] if i in theories], default=-1)
    return t['depth']


def named_in(text):
    found = [k for k in keys if re.search(r'\b' + re.escape(name_of(k)) + r'\b', text)]
    # "(Tom, 2026-12-14)" dates a ruling; it does not make the item one of Loughran's.
    if re.search(r'\bTom\b', re.sub(r'\(Tom\b[^)]*\)', '', text)) and 'loughran' not in found:
        found.append('loughran')
    return found


def closure(n, seen=None):
    seen = seen if seen is not None else set()
    if n in own_file:
        seen.add(own_file[n])
    for i in theories.get(n, {}).get('imports', []):
        closure(i, seen)
    return seen


for n, t in theories.items():
    depth(n)
    if n in own_file:
        t['th'], t['own'] = [own_file[n]], own_file[n]
    else:
        th = named_in(t['title'].split('.')[0])
        t['th'] = th if len(th) >= 2 else sorted(closure(n))
        t['own'] = ''

# ---- bridges, named assumptions, collisions --------------------------------
bridges = []
for p in links['sections'].get('bridges', []):
    b = prop('bridges', p)
    th = named_in(b['plain'])
    if len(th) < 2:
        th = sorted(set(th) | set(theories.get(b['file'][:-4], {}).get('th', [])))
    b['th'] = th
    is_theorem = b['kind'] == 'theorem'
    b['cat'] = ('collision' if is_theorem and b['id'].startswith('collision') else
                'result' if is_theorem else
                b['kind'] if b['kind'] in ('bridge', 'assumption') else 'other')
    bridges.append(b)
pairs = {}
for b in bridges:
    for a, c in itertools.combinations(sorted(b['th']), 2):
        d = pairs.setdefault(a + '|' + c, {'a': a, 'b': c, 'bridge': 0, 'assumption': 0,
                                            'collision': 0, 'result': 0, 'other': 0})
        d[b['cat']] += 1

# Bridge labels asserted in the integration theories but absent from the links map.
in_map = {m.group(0) for m in (re.match(r'B\d+', b['id']) for b in bridges) if m}   # B21a, B25b count as B21, B25
in_thy = {}
for n in root_names:
    if n.startswith('C2A2_'):
        for lab in re.findall(r'^\s*(B\d+)\w*[^\n:"]*:', read(n + '.thy'), re.M):
            in_thy.setdefault(lab, n)
absent = sorted(([lab, n] for lab, n in in_thy.items() if lab not in in_map), key=lambda x: int(x[0][1:]))

# ---- history ---------------------------------------------------------------
commits = []
for block in git('log', '--date=format:%Y-%m-%d %H:%M', '--format=%x01%h|%ad|%s', '--name-only').split('\x01')[1:]:
    head, _, rest = block.partition('\n')
    h, d, s = head.split('|', 2)
    files = [x for x in rest.split('\n') if x.strip()]
    tags = sorted({own_file[f[:-4]] for f in files if f.endswith('.thy') and f[:-4] in own_file})
    commits.append({'h': h, 'date': d, 's': s, 'n': len(files), 'tags': tags,
                    'integ': any(f.startswith('C2A2_') and f.endswith('.thy') for f in files)})
ahead = git('rev-list', '--count', 'origin/main..HEAD').strip()
logs = sorted(glob.glob(os.path.join(FORMAL, '*_checks', 'build_C2A2_Formal_*clean*.log')), key=os.path.getmtime)
clean = None
if logs:
    clean = {'file': os.path.basename(logs[-1]),
             'when': datetime.datetime.fromtimestamp(os.path.getmtime(logs[-1])).strftime('%Y-%m-%d %H:%M')}


# ---- rulings ledger: a small markdown renderer -----------------------------
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
    return re.sub(r'(https?://[^\s<)]+)', r'<a href="\1" target="_blank" rel="noopener">\1</a>', s)


def md(text):
    out, mode = [], [None]

    def close():
        if mode[0]:
            out.append('</%s>' % mode[0])
        mode[0] = None
    for ln in text.split('\n'):
        h = re.match(r'^(#{1,4}) (.*)', ln)
        if h:
            close()
            lvl = len(h.group(1)) + 1
            out.append('<h%d>%s</h%d>' % (lvl, inline(h.group(2)), lvl))
        elif ln.startswith('|'):
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            if all(re.match(r'^:?-+:?$', c) for c in cells):
                continue
            tag = 'td'
            if mode[0] != 'table':
                close()
                out.append('<table>')
                mode[0], tag = 'table', 'th'
            out.append('<tr>' + ''.join('<%s>%s</%s>' % (tag, inline(c), tag) for c in cells) + '</tr>')
        elif re.match(r'^\s*[-*] ', ln):
            if mode[0] != 'ul':
                close()
                out.append('<ul>')
                mode[0] = 'ul'
            out.append('<li>' + inline(re.sub(r'^\s*[-*] ', '', ln)) + '</li>')
        elif not ln.strip():
            close()
        elif mode[0] == 'ul' and ln[:2] == '  ':
            out[-1] = out[-1][:-5] + ' ' + inline(ln.strip()) + '</li>'
        else:
            close()
            out.append('<p>' + inline(ln) + '</p>')
    close()
    return '\n'.join(out)


ledger = read('RULINGS_LEDGER.md')
ledger_when = datetime.datetime.fromtimestamp(
    os.path.getmtime(os.path.join(FORMAL, 'RULINGS_LEDGER.md'))).strftime('%Y-%m-%d %H:%M')

# ---- the entailment cylinder: a separate, hand-built page the Cylinder view loads -----
# `v` stamps its address so a browser never shows a stale copy; `behind` lets the view say
# how many theory-side files have changed since it was built. No file, no view.
cyl = None
cyl_path = os.path.join(HERE, '..', 'wiki', 'formal_cylinder.html')
if os.path.exists(cyl_path):
    with open(cyl_path, encoding='utf-8') as f:
        cyl_page = f.read()
    cyl_sha = re.search(r'"sha":"([0-9a-f]{40})"', cyl_page).group(1)
    known = git('cat-file', '-t', cyl_sha).strip() == 'commit'
    changed = git('diff', '--name-only', cyl_sha, 'HEAD', '--', ':(glob)*.thy', 'ROOT', 'RULINGS_LEDGER.md',
                  'prs-formal-links/prs_formal_links.json').split()
    cyl = {'v': hashlib.sha1(cyl_page.encode()).hexdigest()[:10], 'head': cyl_sha[:7],
           'date': re.search(r'"date":"([\d-]+)"', cyl_page).group(1), 'behind': len(changed) if known else None}

# ---- fail loud -------------------------------------------------------------
n_json = sum(len(v) for v in links['sections'].values())
n_page = sum(len(t['props']) for t in thinkers) + len(bridges)
if missing or n_json != n_page:
    print('REFUSED: missing PRS ids %s; propositions json=%d page=%d' % (sorted(set(missing)), n_json, n_page))
    sys.exit(1)

data = {'built': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'formalRepo': FORMAL_REPO,
        'vaultRepo': VAULT_REPO, 'vaultSha': links.get('sha', ''), 'docs': DOCS,
        'head': git('rev-parse', '--short', 'HEAD').strip(), 'ahead': ahead, 'clean': clean,
        'thinkers': thinkers, 'theories': [theories[n] for n in root_names], 'bridges': bridges,
        'pairs': list(pairs.values()), 'trip': used, 'commits': commits,
        'ledger': md(ledger), 'ledgerWhen': ledger_when, 'unlocated': unlocated, 'absent': absent, 'cyl': cyl}
with open(os.path.join(HERE, 'template.html'), encoding='utf-8') as f:
    tpl = f.read()
if tpl.count('/*DATA*/null') != 1:
    print('REFUSED: template.html must hold exactly one /*DATA*/null marker')
    sys.exit(1)
page = tpl.replace('/*DATA*/null', json.dumps(data).replace('</', '<\\/'))
out = os.environ.get('C2A2_FORMAL_OUT') or os.path.join(HERE, 'c2a2_formal.html')
with open(out, 'w', encoding='utf-8') as f:
    f.write(page)
print('wrote %s  %.0f KB' % (out, len(page) / 1024))
print('NOT LOCATED in a theory file (shown without a source link): %s' % (unlocated or 'none'))
print('bridges in theory files but NOT in the links map: %s' % (absent or 'none'))
print('thinkers %d  propositions %d (json %d)  bridge-file items %d  pairs %d  theories %d  triplets linked %d  commits %d'
      % (len(thinkers), n_page, n_json, len(bridges), len(pairs), len(root_names),
         sum(len(v) for v in used.values()), len(commits)))
