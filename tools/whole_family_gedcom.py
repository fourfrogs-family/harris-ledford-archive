"""Everyone in the family tree: builds whole-family-data.js from John Carl Harris's Ancestry GEDCOM.

Halley's standing rule (repeated; restated 13 Dec 2026): the archive shows Clint's WHOLE family from the tree,
even people nobody has checked yet. "Family tree" is a source: tree-only people are shown as not yet confirmed,
never dropped. Where records research disagrees with the tree, the research wins on the page and the tree's
version stays visible, marked for John Carl to review (tools/whole_family_research.json).

    python3 -I tools/whole_family_gedcom.py --ged "/path/Harris Family Tree.ged"      # from the repo root

The GEDCOM itself is NEVER committed here (it names living people). The private copy is kept in the
project files: operations/private/harris-gedcom/.

Privacy (fail closed):
  - Living = no death asserted and born 1916 or later (a death entry that holds only notes or sources is
    not evidence of death; it needs Y, a date, a place, an age or a cause), or no dates at all and none can be estimated from
    relatives. Living people are left out of the data file entirely, and no count of hidden people is
    published, overall or per person (a count on a named person reveals the relationship it protects).
  - The home generation ("Clint & siblings") and Clint's parents appear only as the Wheel shows them
    (names, no dates or places).
  - Only names, years, dates and places of birth/death/burial, marriages and family links are copied.
    Tree notes, SSNs, medical, residence and media records are not.
  - No Ancestry ids are published: each person gets a short hash.
Wheel ancestors take their name, dates, places and confidence from wheel.html (research), not the tree.
"""
import sys, re, json, hashlib, collections, unicodedata, os

ARGS = sys.argv[1:]
def arg(k, d=None):
    return ARGS[ARGS.index(k) + 1] if k in ARGS else d
GED = arg('--ged')
if not GED: sys.exit('give --ged <path to the GEDCOM>')
WHEEL = arg('--wheel', 'wheel.html')
RES = arg('--research', 'tools/whole_family_research.json')
OUT = arg('--out', 'whole-family-data.js')
REVIEW_OUT = arg('--review-out')     # PRIVATE keeper list of where the tree and the research differ (project files only)
SHEET_LIVING = arg('--sheet-living')   # PRIVATE list of names the Master Sheet marks Living = Yes/Unknown (project files only)
if not SHEET_LIVING: sys.exit('give --sheet-living <private sheet list>: the sheet\'s own living or unknown calls are always honoured')
LIVING_FROM = 1916   # born this year or later, with no death recorded -> treated as living (110-year rule)

# ---------- GEDCOM ----------
def parse(path):
    recs = {}; stack = []
    for line in open(path, encoding='utf-8-sig'):
        m = re.match(r'(\d+) (@[^@]+@ )?(\S+)(?: (.*))?$', line.rstrip('\r\n'))
        if not m: continue
        lvl = int(m.group(1)); node = {'tag': m.group(3), 'val': m.group(4) or '', 'kids': []}
        if lvl == 0:
            node['xref'] = (m.group(2) or '').strip(); stack = [node]
            if node['xref']: recs[node['xref']] = node
        else:
            stack = stack[:lvl]; stack[-1]['kids'].append(node); stack.append(node)
    return recs
def first(n, tag):
    return next((k for k in n['kids'] if k['tag'] == tag), None)
def all_(n, tag): return [k for k in n['kids'] if k['tag'] == tag]

R = parse(GED)
I = {k: v for k, v in R.items() if v['tag'] == 'INDI'}
F = {k: v for k, v in R.items() if v['tag'] == 'FAM'}

MON = {m: m.title() for m in 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()}
def tidy_date(s):
    if not s: return '', ''
    note = ' '.join(re.findall(r'\(([^)]*)\)', s)).strip()
    s = re.sub(r'\([^)]*\)', '', s)
    s = re.sub(r'\b(ABT|abt|Abt)\.?\b', 'about', s); s = re.sub(r'\b(BEF|Bef)\.?\b', 'before', s); s = re.sub(r'\b(AFT|Aft)\.?\b', 'after', s)
    s = re.sub(r'\b(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\b', lambda m: MON[m.group(1)], s)
    return re.sub(r'\s+', ' ', s).strip(), note
def tidy_place(s):
    s = re.sub(r',?\s*(USA|United States of America)$', '', (s or '').strip())
    return re.sub(r'\s+', ' ', s).strip(' ,')
def yr(s):
    m = re.search(r'(\d{4})', s or ''); return int(m.group(1)) if m else None
def clean_name(s):
    s = s.replace('/', ' ').replace('*', ' ')
    s = re.sub(r'\*\*\w+', '', s)
    return re.sub(r'\s+', ' ', s).strip()
def name(i):
    k = first(I[i], 'NAME'); return clean_name(k['val']) if k else ''
def ev(i, tag):
    k = first(I[i], tag)
    if not k: return None
    d = first(k, 'DATE'); p = first(k, 'PLAC')
    return {'d': d['val'] if d else '', 'p': p['val'] if p else ''}
def sex(i):
    k = first(I[i], 'SEX'); return (k['val'] if k else 'U')[:1] or 'U'
def nsrc(i):
    return sum(1 for _ in re.finditer(r"'tag': 'SOUR'", repr(I[i])))

# ---------- research merges ----------
RS = json.load(open(RES, encoding='utf-8'))
def find(spec, want=None):
    nm, y = spec[0], spec[1]
    c = [i for i in I if name(i) == nm and (y is None or yr((ev(i, 'BIRT') or {}).get('d')) == y)]
    if want == 'fams': c = [i for i in c if all_(I[i], 'FAMS')] or c
    if want == 'nofams': c = [i for i in c if not all_(I[i], 'FAMS')] or c
    if y is None and len(c) > 1:   # "no dates" profile of a duplicated pair
        nd = [i for i in c if not yr((ev(i, 'BIRT') or {}).get('d'))]; c = nd or c
    if not c: sys.exit('research item not found in GEDCOM: %r' % (spec,))
    return c[0]
alias = {}; notes = collections.defaultdict(list)
for m in RS['merge']:
    k = find(m['keep'], m['keep'][2] if len(m['keep']) > 2 else None)
    d = find(m['drop'], m['drop'][2] if len(m['drop']) > 2 else None)
    assert k != d, m; alias[d] = k; notes[k].append(m['note'])
def A(i): return alias.get(i, i)
PEOPLE = [i for i in I if i not in alias]

# families -> parents/children/spouses
par = collections.defaultdict(list); kids = collections.defaultdict(list); sps = collections.defaultdict(list)
def add(lst, x):
    if x not in lst: lst.append(x)
for f, fr in F.items():
    h = first(fr, 'HUSB'); w = first(fr, 'WIFE')
    ps = [A(x['val']) for x in (h, w) if x and x['val'] in I]
    mar = first(fr, 'MARR'); md = tidy_date(first(mar, 'DATE')['val'])[0] if mar and first(mar, 'DATE') else ''
    mp = tidy_place(first(mar, 'PLAC')['val']) if mar and first(mar, 'PLAC') else ''
    for a in ps:
        for b in ps:
            if a != b and b not in [s['i'] for s in sps[a]]: sps[a].append({'i': b, 'm': ', '.join(x for x in (md, mp) if x)})
    for c in all_(fr, 'CHIL'):
        if c['val'] not in I: continue
        cc = A(c['val'])
        for p in ps: add(par[cc], p); add(kids[p], cc)
for n in RS['notes']: notes[find(n['who'], n['who'][2] if len(n['who']) > 2 else None)].append(n['note'])
# A dated fact where the records beat the tree (e.g. an obituary that names the weekday). The tree's version
# goes on the keeper's review list; where the papers disagree, the family mystery shows both (Halley, 14 Dec 2026).
FACTS = {}
for f in RS.get('facts', []):
    i = find(f['who'], f['who'][2] if len(f['who']) > 2 else None); FACTS[i] = f; notes[i].append(f['note'])

# ---------- the Wheel (research) ----------
WT = open(WHEEL, encoding='utf-8').read()
def wgrab(nm):
    m = re.search(r'const ' + nm + r' = ', WT); return json.JSONDecoder().raw_decode(WT[m.end():])[0]
W = {int(k): v for k, v in wgrab('ANCESTORS').items()}
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\([^)]*\)|"[^"]*"|\b(sr|jr|rev|sir|prvt)\b\.?', '', s); return re.sub(r'[^a-z ]', ' ', s).split()
def score(i, w):
    a, b = norm(name(i)), norm(w['name'])
    if not a or not b: return 0
    s = (2 if a[0] == b[0] else 0) + (2 if a[-1] == b[-1] else 0)
    by = yr((ev(i, 'BIRT') or {}).get('d')); wy = yr(w.get('birthDate') or w.get('lifespan', ''))
    if by and wy: s += 3 if by == wy else (1 if abs(by - wy) <= 2 else -3)
    return s
def gedroot():
    # the home person: the tree's root is the youngest generation of the Wheel's line; find him through ahn 2 and 3
    for i in PEOPLE:
        ps = par[i]
        if len(ps) == 2 and any(score(p, W[2]) >= 4 for p in ps) and any(score(p, W[3]) >= 4 for p in ps): return i
    sys.exit('home person not found')
ROOT = gedroot()
match = {1: ROOT}
for ahn, w in sorted(W.items()):
    if ahn == 1: continue
    best = max(PEOPLE, key=lambda i: score(i, w))
    if score(best, w) >= 5: match[ahn] = best
for _ in range(4):
    for ahn, w in W.items():
        if ahn in match or ahn // 2 not in match: continue
        for g in par[match[ahn // 2]]:
            if sex(g) == ('M' if ahn % 2 == 0 else 'F') and norm(name(g))[:1] == norm(w['name'])[:1]: match[ahn] = g
unm = [a for a in W if a not in match]
if unm: sys.exit('Wheel ancestors with no GEDCOM match: %r' % unm)
assert len(set(match.values())) == len(match), 'two Wheel slots matched one person'
ahn_of = {g: a for a, g in match.items()}

# research wins: where the Wheel has a parent in a slot, that is the parent; an empty Wheel slot keeps the tree's
def nm_list(xs): return ' and '.join(name(x) for x in xs)
def pron(g): return 'his' if sex(g) == 'M' else 'her' if sex(g) == 'F' else 'their'
for a, g in sorted(match.items()):
    tp = list(par[g]); new = []
    for k, sx in ((2 * a, 'M'), (2 * a + 1, 'F')):
        if k in match: new.append(match[k]); continue
        t = [p for p in tp if sex(p) == sx and ahn_of.get(p, k) == k]   # not someone the Wheel places elsewhere
        if t: new.append(t[0])
    if set(new) != set(tp):
        wrong = [p for p in tp if p not in new]; right = [p for p in new if p not in tp]
        if a > 3 and wrong and right:
            notes[g].append("John Carl Harris's tree gives %s as %s %s. The records point to %s." % (
                nm_list(wrong), pron(g), 'parents' if len(wrong) > 1 else 'father' if sex(wrong[0]) == 'M' else 'mother', nm_list(right)))
        for p in tp:
            if p not in new and g in kids[p]: kids[p].remove(g)
        par[g] = new
        for p in new: add(kids[p], g)
for u in RS['unlink']:
    c = find(u['child']); p = find(u['parent'])
    if p in par[c]: par[c].remove(p)
    if c in kids[p]: kids[p].remove(c)
    notes[c].append(u['note'])

# ---------- living ----------
def byear(i):
    a = ahn_of.get(i)
    if a and W[a].get('birthDate'): return yr(W[a]['birthDate'])
    return yr((ev(i, 'BIRT') or {}).get('d'))
NOT_A_DEATH = re.compile(r'^\W*(living|alive|unknown|unk|not known|none|n/?a|\?+)?\W*$', re.I)
def death_asserted(d):
    # A DEAT structure is evidence of death only when it asserts the event: payload Y, a real date, a place,
    # an age or a cause. One that holds only notes or source citations is research about the question
    # ("looked, found nothing"), which GEDCOM allows without claiming the death happened (Council 13 Dec).
    if (d['val'] or '').strip().upper() == 'Y': return True
    for k in d['kids']:
        v = (k['val'] or '').strip()
        if k['tag'] in ('DATE', 'PLAC', 'AGE', 'CAUS') and v and not NOT_A_DEATH.match(v): return True
    return False
def dead(i):
    a = ahn_of.get(i)
    if a: dd = (W[a].get('deathDate') or '').strip()
    if a and dd and not NOT_A_DEATH.match(dd): return True
    return any(death_asserted(d) for d in all_(I[i], 'DEAT'))
est = {i: byear(i) for i in PEOPLE}
for _ in range(8):   # estimate missing birth years from relatives
    for i in PEOPLE:
        if est[i]: continue
        c = [est[p] + 28 for p in par[i] if est.get(p)] + [est[k] - 28 for k in kids[i] if est.get(k)] + [est[s['i']] for s in sps[i] if est.get(s['i'])]
        if c: est[i] = round(sum(c) / len(c))
SL = {' '.join(norm(p['name'])) for p in json.load(open(SHEET_LIVING, encoding='utf-8'))['people']}
def living(i):
    if i == ROOT: return True
    if ' '.join(norm(name(i))) in SL and i not in ahn_of: return True   # the sheet says living or unknown: fail closed
    if dead(i): return False
    if byear(i): return byear(i) >= LIVING_FROM
    y = est.get(i)   # no birth year of their own: estimated from relatives, so leave a 16-year margin
    return y is None or y >= LIVING_FROM - 16
LIV = {i for i in PEOPLE if living(i)}
NAMED_LIVING = {match[2], match[3]}   # shown by name only, as on the Wheel

# ---------- kinship to Clint ----------
def ups(i):
    d = {i: 0}; q = [i]
    while q:
        x = q.pop(0)
        for p in par[x]:
            if p not in d: d[p] = d[x] + 1; q.append(p)
    return d
RU = ups(ROOT)
ORD = lambda n: {1: '1st', 2: '2nd', 3: '3rd'}.get(n if n < 20 else n % 10, '%dth' % n) if n not in (11, 12, 13) else '%dth' % n
def greats(n, base):
    return base if n == 0 else ('great-' + base if n == 1 else '%s great-%s' % (ORD(n), base))
def word(i, m, f, u): return m if sex(i) == 'M' else f if sex(i) == 'F' else u
def ancestor_word(i, up):
    if up == 1: return word(i, 'father', 'mother', 'parent')
    return greats(up - 2, word(i, 'grandfather', 'grandmother', 'grandparent'))
def blood(i):
    if i == ROOT: return 'Clint and his brothers and sisters', ROOT
    XU = ups(i); best = None
    for c, dx in XU.items():
        if c in RU:
            k = (RU[c] + dx, RU[c]); best = min(best, (k, c)) if best else (k, c)
    if not best: return None
    (_, dr), c = best; dx = XU[c]
    if dx == 0: return "Clint's " + ancestor_word(i, dr), c
    if dr == 0: return "Clint's " + (word(i, 'son', 'daughter', 'child') if dx == 1 else greats(dx - 2, word(i, 'grandson', 'granddaughter', 'grandchild'))), c
    if dr == 1 and dx == 1: return "Clint's " + word(i, 'brother', 'sister', 'brother or sister'), c
    if dx == 1: return "Clint's " + greats(dr - 2, word(i, 'uncle', 'aunt', 'uncle or aunt')), c
    if dr == 1: return "Clint's " + greats(dx - 2, word(i, 'nephew', 'niece', 'nephew or niece')), c
    deg, rem = min(dr, dx) - 1, abs(dr - dx)
    t = "Clint's %s cousin" % ORD(deg)
    if rem: t += ', %s removed' % ({1: 'once', 2: 'twice'}.get(rem, '%d times' % rem))
    return t, c
REL = {}; CA = {}
for i in PEOPLE:
    b = blood(i)
    if b: REL[i], CA[i] = b
def via_marriage(i):
    for s in sps[i]:
        if s['i'] in REL and s['i'] not in LIV:
            return '%s of %s (%s)' % (word(i, 'Husband', 'Wife', 'Spouse'), name_of(s['i']), REL[s['i']])
    for s in sps[i]:
        if s['i'] in REL: return 'Related by marriage'   # never say the hidden spouse is a living relative (Council 13 Dec)
    for k in kids[i]:
        for s in sps[k]:
            if s['i'] in REL and s['i'] not in LIV:
                return '%s-in-law of %s' % (word(i, 'Father', 'Mother', 'Parent'), name_of(s['i']))
    # anyone else: walk the family links to the nearest named blood relative, and name the person who married in
    prev = {i: None}; q = [i]
    while q:
        x = q.pop(0)
        for y in par[x] + kids[x] + [s['i'] for s in sps[x]]:
            if y in prev: continue
            prev[y] = x
            if y in REL and y not in LIV:
                z, through_living = x, False
                while z is not None and z != i:
                    if z in LIV: through_living = True
                    z = prev[z]
                if through_living: return "Related by marriage, through a living relative's family"
                mar = [s['i'] for s in sps[y] if s['i'] in prev and s['i'] != i and s['i'] not in LIV and s['i'] not in REL]
                if mar:
                    x = mar[0]
                    return 'Related by marriage: family of %s, %s of %s (%s)' % (name_of(x), word(x, 'husband', 'wife', 'spouse'), name_of(y), REL[y])
                return 'Related by marriage, through %s (%s)' % (name_of(y), REL[y])
            q.append(y)
    return None
def name_of(i):
    a = ahn_of.get(i)
    return W[a]['name'] if a else name(i)

# ---------- branch ----------
def branch_of_ahn(a):
    while a > 7: a //= 2
    return {4: 'harris', 5: 'lunsford', 6: 'ledford', 7: 'gibson'}.get(a)
def branch(i):
    if i in ahn_of: return branch_of_ahn(ahn_of[i])
    c = CA.get(i)
    if c and c in ahn_of: return branch_of_ahn(ahn_of[c])
    for s in sps[i]:
        if s['i'] in CA and CA[s['i']] in ahn_of: return branch_of_ahn(ahn_of[CA[s['i']]])
    return None

# ---------- output ----------
def hid(i): return 'h' + hashlib.sha1(('harris-ged:' + i).encode()).hexdigest()[:7]
CONF = {'Proven': 'records', 'Probable': 'probable', 'Educated Guess': 'guess', 'Working Theory': 'tree'}
INLAW_LIVING = "Related by marriage, through a living relative's family"
HELD = set() if '--include-living-inlaws' in ARGS else {i for i in PEOPLE if i not in LIV and not REL.get(i) and via_marriage(i) == INLAW_LIVING}
# A deceased person whose parent is hidden as living is held too: their card (name, dates, "Clint's 3rd cousin") would
# reveal that living parent and the family's loss (Council 13 Dec; coordinator go 14 Dec). Also anyone whose parent is
# held for this reason. Release is the keeper's call: --release <private list of ids>, never by default.
HIDDEN_PARENT = set()
while True:
    more = {i for i in PEOPLE if i not in LIV and i not in HIDDEN_PARENT and i != ROOT and i not in NAMED_LIVING
            and any((p in LIV and p not in NAMED_LIVING and p != ROOT) or p in HIDDEN_PARENT for p in par[i])}
    if not more: break
    HIDDEN_PARENT |= more
RELEASE = set(json.load(open(arg('--release'), encoding='utf-8'))) if arg('--release') else set()
HELD |= HIDDEN_PARENT - RELEASE
out = []; review = []
for i in PEOPLE:
    if i in LIV and i not in NAMED_LIVING and i != ROOT: continue
    if i in HELD: continue   # a living relative's in-law ancestry: held until Halley and Clint say it is theirs to publish
    a = ahn_of.get(i); w = W.get(a) if a else None
    rec = {'id': hid(i), 'n': w['name'] if w else name(i), 'sx': sex(i)}
    if i == ROOT or i in NAMED_LIVING:
        rec['lv'] = 1
    else:
        if w:
            b = [w.get('birthDate', ''), w.get('birthPlace', '')]; d = [w.get('deathDate', ''), w.get('deathPlace', '')]
            bu = w.get('burial', '')
        else:
            be, de, ue = ev(i, 'BIRT') or {}, ev(i, 'DEAT') or {}, ev(i, 'BURI') or {}
            bd, bn = tidy_date(be.get('d')); dd, dn = tidy_date(de.get('d'))
            b = [bd, tidy_place(be.get('p'))]; d = [dd, tidy_place(de.get('p'))]; bu = tidy_place(ue.get('p'))
            f = FACTS.get(i)
            if f:
                if f.get('b'): b = [f['b'][0] or b[0], f['b'][1] or b[1]]
                if f.get('d'): d = [f['d'][0] or d[0], f['d'][1] or d[1]]
            tn = '; '.join(x for x in (bn, dn) if x and not re.fullmatch(r'[\d ./-]+', x))
            if tn: rec['tn'] = tn
        if any(b): rec['b'] = b
        if any(d): rec['d'] = d
        if bu: rec['bu'] = bu
        by, dy = yr(b[0]), yr(d[0])
        rec['y'] = ('%s–%s' % (by or '?', dy or '?')) if (by or dy) else ''
    rec['p'] = [hid(p) for p in par[i] if (p not in LIV or p in NAMED_LIVING or p == ROOT) and p not in HELD]
    rec['sp'] = [{'i': hid(s['i']), 'm': '' if (i in LIV or s['i'] in LIV) else s['m']} for s in sps[i] if (s['i'] not in LIV or s['i'] in NAMED_LIVING) and s['i'] not in HELD]   # no marriage date/place when either is living (06 F-56a)
    rec['k'] = [hid(k) for k in kids[i] if (k not in LIV or k in NAMED_LIVING or k == ROOT) and k not in HELD]
    # No count of hidden children or spouses: "1 living relative not shown" on a named person reveals the very
    # person and relationship being protected (Council 13 Dec). The page lists only the people it shows.
    if i == ROOT: rec['k'] = []; rec['sp'] = []
    if a:
        rec['a'] = w.get('pid') or ''; rec['ahn'] = a
        rec['c'] = CONF.get(w.get('uncertainty'), 'sheet')
    else:
        rec['c'] = 'tree'
    rec['sc'] = nsrc(i)
    r = REL.get(i) or via_marriage(i)
    rec['r'] = r or 'In the tree, not linked to the family yet'
    if i == ROOT: rec['n'] = 'Clint & siblings'
    br = branch(i)
    if br: rec['br'] = br
    if notes.get(i): review.append((rec['n'], rec.get('y', ''), rec['r'], notes[i]))   # keeper-only: never on the visitor page
    out.append(rec)

# sanity: nobody living (other than the named-only Wheel slots) leaks
for r in out:
    if r.get('lv'): assert not r.get('b') and not r.get('d'), r['n']
ids = {r['id'] for r in out}
for r in out:
    for k in ('p', 'k'): assert all(x in ids for x in r[k]), (r['n'], k)
    assert all(s['i'] in ids for s in r['sp'])
out.sort(key=lambda r: (r.get('ahn') or 10**9, r['n']))
meta = {'built': '%s' % os.environ.get('BUILD_DATE', ''), 'tree': "John Carl Harris's family tree on Ancestry",
        'export': '2 December 2026', 'shown': len(out), 'deepest': max(len(bin(a)) - 2 for a in W)}
# tree size, living and held counts stay in this console report only: published, they say how many people are hidden
js = ('/* Everyone in the family tree. Built by tools/whole_family_gedcom.py from John Carl Harris\'s Ancestry tree\n'
      '   (export 2 Dec 2026) and the Family Wheel (research wins where they differ). */\n'
      'window.FF_WHOLE_FAMILY = ' + json.dumps({'meta': meta, 'people': out}, ensure_ascii=False, separators=(',', ':')) + ';\n')
open(OUT, 'w', encoding='utf-8').write(js)
if REVIEW_OUT:
    md = ['# For John Carl Harris to review: where his Ancestry tree and the research differ', '',
          'PRIVATE keeper list (Halley, 13 Dec 2026: review bookkeeping is for the account holder, not visitors). The visitor page',
          'shows the researched version only. Built by tools/whole_family_gedcom.py; fuller sources: ' + RS['fixlist'], '']
    for n, y, r, ns in sorted(review):
        md.append('- **%s** %s (%s)' % (n, y, r)); md += ['  - ' + x for x in ns]
    open(REVIEW_OUT, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print('review list', len(review), '->', REVIEW_OUT)
print('people in tree %d, merged %d, living left out %d, shown %d (named-only %d), wheel ancestors %d' % (
    len(I), len(alias), len(LIV) - 1 - len(NAMED_LIVING), len(out), len(NAMED_LIVING) + 1, len(match)))
print('held (living relative\'s in-law family, or a hidden living parent)', len(HELD), '- of them for a hidden living parent:', len(HIDDEN_PARENT - RELEASE))
if arg('--held-out'):   # PRIVATE: who is held for a hidden living parent, so the keeper can release them later
    open(arg('--held-out'), 'w', encoding='utf-8').write('\n'.join('%s\t%s\t%s' % (i, name(i), byear(i) or '') for i in sorted(HIDDEN_PARENT - RELEASE)) + '\n')
print('by confidence', collections.Counter(r['c'] for r in out))
print('not linked', sum(1 for r in out if r['r'].startswith('In the tree')))
