#!/usr/bin/env python3
"""Put the Andrew and Jones Harris correction (Harris sheet, 5 Dec 2026) on Clint's site.

Sheet change: claude/note-for-site-chat-harris-andrew-jones-relink-5dec.md (image audit
chat). Plan and Halley's decisions: claude/plan-harris-andrew-jones-relink-site-5dec.md
(Q1 P044 off every page; Q2 the 1823 marriage goes to P670; Q3 (b) the doubt sentence
comes off the 33 cards and one line goes on Jones's card). Halley's go: 10:26 am.

- Wheel: the 37 people above Silas move one ring out (new = old + 64 * 2**depth), with
  generation and relationship text from the sheet; entry 64 becomes P670 (Andrew, the
  younger), new entry 128 is P671 (Jones); FAMILY renumbered the same way; Leonard B.'s
  "How sure" text replaced; the two will pages and the 1823 marriage record link to the
  right people; Franklin County, Indiana added to the places.
- Calendar (page and home data), StoryMap, Share a photo, Add a date: P044 off, the 1823
  marriage to P670, P671 added to the two name lists, generations moved up.
Trial pages are not touched. Run from the repo root with the sheet export:
  python3 tools/harris_relink_5dec.py /path/to/People.csv
Idempotent: stops with "already done" if P670 is on the Wheel.
"""
import csv, json, sys

PEOPLE = sys.argv[1]
P = {r['Person ID']: r for r in csv.DictReader(open(PEOPLE, encoding='utf-8'))}
dec = json.JSONDecoder()
DOUBT = (" A records check in December 2026 suggests Leonard B. Harris's father was a younger "
         "Andrew Harris than the one in the tree, so this Harris line above Leonard B. may "
         "belong to another family.")
JONES_LINE = "The family tree names Silas Harris as Jones Harris's father; no record yet confirms it."
WILL = ['mfs3QHV37B6LTSM', 'mfs3QHJV7B6WXJ5H']
MARR = 'mr61378TH-1-1795'


def read(p):
    return open(p, encoding='utf-8').read()


def write(p, s):
    open(p, 'w', encoding='utf-8').write(s)


def block(h, name):
    """Return (obj, start, end, dump) for `const NAME = {...}` keeping its exact style."""
    i = h.index('const ' + name + ' =') + len('const ' + name + ' =')
    while h[i] in ' \t\n':
        i += 1
    obj, n = dec.raw_decode(h[i:])
    orig = h[i:i + n]
    for ea in (False, True):
        for sep in ((', ', ': '), (',', ':')):
            if json.dumps(obj, ensure_ascii=ea, separators=sep) == orig:
                return obj, i, i + n, (lambda o, ea=ea, sep=sep: json.dumps(o, ensure_ascii=ea, separators=sep))
    sys.exit(f'{name}: cannot reproduce its JSON style; stopping')


def in_sub(n, root):
    while n > root:
        n //= 2
    return n == root


def moved(n):
    """Old number in the subtree above 64 -> new number in the subtree above 128."""
    d = n.bit_length() - 7  # depth below 64
    return n + 64 * (2 ** d)


def once(s, old, new, label):
    c = s.count(old)
    if c != 1:
        sys.exit(f'{label}: expected 1 match, found {c}')
    return s.replace(old, new)


# ---------- Wheel ----------
h = read('wheel.html')
anc, a0, a1, adump = block(h, 'ANCESTORS')
if any(v.get('pid') == 'P670' for v in anc.values()):
    print('already done'); sys.exit(0)
assert anc['64']['pid'] == 'P044', 'entry 64 is not P044'

new = {}
for k, v in anc.items():
    n = int(k)
    if n > 64 and in_sub(n, 64):
        m = moved(n)
        r = P[v['pid']]
        assert int(r['Ahnentafel number (1 = Clint)']) == m, (v['pid'], m)
        v = dict(v, ahn=m, gen=int(r['Generation (1 = home generation)']),
                 rel=r['Relationship to the home generation'])
        new[str(m)] = v
    elif n == 64:
        continue
    else:
        new[k] = v

for v in new.values():
    if v.get('notes', '').endswith(DOUBT.strip()):
        v['notes'] = v['notes'].replace(DOUBT, '').replace(DOUBT.strip(), '').strip()
assert not any('may belong to another family' in json.dumps(v) for v in new.values())

base = {k: anc['64'][k] for k in ('private', 'branch', 'country', 'countryDisplay', 'burial',
                                  'emigrationYear', 'occupation', 'military', 'images')}
new['64'] = dict(base, ahn=64, gen=7, pid='P670', name='Andrew Harris', given='Andrew',
                 surname='Harris', otherNames='', sex='M',
                 rel=P['P670']['Relationship to the home generation'],
                 lifespan='1796 – 1845', birthDate='about 1796', birthPlace='Kentucky',
                 deathDate='before 1845', deathPlace='', ageAtDeath=None,
                 uncertainty='Probable',
                 proofNote=('His father Jones Harris\'s will (Franklin County, Indiana, '
                            '1845) shares the estate among Jones\'s children and "Andrew Harris\'s '
                            'heirs", the way a son\'s share passes to his children after he has '
                            'died. The will does not say "my son Andrew".'),
                 source=('Will of Jones Harris Sen., Franklin County, Indiana, 1845 (image from '
                         'FamilySearch); Butler County, Ohio, marriage records, 1823'),
                 notes=('Married Ann Jennings in Butler County, Ohio, on 20 Dec 1823. He had died '
                        'by Christmas Day 1845, when his father wrote his will.'),
                 life=[['Born', 'about 1796', 'KENTUCKY'],
                       ['Married', '20 Dec 1823', 'BUTLER_CO_OH']],
                 src=WILL + [MARR])
new['128'] = dict(base, ahn=128, gen=8, pid='P671', name='Jones Harris', given='Jones',
                  surname='Harris', otherNames='Jones Harris Sen.', sex='M',
                  rel=P['P671']['Relationship to the home generation'],
                  lifespan='1764 – 1847', birthDate='1764',
                  birthPlace='Hopewell, Cumberland County, New Jersey',
                  deathDate='before 1847', deathPlace='Franklin County, Indiana',
                  ageAtDeath=None, uncertainty='Working Theory',
                  proofNote=('Unproven: the link to parents comes from John Harris\'s family tree '
                             'on Ancestry and no record has been seen yet.'),
                  source='Will of Jones Harris Sen., Franklin County, Indiana, 1845 (image from FamilySearch)',
                  notes=('Wrote his will in Franklin County, Indiana, on Christmas Day 1845 and '
                         'signed it with his mark. ' + JONES_LINE),
                  life=[['Born', '1764', 'HOPEWELL_CUMB'],
                        ['Died', 'before 1847', 'FRANKLIN_CO_IN']],
                  src=list(WILL))
# Leonard B.'s "How sure" text: the old open question named the 1765 Andrew
lb = new['32']
assert lb['pid'] == 'P030' and 'Andrew (born 1765)' in lb['proofNote']
lb['proofNote'] = ('His father Andrew Harris is named in two records: the will of Jones Harris '
                   '(Franklin County, Indiana, 1845) leaves a share to "Andrew Harris\'s heirs, '
                   'Leonard P. Harris, Mary Smith and younger sister name not known", and '
                   'Leonard\'s 1900 death register and burial card give his parents as "Andrew & '
                   'Susan Harris". The family tree has Ann Jennings as his mother; she married '
                   'Andrew on 20 Dec 1823, and Leonard\'s own mother was probably Susan.')
new = dict(sorted(new.items(), key=lambda kv: int(kv[0])))

fam, f0, f1, fdump = block(h, 'FAMILY')
fnew = {}
def fix_refs(v):
    out = {}
    for g, lst in v.items():
        if isinstance(lst, list):
            out[g] = [dict(x, a=moved(x['a'])) if isinstance(x, dict) and 'a' in x and x['a'] > 64
                      and in_sub(x['a'], 64) else x for x in lst]
        else:
            out[g] = lst
    return out
for k, v in fam.items():
    n = int(k)
    if n > 64 and in_sub(n, 64):
        fnew[str(moved(n))] = fix_refs(v)
    elif n == 64:
        continue
    else:
        fnew[k] = fix_refs(v)
old64 = fam['64']
will_kids = [{'n': 'William Harris', 'y': ''}, {'n': 'Lewis Harris', 'y': ''},
             {'n': 'Silas Harris', 'y': ''}, {'n': 'Joshua Harris', 'y': ''},
             {'n': 'Margaret Meeker', 'y': ''}]
fnew['64'] = {'s': will_kids, 'k': old64['k']}
# Jones's brothers and sisters: the tree's children of Silas, without Jones himself and
# without the tree's second copy of Andrew (b. 1765)
silas = fnew['256']
kids, seen_andrew = [], False
for x in silas['k']:
    if x['n'] == 'Andrew Harris' and x.get('y') == '1765–1841':
        if seen_andrew:
            continue
        seen_andrew = True
        x = {kk: vv for kk, vv in x.items() if kk != 'a'}
    if x['n'] == 'Jones Harris':
        x = dict(x, a=128)
    kids.append(x)
silas['k'] = kids
fnew['128'] = {'s': [x for x in kids if x['n'] != 'Jones Harris'],
               'k': [{'n': 'Andrew Harris', 'y': '1796–1845', 'a': 64}] + will_kids}
fnew = dict(sorted(fnew.items(), key=lambda kv: int(kv[0])))

src, s0, s1, sdump = block(h, 'SRC')
for k in WILL:
    src[k]['pp'] = [['Andrew Harris', 'P670'], ['Leonard B. Harris', 'P030'], ['Jones Harris', 'P671']]
src[MARR]['pp'] = [['Andrew Harris', 'P670'], ['Ann Jennings', 'P045']]

pl, p0, p1, pdump = block(h, 'PLACES')
pl.setdefault('FRANKLIN_CO_IN', {'n': 'Franklin County, Indiana', 'lat': 39.41, 'lon': -85.06})

parts = sorted([(a0, a1, adump(new)), (f0, f1, fdump(fnew)), (s0, s1, sdump(src)), (p0, p1, pdump(pl))])
out, last = [], 0
for st, en, txt in parts:
    out.append(h[last:st]); out.append(txt); last = en
out.append(h[last:])
write('wheel.html', ''.join(out))

# ---------- Calendar, home data, StoryMap ----------
for page in ('calendar.html', 'calendar-data.js'):
    s = read(page)
    s = once(s, '"p":[["Andrew Harris","P044"],["Ann Jennings","P045"]]',
             '"p":[["Andrew Harris","P670"],["Ann Jennings","P045"]]', page + ' marriage')
    for ev in ('{"m":0,"d":0,"y":1765,"e":"Birth","p":[["Andrew Harris","P044"]],"pl":"Stow Creek, Cumberland County, New Jersey","b":"harris","t":""}',
               '{"m":0,"d":0,"y":1841,"e":"Death","p":[["Andrew Harris","P044"]],"pl":"Ohio","b":"harris","t":""}'):
        if ev in s:
            s = once(s, ev + ',', '', page + ' P044 event') if ev + ',' in s else once(s, ',' + ev, '', page + ' P044 event')
    assert '"P044"' not in s, page
    write(page, s)

s = read('storymap.html')
s = once(s, '"pp": [["Andrew Harris", "P044"], ["Ann Jennings", "P045"]]',
         '"pp": [["Andrew Harris", "P670"], ["Ann Jennings", "P045"]]', 'storymap marriage')
assert '"P044"' not in s  # file names keep P044 (never renamed)
write('storymap.html', s)

# ---------- Share a photo, Add a date: the name lists ----------
for page in ('share.html', 'add-date.html'):
    s = read(page)
    s = once(s, '["P044","Andrew Harris","1765 – 1841","harris","",7]',
             '["P670","Andrew Harris","1796 – 1845","harris","",7]', page + ' P044')
    s = once(s, '["P062","Margaret Jones","1741 – 1808","harris","",8]',
             '["P671","Jones Harris","1764 – 1847","harris","Jones Harris Sen.",8],'
             '["P062","Margaret Jones","1741 – 1808","harris","",9]', page + ' P062')
    s = once(s, '["P061","Silas Harris","1733 – 1820","harris","",8]',
             '["P061","Silas Harris","1733 – 1820","harris","",9]', page + ' P061')
    s = once(s, '["P078","Samuel Harris Sr.","1697 – 1775","harris","",9]',
             '["P078","Samuel Harris Sr.","1697 – 1775","harris","",10]', page + ' P078')
    s = once(s, '["P079","Sara Johnson","1697 – 1761","harris","Sarah Johnson",9]',
             '["P079","Sara Johnson","1697 – 1761","harris","Sarah Johnson",10]', page + ' P079')
    write(page, s)
print('done: Wheel', len(new), 'entries; FAMILY', len(fnew))
