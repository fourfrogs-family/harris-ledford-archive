#!/usr/bin/env python3
"""Copy and evidence fixes from the 25 Dec 2026 review of Clint's site (wording and facts graded by the Research Desk).
  1. The 1761 marriage licence is a licence, not a wedding, and no longer says which wife the 1773 will names.
     The licence date is not shown as a date of death.
  2. The 1757 church list: the title leads with Samuel Harris, and the year is said once.
  3. A birthplace that rests on nothing but a tree entry comes off the map and the calendar (P015).
  4. Sarah Lunsford born in 1876 is William's daughter, not the older Sarah on the Wheel, so she stays plain.
     "Sallie Gibson of Hyden" and "Sally Gibson of Big Creek" are an open question, so neither opens a person's card.
  5. Three names shown in capitals read like the others.
  6. Every photo and record caption names its person instead of opening with "She" or "He".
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
# 6: a caption reads on its own, so it names the person ("who is 'She'?", Halley, 25 Dec 2026).
CAPTIONS = [
 ('Three generations.', 'Leonard B. Harris, his son Winfield Scott Harris and his grandson Leonard Stenson Harris.'),
 ('Three generations (restored copy).', 'Leonard B. Harris, his son Winfield Scott Harris and his grandson Leonard Stenson Harris (restored copy).'),
 ('At the Frontier Nursing Service outpost on Red Bird in Clay County, Kentucky, which he helped build.', 'Taylor Ledford at the Frontier Nursing Service outpost on Red Bird in Clay County, Kentucky, which he helped build.'),
 ('Taken in their front yard.', 'Bertha Burns and Tommy Ledford in their front yard.'),
 ('She grew up in Cincinnati and married Leonard B. Harris on 29 October 1849.', 'Deborah Jennings grew up in Cincinnati, Ohio, and married Leonard B. Harris on 29 October 1849.'),
 ('Father of Winfield Scott Harris.', 'Leonard B. Harris was the father of Winfield Scott Harris.'),
 ('He is at the far left. The others are not named.', 'Leonard Stenson Harris is at the far left. The others are not named.'),
 ('The others are not named.', 'Rose Harris and Bud Harris are in this picture. The others are not named.'),
 ('Of Hopewell Township, Cumberland County, New Jersey. Copied from the Silas Harris family history book.', 'Samuel Harris of Hopewell Township, Cumberland County, New Jersey. Copied from the Silas Harris family history book.'),
 ('Copied from the Silas Harris family history book, with its spelling kept', 'The will of Silas Harris, copied from the Silas Harris family history book with its spelling kept'),
 ('His estate is shared among Joshua Harris', 'The estate of Jones Harris is shared among Joshua Harris'),
 ('Gives his parents as Andrew and Susan Harris.', 'The burial record of Leonard B. Harris gives his parents as Andrew and Susan Harris.'),
 ('A notice the family wrote after her party at', 'A notice the family wrote after Lucy Lunsford’s party at'),
 ('Given by Lucy Brewer Lunsford to her daughter Margaret Harris.', 'Lucy Brewer Lunsford’s sketch of her parents, which she gave to her daughter Margaret Harris.'),
 ('New Jersey. Samuel leaves land to his sons', 'New Jersey. Samuel Harris leaves land to his sons'),
 ('Mill Creek Township, Ohio. Leonard B., 37, a farmer', 'Mill Creek Township, Ohio. Leonard B. Harris, 37, a farmer'),
 ('Stinson. John, 42, a farmer', 'Stinson. John Stenson, 42, a farmer'),
 ('Cumminsville. Leonard, 47, a farmer', 'Cumminsville. Leonard B. Harris, 47, a farmer'),
 ('Brewer. Howell, 59, born', 'Brewer. Howell Brewer, 59, born'),
 ('Winton Place, Ohio. Leonard B., 56,', 'Winton Place, Ohio. Leonard B. Harris, 56,'),
 ('Burnes. Perry A., 51,', 'Burnes. Perry Burns, 51,'),
 ('Ohio. Henry, a blacksmith', 'Ohio. Henry Stockmann, a blacksmith'),
 ('Joseph, 36, a farmer, his wife', 'Joseph Brewer, 36, a farmer, his wife'),
 ('Ohio. Leonard, 27, a farmer', 'Ohio. Leonard S. Harris, 27, a farmer'),
 ('ward 26. Leonard S., 36, a dairyman', 'ward 26. Leonard S. Harris, 36, a dairyman'),
 ('Kentucky. Taylor, 39, a farmer', 'Kentucky. Taylor Ledford, 39, a farmer'),
 ('Ohio. John, 45, working', 'Ohio. John Lunsford, 45, working'),
 ('Leonard, 47, a dairyman, with Rose', 'Leonard S. Harris, 47, a dairyman, with Rose'),
 ('Kentucky. Thomas, 29, a farmer', 'Kentucky. Thomas Ledford, 29, a farmer'),
]
for f in WHEELS + ['album-records-data.js', 'storymap.html', 'mysteries.html', 'discoveries.html', 'whole-family-data.js', 'tools/whats_new_snapshot.json', 'tools/mysteries/solve-data.json']:
    s = rd(f)
    for a, b in CAPTIONS: s = re.sub(('' if '. ' in a[:32] and not a.startswith(('He is', 'Of ')) else '(?<=")') + re.escape(a), lambda m: b, s)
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
PLAIN = ['Sarah Lunsford, born in December 1876', 'Sallie Gibson of Hyden', 'Sally Gibson who lived at Hyden', 'Sally Gibson of Big Creek', 'Sallie of Hyden', 'Sally of Big Creek']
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
