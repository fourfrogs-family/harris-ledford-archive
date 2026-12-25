#!/usr/bin/env python3
"""Copy and evidence fixes from the 25 Dec 2026 review of Clint's site (wording and facts graded by the Research Desk).
  1. The 1761 marriage licence is a licence, not a wedding, and no longer says which wife the 1773 will names.
     The licence date is not shown as a date of death.
  2. The 1757 church list: the title leads with Samuel Harris, and the year is said once.
  3. A birthplace that rests on nothing but a tree entry comes off the map and the calendar (P015).
  4. "Sallie Gibson of Hyden" and "Sally Gibson of Big Creek" are an open question, so neither opens a person's card.
  5. Three names shown in capitals read like the others.
Run before linker_25dec.py. Idempotent.   [--check]"""
import glob, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
F = {}
def rd(f):
    if f not in F: s = open(f, encoding='utf-8').read(); F[f] = [s, s]
    return F[f][1]
def wr(f, s): F[f][1] = s
WHEELS = [f for f in glob.glob('wheel*.html')]
# 1 + 2: exact wording, everywhere it appears
SWAP = [
 ('Samuel Harris of Cumberland County and Rachel Hood of Cumberland County, 25 August 1761. Rachel is the wife named in his will.',
  'Samuel Harris and Rachel Hood, both of Cumberland County, 25 August 1761. Samuel’s 1773 will leaves his mare and cattle to his wife Rachel, but doesn’t give her maiden name.'),
 ('"Married","25 August 1761","CUMBERLAND_CO_NJ"', '"Marriage licence","25 August 1761","CUMBERLAND_CO_NJ"'),
 ('Marriage · 25 August 1761', 'Marriage licence · 25 August 1761'),
 ('Cohansey Baptist Church members, 1757', 'Samuel Harris, deacon at Cohansey'),
 ('A typed copy of the church book. Samuel Harris is listed as a deacon of the church at Cohansey, New Jersey, in January 1757.',
  'A typed copy of the church book lists Samuel Harris as a deacon of the church at Cohansey, New Jersey.'),
 ('"m":"25 Aug 1761, Cumberland, NJ"', '"m":"marriage licence, 25 Aug 1761, Cumberland, NJ"'),
 ('"d":["25 Aug 1761","Cumberland, Cumberland, New Jersey"],"y":"1701–1761"', '"y":"born 1701"'),
]
for f in WHEELS + ['album-records-data.js', 'storymap.html', 'whole-family-data.js', 'tools/whats_new_snapshot.json']:
    s = rd(f)
    for a, b in SWAP: s = s.replace(a, b)
    wr(f, s)
# names in the case a person writes them; the spelling stays as recorded
for f in sorted(glob.glob('*.js') + glob.glob('*.html')):
    s = rd(f)
    for a, b in [('GEORGE Hill(s)', 'George Hill(s)'), ('MARY (Simonds)', 'Mary (Simonds)'), ('TABETHA HARRIS', 'Tabetha Harris')]: s = s.replace(a, b)
    wr(f, s)
def cut(f, rx, by='', must=False):
    s = rd(f); t, n = re.subn(rx, by, s, flags=re.S)
    wr(f, t)
# 3: P015
for f in WHEELS:
    s = rd(f); i = s.find('"pid":"P015"')
    while i >= 0:
        j = s.find('"pid":"P016"', i); j = j if j > 0 else i + 3000
        e = s[i:j].replace('"birthPlace":"New York"', '"birthPlace":""').replace('["Born","7 March 1898","NEW_YORK"]', '["Born","7 March 1898",""]')
        s = s[:i] + e + s[j:]; i = s.find('"pid":"P015"', i + 10)
    wr(f, s)
cut('storymap.html', r'\{"id":"NEW_YORK","n":"New York".*?"s":\d+\},(?=\{"id")')
cut('places.html', r'"NEW_YORK":\{"n":"New York","a":"".*?"to":\[\]\},(?=")')
cut('places.html', r'"pl":\["NEW_YORK","LESLIE_CO"\]', '"pl":["LESLIE_CO"]')
cut('places.html', r'(Sally Davidson West West )\s*New York ', r'\1')
cut('map-explore-data.js', r'\{"id":"x-born:NEW_YORK","group".*?"b":"gibson"\}\]\},')
for f in ('clint-birthplaces-1812.js', 'clint-birthplaces-1812b.js'):
    cut(f, r'(\["P015","Sally Davidson West",\["gibson"\],4,)\["New York",42\.9,-75\.5,"state"\]', r'\1null')
for f in ('calendar-data.js', 'calendar.html'):
    cut(f, r'(\[\["Sally Davidson West","P015"\]\],"pl":)"New York"', r'\1""')
cut('calendar.html', r'"New York":\["NEW_YORK","gibson"\],')
cut('discoveries.html', r'\["New York","NEW_YORK",\["gibson"\]\],')
cut('discoveries.html', r'"new york":\["NEW_YORK","gibson"\],')
cut('whole-family-data.js', r'("n":"Sally Davidson West","sx":"F","b":\["7 March 1898",)"New York"', r'\1""')
# 4: the open question keeps both names plain
PLAIN = ['Sallie Gibson of Hyden', 'Sally Gibson who lived at Hyden', 'Sally Gibson of Big Creek', 'Sallie of Hyden', 'Sally of Big Creek']
s = rd('discoveries.html')
s = re.sub(r'/\*NAME-PLAIN\*/\[.*?\]/\*NAME-PLAIN-END\*/', lambda m: '/*NAME-PLAIN*/' + json.dumps(PLAIN) + '/*NAME-PLAIN-END*/', s)
NEW = "    if (SP_PLAIN.some(function (x) { return t.substr(s, x.length) === x; })) return true;   // COPY-PASS-25DEC: an open question stays plain\n"
for f in ('discoveries.html', 'ff-linker.js'):
    if f != 'discoveries.html': s = rd(f)
    if NEW not in s:
        k = re.search(r'  function spSkip\(t, s, f, p\) \{[^\n]*\n', s); assert k, f; s = s[:k.end()] + NEW + s[k.end():]
    wr(f, s)
s = rd('papers-data.js')
for i in ('page-1317390040', 'page-1317415283'):
    k = re.search(r'"id":\s*"%s"' % i, s).start(); a = s.rindex('{', 0, k); d, n = json.JSONDecoder().raw_decode(s[a:]); e = s[a:a + n]
    e = re.sub(r'\[\s*"(Sall(?:ie|y) Gibson)"\s*,\s*"P015"\s*\]', r'["\1", ""]', e); s = s[:a] + e + s[a + n:]
wr('papers-data.js', s)
bad = []
for f, (a, b) in F.items():
    if a != b:
        bad.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(b)
print('up to date' if not bad else ('would change ' if CHECK else 'updated ') + ', '.join(re.sub(r'wheel-[0-9a-f]{8,}', 'wheel*', f) for f in bad)); sys.exit(bool(bad and CHECK))
