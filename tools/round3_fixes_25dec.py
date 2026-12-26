#!/usr/bin/env python3
"""Round 3 fixes from the Christmas release review (25 Dec 2026). Idempotent.   python3 tools/round3_fixes_25dec.py [--check]
  papers-data.js         A held entry carries no year either.
  whole-family-data.js   Each person is described by their own parents, spouse or children, never by how they are related to
                         one viewer (Halley, 13 Dec). Run again after tools/whole_family_gedcom.py.
  album-records-data.js  Five records that were only on StoryMap are in Family records too (the album tool reads the Wheel's
                         sources, and these are not on a card). Run again after tools/album_records_13dec.py.
  storymap.html          The 1848 Nottingham directory names two John Stensons, so the caption no longer links the name to one.
                         Map layers 1.8.3 (brand PR 200, publish that first): Play works with only places picked.
Afterwards run tools/version_tags.py and tools/secret_share.py pages."""
import json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
DEC = json.JSONDecoder()
RECORDS = {   # file on StoryMap -> group in Family records, word shown on the card
    'img-xw6kjau8q7.jpg': ('census', 'Census'), 'img-qmis22vnki.jpg': ('census', 'Census'), 'img-d654c7n9dq.jpg': ('bmd', 'Marriage'),
    'img-s8sf2izb2q.jpg': ('other', 'Record'), 'img-8brmsfzyuz.jpg': ('other', 'Record')}
PAIR = ('Two shoemakers named John Stenson are listed', 'Two John Stensons, both shoemakers, are listed')   # two men, so the name links to neither
changed = []


def rd(f): return open(f, encoding='utf-8').read()


def wr(f, old, new):
    if new != old:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(new)


def held(s):
    out, at = [], 0
    for m in re.finditer(r'"privacyHold":\s*true', s):
        a = s.rindex('{', 0, m.start()); d, z = DEC.raw_decode(s[a:])
        if d.get('y') is not None: out += [s[at:a], json.dumps(dict(d, y=None))]; at = a + z
    return ''.join(out) + s[at:]


def family(s):
    i = s.index('{', s.index('FF_WHOLE_FAMILY')); d, z = DEC.raw_decode(s[i:]); by = {p['id']: p for p in d['people']}
    names = lambda ids: ' and '.join(by[k]['n'] for k in ids if k in by)
    for p in d['people']:
        up, wed, kids = names(p['p']), names([x['i'] for x in p['sp']][:1]), names(p['k'][:1])
        p['r'] = 'Child of ' + up if up else 'Married to ' + wed if wed else 'Parent of ' + kids if kids else 'In the family tree'
    return s[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[i + z:]


ROBERT = 'with a third Stenson shoemaker, Robert, on Tollhouse Hill.'
WHICH = " The page doesn't show which John belongs to this family."


def pair(s): return s.replace(*PAIR).replace(ROBERT + WHICH, ROBERT).replace(ROBERT, ROBERT + WHICH).replace('map-layers-1.8.2.js', 'map-layers-1.8.3.js')


def records(s):
    s = pair(s)
    story, i = rd('storymap.html'), s.index('[', s.index('FF_RECORDS = ')); L, z = DEC.raw_decode(s[i:]); have = {r['f'].split('/')[-1] for r in L}
    lines = s[i:i + z].split('\n')
    assert len(lines) == len(L) + 2, 'one record per line'
    rows = [(r, t.rstrip(',')) for r, t in zip(L, lines[1:-1])]
    for f, (kind, word) in RECORDS.items():
        if f in have: continue
        x, _ = DEC.raw_decode(story[story.rindex('{', 0, story.index('"f": "%s"' % f)):])
        r = {'f': './images/' + f, 'th': './images/thumbs/' + f, 't': x['t'], 'c': pair(x['c']), 'sx': x['sx'], 'y': x['y'], 'yl': x['kd'], 'pl': '',
             'bs': x['b'], 'pp': [q + [x['b'][0]] for q in x['pp']], 'kind': kind, 'k': word}
        n = next((k for k, (o, _) in enumerate(rows) if o['y'] is None or o['y'] > r['y']), len(rows))
        rows.insert(n, (r, '  ' + json.dumps(r, ensure_ascii=False)))
        if not CHECK and not os.path.exists(r['th'][2:]):
            from PIL import Image
            im = Image.open('images/' + f).convert('RGB'); im.thumbnail((360, 360)); im.save(r['th'][2:], quality=80, optimize=True)
    return s[:i] + '[\n' + ',\n'.join(t for _, t in rows) + '\n]' + s[i + z:]


for f, fn in (('papers-data.js', held), ('whole-family-data.js', family), ('album-records-data.js', records), ('storymap.html', pair)):
    s = rd(f); wr(f, s, fn(s))
print('changed: ' + ', '.join(changed) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)
