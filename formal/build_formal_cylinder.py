#!/usr/bin/env python3
"""Build wiki/formal_cylinder.html from a committed version of the theories.

    python3 formal/build_formal_cylinder.py --ref HEAD --out /tmp/formal_cylinder.html

Read from the theory repo at --ref: the statements, their proofs, the links map and the rulings ledger.
Carried over from the page at --page, unchanged: every plain line, triplet link and layer it already has.  The page's
own look and code are carried over too.  A carried line whose statement has changed is reported, never reused silently.
Plain lines for new statements come from, in this order: the links map, formal/cylinder_lines.json (Claude's),
the first comment on the statement.  Triplets are those of the page: moving to a newer wiki is a separate decision.
Writes only --out.  Standard library only.
"""
import argparse, copy, json, os, re, subprocess

SYM = {'<equiv>': '≡', '<forall>': '∀', '<exists>': '∃', '<longrightarrow>': '⟶', '<longleftrightarrow>': '⟷',
       '<Longrightarrow>': '⟹', '<and>': '∧', '<or>': '∨', '<not>': '¬', '<noteq>': '≠', '<in>': '∈', '<notin>': '∉',
       '<le>': '≤', '<ge>': '≥', '<Rightarrow>': '⇒', '<lambda>': 'λ', '<And>': '⋀', '<lbrakk>': '⟦', '<rbrakk>': '⟧',
       '<union>': '∪', '<inter>': '∩', '<subseteq>': '⊆', '<times>': '×', '<nexists>': '∄', '<circ>': '∘'}
COMMANDS = ('theorem lemma corollary definition axiomatization consts typedecl type_synonym datatype record section '
            'subsection text theory imports begin end').split()
CMD = re.compile(r'^[ ]{0,1}(%s)\b' % '|'.join(COMMANDS), re.M)
PROOF = re.compile(r'(?<![\w.])(using|by|unfolding|proof|nitpick|apply|oops|done|sorry)\b')
FACT = re.compile(r"[A-Za-z][\w']*(?:\.[A-Za-z][\w']*)*")


def uni(s):
    return re.sub(r'\\(<\w+>)', lambda m: SYM.get(m[1], m[0]), s)


def blank(s):
    return re.sub(r'[^\n]', ' ', s)


def cartouche(s, i):
    """End of the \\<open>...\\<close> that starts at i."""
    d = 0
    for m in re.compile(r'\\<(open|close)>').finditer(s, i):
        d += 1 if m[1] == 'open' else -1
        if d == 0:
            return m.end()
    raise SystemExit('REFUSED: a cartouche is not closed')


def strip_comments(s):
    """The same text with comments and prose blanked (positions kept), and the comments."""
    out, i, notes = [], 0, []
    pat = re.compile(r'\\<comment>\s*(?=\\<open>)|(?:(?<=\n)|^)\s*(?:text|section|subsection)\s*(?=\\<open>)|\(\*')
    while True:
        m = pat.search(s, i)
        if not m:
            return ''.join(out) + s[i:], notes
        out.append(s[i:m.start()])
        e = s.index('*)', m.end()) + 2 if m[0] == '(*' else cartouche(s, m.end())
        if m[0].startswith('\\<comment>'):
            notes.append((m.start(), re.sub(r'\s+', ' ', uni(s[m.end() + 7:e - 8])).strip()))
        out.append(blank(s[m.start():e]))
        i = e


def parse(name, raw):
    s, notes = strip_comments(raw)
    line = lambda p: raw.count('\n', 0, p) + 1
    # a quoted string must not be read as commands
    masked = re.sub(r'"[^"]*"', lambda m: '"' + blank(m[0][1:-1]) + '"', s)
    heads = [(m.start(1), m[1]) for m in CMD.finditer(masked)] + [(len(s), None)]
    th = {'name': name, 'imports': [], 'consts': {}, 'types': [], 'st': []}
    m = re.search(r'\bimports\s+(.*?)\bbegin\b', masked, re.S)
    th['imports'] = m[1].replace('"', '').split() if m else []
    for (a, kw), (b, _) in zip(heads, heads[1:]):
        body, mk = s[a:b], masked[a:b]
        com = [(p, c) for p, c in notes if a <= p < b]
        if kw == 'consts':
            for m in re.finditer(r"^\s+([A-Za-z][\w']*)\s*::([^\n]*)", body, re.M):
                th['consts'][m[1]] = set(re.findall(r"[a-z][\w']*", re.sub(r'\\<\w+>', ' ', m[2])))
        elif kw in ('typedecl', 'datatype', 'type_synonym'):
            th['types'] += re.findall(r"^\w+\s+([A-Za-z][\w']*)", mk)
        elif kw == 'definition':
            m = re.match(r"definition\s+([\w']+)(?:\s*::\s*(\"[^\"]*\"|[\w']+))?\s+where", mk)
            q = re.search(r'"([^"]*)"', body[m.end():], re.S)
            ty = body[m.start(2):m.end(2)] if m[2] else ''
            th['st'].append({'name': m[1], 'cmd': 'definition', 'bool': ty.strip('"') == 'bool', 'line': line(a),
                             'prop': q[1], 'com': com, 'proof': '', 'pl': 0, 'shown': shown(raw[a:b]), 'at': [a + m.end() + q.start(1)]})
        elif kw == 'axiomatization':
            for m in re.finditer(r"([A-Za-z][\w']*)\s*(?:\[[^\]]*\])?\s*:\s*\"([^\"]*)\"", body):
                e = a + m.end()
                nx = re.search(r"[A-Za-z][\w']*\s*(?:\[[^\]]*\])?\s*:\s*\"", mk[m.end():])
                lim = e + nx.start() if nx else b
                th['st'].append({'name': m[1], 'cmd': 'axiom', 'line': line(a + m.start()), 'prop': m[2],
                                 'com': [(p, c) for p, c in com if e <= p < lim], 'proof': '', 'pl': 0, 'at': [a + m.start(2)]})
        elif kw in ('theorem', 'lemma', 'corollary'):
            m = re.match(r"%s\s+(?:([A-Za-z][\w']*)\s*(?:\[[^\]]*\])?\s*(?::|(?=\s*assumes)))?" % kw, mk)
            pm = PROOF.search(mk, m.end())
            pe = pm.start() if pm else len(mk)
            stmt = body[m.end():pe]
            th['st'].append({'name': m[1], 'cmd': kw, 'line': line(a), 'prop': stmt, 'com': com, 'proof': body[pe:],
                             'pl': line(a + pe), 'at': [a + m.end()], 'sa': a})
    for x in th['st']:
        p = x['prop']
        if '"' in p:
            if re.fullmatch(r'"[^"]*"', p.strip()):
                p = p.strip()[1:-1]
            else:  # assumes "A" and "B" shows "C", labels dropped, one part to a line
                sh = re.search(r'\bshows\b', re.sub(r'"[^"]*"', lambda m: '"' + blank(m[0][1:-1]) + '"', p)).start()
                p = 'assumes ' + '\nand '.join(re.findall(r'"([^"]*)"', p[:sh])) + '\nshows ' + '\nand '.join(re.findall(r'"([^"]*)"', p[sh:]) or [p[sh + 5:].strip()])
        x['prop'] = re.sub(r'\s*\n\s*', '\n  ', uni(p).strip())
        x['shown'] = re.sub(r'\s*\n\s*', '\n  ', uni(x['shown']).strip()) if x.get('shown') else x['prop']
        x['com'] = [c for _, c in x['com']]
    return th


def shown(s):
    """A formula that has comments inside it, with the comments kept; None when it has none."""
    q = re.search(r'\bwhere\s*(?:\\<comment>\s*\\<open>.*?\\<close>\s*)*"(.*?)"\s*$', s.rstrip(), re.S)
    if not q or '\\<comment>' not in q[1]:
        return None
    return re.sub(r'\\<comment>\s*\\<open>(.*?)\\<close>', lambda m: '— ‹' + re.sub(r'\s+', ' ', m[1]) + '›', q[1], flags=re.S)


def root_theories(read):
    r = read('ROOT')
    return re.search(r'\btheories\b(.*)', r, re.S)[1].split()



THINKER = {'Levin': 'levin', 'Loughran': 'loughran', 'MacIntyre': 'macintyre', 'Friston': 'friston', 'Stump': 'stump',
           'Carroll': 'carroll', 'Hoffman': 'hoffman', 'Kastrup': 'kastrup', 'Hoffman_Time': 'hoffman',
           'Kastrup_Time': 'kastrup', 'Wolfram': 'wolfram', 'Arkani_Hamed': 'arkanihamed', 'McGilchrist': 'mcgilchrist',
           'Fredrickson': 'fredrickson', 'Hawkins': 'hawkins', 'Rohr': 'rohr', 'Wright': 'wright',
           'Fields_Anthropic_FEP': 'fields', 'Fields_Anthropic_FEP_Time': 'fields',
           'C2A2_Loughran_Rulings_1223': 'loughran'}


def kind(x, th):
    if x['cmd'] == 'definition':
        return 'assumption' if x['bool'] else 'definition'
    if x['cmd'] == 'axiom':
        return 'axiom' if th in THINKER else 'bridge'
    if x['cmd'] == 'lemma' and ('nitpick' in x['proof'] or re.match(r'M\d+_', x['name'] or '')):
        return 'check'
    return 'theorem' if th in THINKER else 'xtheorem'


def build(read):
    names = root_theories(read)
    ths = {n: parse(n, read(n + '.thy')) for n in names}
    edges, ambiguous, library, at = [], [], [], {}

    def visible(t, seen=None):
        """The theory and everything it imports, nearest first."""
        out, todo = [], [t]
        while todo:
            u = todo.pop(0)
            if u in ths and u not in out:
                out.append(u)
                todo += reversed(ths[u]['imports'])
        return out

    for t in names:
        for x in ths[t]['st']:
            x['id'] = t + '.' + (x['name'] or 'line_%d' % x['line'])
            x['kind'] = kind(x, t)
            x['theory'] = t
            at[x['id']] = x
    for t in names:
        vis = visible(t)
        types = {ty: THINKER[u] for u in vis if u in THINKER for ty in ths[u]['types']}
        cons = {}
        for u in reversed(vis):
            for c, ty in ths[u]['consts'].items():
                cons[c] = {THINKER[u]} if u in THINKER else {types[y] for y in ty if y in types}
        done = set()
        for x in ths[t]['st']:
            def find(w):
                if '.' in w:
                    c = [w] if w in at else []
                else:
                    c = [u + '.' + w for u in vis if u + '.' + w in at and (u != t or u + '.' + w in done)]
                return c
            words = list(dict.fromkeys(re.findall(r"(?<![\w.'])[A-Za-z][\w']*", x['prop'])))
            ment = []
            for w in words:
                c = [i for i in find(w) if at[i]['cmd'] == 'definition']
                if c and c[0] != x['id'] and w not in bound(x['prop']):
                    ment.append(c[0])
            x['mentions'] = ment
            x['who'] = {THINKER[t]} if t in THINKER else set().union(*[cons[w] for w in words if w in cons], *[at[i]['who'] for i in ment])
            cites = {}
            if x['kind'] != 'check':
                pr = x['proof']
                for m in FACT.finditer(pr):
                    w = m[0]
                    ln = x['pl'] + pr.count('\n', 0, m.start())
                    base = w[:-4] if w.endswith('_def') else w
                    c = find(base)
                    if not c:
                        if '.' in w or re.match(r'inj|lift_', w):
                            library.append('%s:%d %s' % (t, ln, w))
                        continue
                    if len(c) > 1:
                        ambiguous.append({'t': x['id'], 'line': ln, 'name': base, 'took': c[0], 'others': c[1:]})
                    d = w.endswith('_def')
                    if d != (at[c[0]]['cmd'] == 'definition'):
                        continue
                    cites.setdefault(c[0], []).append(ln)
            x['cites'] = cites
            done.add(x['id'])
    for t in names:
        for x in ths[t]['st']:
            i = x['id']
            if x['cmd'] == 'definition':
                for m in x['mentions']:
                    edges.append({'s': m, 't': i, 'lines': [x['line']], 'kind': 'defines'})
                continue
            if x['kind'] in ('check', 'axiom', 'bridge'):
                continue
            pre = premises(x['prop'])
            for m in x['mentions']:
                if at[m]['kind'] == 'assumption' and re.search(r"(?<![\w'])%s(?![\w'])" % re.escape(at[m]['name']), pre):
                    edges.append({'s': m, 't': i, 'lines': sorted({x['line'], *x['cites'].pop(m, [])}), 'kind': 'supports'})
            for m, l in x['cites'].items():
                edges.append({'s': m, 't': i, 'lines': sorted(set(l)), 'kind': 'unfolds' if at[m]['cmd'] == 'definition' else 'proof'})
    into = {}
    for e in edges:
        if e['kind'] != 'defines':
            into.setdefault(e['t'], []).append(e['s'])

    def depth(i):
        x = at[i]
        if 'depth' not in x:
            x['depth'] = None if x['kind'] == 'check' else 0 if x['kind'] not in ('theorem', 'xtheorem') else \
                1 + max([depth(j) for j in into.get(i, [])], default=0)
        return x['depth']

    def axioms(i):
        if at[i]['kind'] in ('axiom', 'bridge'):
            return {i}
        return set().union(*[axioms(j) for j in into.get(i, []) if at[j]['cmd'] != 'definition'])

    place = {i: n for n, i in enumerate(at)}
    for i, x in at.items():
        depth(i)
        if x['kind'] in ('theorem', 'xtheorem'):
            x['axioms'] = sorted(axioms(i), key=place.get)
    return names, ths, at, edges, ambiguous, library


def premises(p):
    """What a statement supposes: the part before its main arrow, or its assumes."""
    if p.startswith('assumes'):
        return p[:p.index('shows')]
    d, cut = 0, 0
    for k, c in enumerate(p):
        d += (c in '(⟦') - (c in ')⟧')
        if d == 0 and c in '⟶⟹':
            cut = k
    return p[:cut]


def bound(p):
    b = set()
    for m in re.finditer(r'[∀∃λ⋀]([^.∈]*)[.∈]', p):
        b |= set(re.findall(r"[A-Za-z][\w']*", re.sub(r'::\s*\w+', '', m[1])))
    return b


def plain_of(x):
    return re.sub(r'^[A-Z]+\d+[a-z]?[.:]\s*', '', x['com'][0]) if x['com'] else None


def ledger_rulings(read, at):
    """The numbered rulings tables of the ledger: | No. | Proposition | Ruled | Where |, in the ledger's own words."""
    out, day = [], None
    for ln, l in enumerate(read('RULINGS_LEDGER.md').split('\n'), 1):
        m = re.match(r'## Rulings of 2026-12-(\d\d)', l)
        day = int(m[1]) if m else None if l.startswith('## ') else day
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if day and len(c) == 4 and c[0].isdigit():
            out.append((day, ln, c[1] + '. Ruled: ' + c[2], re.findall(r"[A-Za-z]\w*", c[3])))
        m = re.match(r'(Two more from the same day\.) (.*?) \((\w+)\)', l) if day else None
        if m:
            out.append((day, ln, m[2], [m[3]]))
    res = []
    for day, ln, what, words in out:
        # a name met in several theories is taken from the last one, where the newest rulings were built
        ids = [([i for i in at if i.split('.')[1] == w] or [None])[-1] for w in words]
        ids = [i for i in ids if i]
        if not ids:
            raise SystemExit('REFUSED: ledger line %d names no statement' % ln)
        res.append({'ids': ids, 'open': None, 'ruled': day, 'what': what, 'file': 'RULINGS_LEDGER.md', 'line': ln})
    return res


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    a = argparse.ArgumentParser()
    a.add_argument('--theories', default=os.path.expanduser('~/C2A2-Formal'))
    a.add_argument('--ref', default='HEAD')
    a.add_argument('--page', default=os.path.join(here, '..', 'wiki', 'formal_cylinder.html'))
    a.add_argument('--lines', default=os.path.join(here, 'cylinder_lines.json'))
    a.add_argument('--out', required=True)
    o = a.parse_args()
    git = lambda *x: subprocess.run(['git', '-C', o.theories, *x], check=True, capture_output=True, encoding='utf-8').stdout
    read = lambda f: git('show', '%s:%s' % (o.ref, f))
    page = open(o.page, encoding='utf-8').read()
    m = re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)', page, re.S)
    D = json.loads(m[2])
    old = {n['id']: n for n in D['nodes']}
    names, ths, at, edges, ambiguous, library = build(read)
    links = json.loads(read('prs-formal-links/prs_formal_links.json'))
    if links['sha'] != D['vault']:
        raise SystemExit('REFUSED: the links map is on wiki %s and the page on %s' % (links['sha'][:8], D['vault'][:8]))
    row = {(r['file'], r['line']): r for v in links['sections'].values() for r in v if r.get('file')}
    mine = json.load(open(o.lines, encoding='utf-8')) if os.path.exists(o.lines) else {}
    trip = {}
    for j, t in enumerate(D['triplets']):
        trip.setdefault(t['id'], j)
    # an unnamed check is known by its line, which moves; so it is found again by what it says
    byprop = {}
    for n in D['nodes']:
        byprop.setdefault((n['theory'], n['prop']), []).append(n)
    log, nodes, moved = [], [], {}
    for i, x in at.items():
        r = row.get((x['theory'] + '.thy', x['line']))
        was = old.get(i)
        if was and was['prop'] != x['shown'] and re.sub(r'\s+', '', was['prop']) != re.sub(r'\s+', '', x['shown']):
            was = None
            if x['name']:
                log.append('CHANGED %s: the statement is not the one its plain line was written for' % i)
        if not was and not x['name']:
            c = [n for n in byprop.get((x['theory'], x['shown']), []) if n['id'] not in at or n['id'] == i]
            was = c[0] if len(c) == 1 else None
        n = {'id': i, 'name': x['name'] or 'line_%d' % x['line'], 'kind': x['kind'], 'theory': x['theory'],
             'thinker': THINKER.get(x['theory']), 'line': x['line'], 'prop': was['prop'] if was else x['shown'], 'mentions': x['mentions']}
        if was:
            moved[was['id']] = i
            n.update({k: copy.deepcopy(was[k]) for k in was if k not in n and k not in ('axioms', 'axiomsSourced', 'depth', 'cov')})
            if was['plainFrom'] == 'map' and r and r['plain'] != was['plain']:
                n['plain'] = r['plain']
        else:
            who = set(x['who'])
            if r:
                names_in = re.findall(r'[A-Z][\w-]+', r['plain'].split(':')[0]) + re.findall(r'(?:beside|Rohr is) ?([A-Z]\w+)?', r['plain'])
                who |= {w.lower() for w in names_in if w.lower() in THINKER.values()}
            n['thinkers'] = sorted(who)
            n['plain'], n['plainFrom'] = (r['plain'], 'map') if r else (mine[i], 'claude') if i in mine else (plain_of(x), 'comment')
            if not n['plain']:
                raise SystemExit('REFUSED: %s has no plain line; add one to %s' % (i, o.lines))
            n['src'], n['qual'] = ([trip[p] for p in r[k]] for k in ('src', 'qual')) if r else ([], [])
            n['unmapped'] = False
            log.append('NEW %-10s %-7s %s | %s' % (n['kind'], n['plainFrom'], i, n['plain']))
        n['depth'] = x['depth']
        if x['kind'] == 'check':
            n['check'] = 'model' if 'satisfy' in x['proof'] else 'countermodel' if 'nitpick' in x['proof'] else 'proved'
        nodes.append(n)
    for i in old:
        if i not in moved:
            log.append('GONE %s' % i)
    N = {n['id']: n for n in nodes}
    into = {}
    for e in edges:
        into.setdefault(e['t'], []).append(e['s'])

    def cov(i):
        n = N[i]
        if 'cov' not in n:
            n['cov'] = 'direct' if n['src'] else 'inherited' if any([cov(s) != 'none' for s in into.get(i, [])]) else 'none'
        return n['cov']

    for i, n in N.items():
        cov(i)
        if 'axioms' in at[i]:
            n['axioms'] = at[i]['axioms']
            n['axiomsSourced'] = sum(1 for z in n['axioms'] if N[z]['src'])
    L = copy.deepcopy(D['layers'])
    for q in L['signals']:
        both = [n for n in nodes if n['kind'] in ('bridge', 'xtheorem') and {q['a'], q['b']} <= set(n['thinkers'])]
        q['bridges'] = [n['id'] for n in both if n['kind'] == 'bridge']
        q['joint'] = len(both) - len(q['bridges'])
        f = 'bridge' if q['bridges'] else 'named' if q['joint'] else 'none'
        if f != q['formal']:
            log.append('SIGNAL %s and %s: %s, was %s' % (q['a'], q['b'], f, q['formal']))
        q['formal'] = f
    # rulings: close an open question only where its own ledger line now says RULED, in the ledger's words
    led = read('RULINGS_LEDGER.md').split('\n')
    for q in L['rulings']:
        m2 = re.search(r'\*\*RULED 2026-12-(\d\d): (.*?)\*\*', led[q['line'] - 1]) if q['file'] == 'RULINGS_LEDGER.md' else None
        if m2 and not q['ruled']:
            q['ruled'], q['what'] = int(m2[1]), q['what'] + ' Ruled: ' + m2[2]
            log.append('RULED %s: %s' % (q['ids'], q['what']))
    have = {(q['file'], q['line']) for q in L['rulings']}
    for q in ledger_rulings(read, at):
        if (q['file'], q['line']) not in have:
            L['rulings'].append(q)
            log.append('RULING %s: %s' % (q['ids'], q['what']))
    for q in (*L['rulings'], *L['center'], *L['clash'], *L['contest']):
        for k in ('ids', 'needs', 'near'):
            if k in q:
                q[k] = [moved.get(z, z) for z in q[k]]
                if any(z not in N for z in q[k]):
                    raise SystemExit('REFUSED: a layer names a statement that is gone: %s' % q[k])
    L['only'] = {moved.get(k, k): v for k, v in L['only'].items()}
    tally = lambda key, items: {k: sum(1 for z in items if z['kind'] == k) for k in D[key]}
    new = {**D, 'sha': git('rev-parse', o.ref).strip(), 'date': git('show', '-s', '--format=%cs', o.ref).strip(),
           'counts': tally('counts', nodes), 'edgeCounts': tally('edgeCounts', edges), 'libraryUses': library,
           'ambiguous': ambiguous, 'layers': L, 'nodes': nodes, 'edges': edges}
    body = json.dumps(new, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    # the rulings slider ends on the day of the last ruling
    last = max(max(q['ruled'] or 0, q['open'] or 0) for q in L['rulings'])
    tail, k = re.subn(r'(<b id="dayT">Dec )\d+(, 2026</b><input type="range" id="day" min="\d+" max=")\d+(" value=")\d+',
                      r'\g<1>%d\g<2>%d\g<3>%d' % (last, last, last), page[m.end(2):])
    if k != 1:
        raise SystemExit('REFUSED: the rulings slider was not found once in the page')
    with open(o.out, 'w', encoding='utf-8') as f:
        f.write(page[:m.start(2)] + body + tail)
    print('\n'.join(log))
    print('%s  %d statements, %d connections  %s %s' % (o.out, len(nodes), len(edges), new['counts'], new['edgeCounts']))


if __name__ == '__main__':
    main()
