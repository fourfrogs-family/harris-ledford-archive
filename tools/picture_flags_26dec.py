#!/usr/bin/env python3
"""Clint's pictures: the four Desk data flags, settled by the Research frog (26 Dec 2026). Idempotent.
     python3 tools/picture_flags_26dec.py [--check]
Source: captions-26dec/clint-picture-flags-settled-v1.md (project folder).
  1. Six pictures lose a year that no source gives (Images!D blank, Ancestry title has none). If a record later dates
     one, put the year back with that source. Carl Ledford's portrait also loses the Wheel's "gy": 1964.
  2. The two Harry Barnett pictures were numbered the wrong way round: img-bia9gu6n7h is 2 of 2, img-ykz3hqcdei 1 of 2.
  3. img-q47nqmf4yz shows Leonard with two women: "Leonard Stenson Harris with two women, 1930s" (no "unnamed" in a title).
  4. Samuel Harris Sr. (P078) was born in 1696, year only, place unknown: the printed Cumberland County Genealogical
     Data (p79) gives 1696, which fits the stone's "77th year" in January 1773 (Desk PASS, sheet People P078 written).
     John Carl Harris's tree gives 8 June 1697 at Fairfield, Connecticut; that stays in whole-family-data.js and on the
     tree-marked Calendar and map stops, and becomes one record row on the samuel-harris-stone mystery.
Run after the data builders and context_captions; then linker, version_tags, secret_share pages."""
import glob, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
DEC = json.JSONDecoder()
NOYEAR = ['img-2ww9wgy2d4.jpg', 'img-3xni7thehr.jpg', 'img-xqvgtjt3g5.jpg', 'img-yin35dkfjx.jpg', 'img-3wdexra6b5.jpg', 'img-4i5zbr8jt9.jpg']
BADYEAR = {'img-2ww9wgy2d4.jpg': '1917', 'img-3xni7thehr.jpg': '1919', 'img-xqvgtjt3g5.jpg': '1918', 'img-yin35dkfjx.jpg': '1969',
           'img-3wdexra6b5.jpg': '1732', 'img-4i5zbr8jt9.jpg': '1853'}
NUM = {'img-bia9gu6n7h.jpg': '(2 of 2)', 'img-ykz3hqcdei.jpg': '(1 of 2)'}
OLD_T, NEW_T = 'Leonard Stenson Harris with an unnamed companion', 'Leonard Stenson Harris with two women, 1930s'
changed = []
TRIALS = sorted(glob.glob('*trial*.html'))


def objects(s, f):   # the innermost object holding this picture's file name as a value
    out = set()
    for m in re.finditer(r'"(?:\./)?(?:images/)?%s"' % re.escape(f), s):
        a = m.start()
        while True:
            a = s.rfind('{', 0, a)
            if a < 0: break
            try: _, z = DEC.raw_decode(s[a:])
            except ValueError: continue
            if a + z >= m.end(): out.add((a, a + z)); break
    return sorted(out, reverse=True)


def fix(o, f):
    if f in BADYEAR:
        y = BADYEAR[f]
        o = re.sub(r'"y": ?%s\b' % y, lambda m: m[0].split(':')[0] + (': null' if ': ' in m[0] else ':null'), o)
        o = re.sub(r'("(?:hk|kd|yl|year)": ?")([^"]*?)(?: · )?%s(")' % y, lambda m: m[1] + m[2] + m[3], o)
        o = re.sub(r'"(?:kd|yl|year)": ?"%s"' % y, lambda m: m[0].replace(y, ''), o)
        if f == 'img-yin35dkfjx.jpg': o = re.sub(r',\s*"gy": ?1964', '', o)
    if f in NUM:
        o = re.sub(r'\((?:1|2) of 2\)', NUM[f], o)
    return o


# 4. Samuel Harris Sr. (P078): born 1696, year only
P78 = [
    # the Calendar keeps the tree's day, marked as the tree's (like the other tree-only dates)
    (r'(\{"m":6,"d":8,"y":1697,"e":"Birth","p":\[\["Samuel Harris Sr\.","P078"\]\],"pl":"Fairfield, Connecticut","b":"harris","t":"")\}',
     r'\1,"q":"From a family tree, no other sources"}'),
    (r'(\["P078", ?"Samuel Harris Sr\.", ?")1697( ?– ?1773)', r'\g<1>1696\2'),
    (r'(\["P078","Samuel Harris Sr\.","1696–1773","harris",)1697', r'\g<1>1696'),
    (r'(\{"id":"P078","n":"Samuel Harris Sr\.","a":512,"b":"harris","y":")1697', r'\g<1>1696'),
    (r'(\{"id":"P078","n":"Samuel Harris Sr\.","l":")1697( – 1773"[^{}]*? )1697( – 1773)', r'\g<1>1696\g<2>1696\3'),
    (r'(\{"id":"P078","n":"Samuel Harris Sr\.","l":")1697', r'\g<1>1696'),
    (r'("u":"wheel\.html\?person=P078","w":[\d.]+,"y":")1697', r'\g<1>1696'),
    (r'("id":"P078","n":"Samuel Harris Sr\.","f":"Samuel","s":"M","br":"harris","g":10,"c":"United States","u":"unproven","b":)\{"y":1697,"q":"","t":"8 June 1697","m":6,"d":8\}', r'\g<1>{"y":1696,"q":"","t":"1696"}'),
    # no birth day, so no birth season; his age at Silas's birth follows the year
    (r'("id":"P078","n":"Samuel Harris Sr\.",[^{}]*?"b":\{"y":1696,"q":"","t":"1696"\}),"z":\[2,\[2,3\]\]', r'\1'),
    (r'("id":"P078","n":"Samuel Harris Sr\.",(?:[^{}]|\{[^{}]*\})*?"ev":\[\[)36(,"child",1733,"had Silas Harris")', r'\g<1>37\2'),
    (r'("n":"Samuel Harris Sr\.","f":"Samuel","bs":\["harris"\],"br":"harris","b":)\{"y":1697,"q":"","m":6,"d":8\}', r'\g<1>{"y":1696,"q":""}'),
]
W78 = [('"lifespan":"1697 – 1773"', '"lifespan":"1696 – 1773"'), ('"birthDate":"8 June 1697"', '"birthDate":"1696"'),
       ('"birthPlace":"Fairfield, Connecticut"', '"birthPlace":""'), ('["Born","8 June 1697","FAIRFIELD_CT"]', '["Born","1696",""]'),
       ('"ageAtDeath":75', '"ageAtDeath":76')]
NOTE78 = ' A printed book of Cumberland County families gives his birth as 1696. John Carl Harris\'s family tree gives 8 June 1697 at Fairfield, Connecticut.'
TREE_LI = ('<li><span class="rec"><span class="rec-tx"><b>John Carl Harris\'s family tree</b>Gives 8 June 1697 at Fairfield, Connecticut.'
           '</span></span></li>')


def samuel(p, s):
    if p.startswith('wheel') and p.endswith('.html'):
        m = re.search(r'\{"ahn":\d+,"gen":\d+,"pid":"P078"', s)
        if m:
            _, z = DEC.raw_decode(s[m.start():]); o = s[m.start():m.start() + z]
            for a, b in W78: o = o.replace(a, b)
            if NOTE78.strip() not in o:
                o = re.sub(r'"notes":"((?:[^"\\]|\\.)*)"', lambda q: '"notes":"' + q[1] + NOTE78 + '"', o, count=1)
            s = s[:m.start()] + o + s[m.start() + z:]
    if p == 'mysteries.html':
        i = s.find('id="samuel-harris-stone"'); j = s.find('</ul>', s.find('<ul class="src">', i))
        if i > 0 and 'family tree</b>Gives 8 June 1697' not in s[i:j]: s = s[:j] + TREE_LI + s[j:]
    for a, b in P78: s = re.sub(a, b, s)
    return s


# 5. Linda (Dolly) Johnson Brewer (P023) died 19 February 1953: her headstone and her daughter Lucy's account (about 1975)
#    agree; the family tree and the Find a Grave index give 19 January (Desk PASS, sheet written). The mystery moves to
#    "What seems likely" in the Desk's wording, with Lucy's account as a record row.
P23 = [
    (r'(\{"m":)1(,"d":19,"y":1953,"e":"Death","p":\[\["Linda \(Dolly\) Johnson","P023"\]\])', r'\g<1>2\2'),
    (r'(\{"y":1953,"m":)1(,"d":19,"e":"Death","p":\[\["Linda \(Dolly\) Johnson","P023"\]\])', r'\g<1>2\2'),
    (r'("id":"P023","n":"Linda \(Dolly\) Johnson",(?:[^{}]|\{[^{}]*\})*?"d":\{"y":1953,"q":"","t":")19 January 1953","m":1,', r'\g<1>19 February 1953","m":2,'),
    (r'("n":"Linda \(Dolly\) Johnson","f":"Linda",(?:[^{}]|\{[^{}]*\})*?"d":\{"y":1953,"q":"","m":)1(,"d":19\})', r'\g<1>2\2'),
]
W23 = [('"deathDate":"19 January 1953"', '"deathDate":"19 February 1953"'), ('["Died","19 January 1953"', '["Died","19 February 1953"')]
NOTE23 = "Her headstone and her daughter Lucy's account of the family, written down about 1975, give 19 February 1953. The family tree gives 19 January."
SEE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg>')
LUCY_LI = ('<li><button type="button" class="rec" data-ev="1"><span class="rec-img"><img src="./images/thumbs/img-wnjhpvu8rt.jpg" alt="" loading="lazy" /></span>'
           '<span class="rec-tx"><b>Her daughter Lucy\'s account, about 1975</b>Lucy Brewer Lunsford\'s sketch of her parents gives 19 February 1953.'
           '<span class="rec-see">' + SEE + ' See it</span></span></button></li>')
LUCY_EV = {'f': './images/img-wnjhpvu8rt.jpg', 't': 'Joseph and Dolly Johnson Brewer: a sketch by their daughter Lucy', 'k': 'Family Story', 'kd': 'about 1975',
           'c': 'Lucy Brewer Lunsford’s sketch of her parents, written down about 1975. It gives her mother’s death as 19 February 1953.',
           'sx': "Text shared on Ancestry by member StaceyBrewer79, 2008; saved to John Carl Harris's family tree.",
           'pp': [['Lucy Ellen Brewer', 'P011'], ['Linda (Dolly) Johnson', 'P023'], ['Joseph Brewer', 'P022']]}
OLD_INF = re.compile(r'<h3>What we don&#x27;t know</h3><p class="inf">Her stone says 19 February\.[^<]*</p>')
NEW_INF = ('<h3>What seems likely</h3><p class="inf">19 February 1953. Her headstone at Birch Lick says so, and so does her daughter Lucy\'s account '
           'of the family, written down about 1975.</p><p class="inf inf-alt"><b>Against it:</b> The family tree and the Find a Grave index give '
           '19 January 1953. No death certificate or 1953 notice has been found.</p>')


def dolly(p, s):
    if p.startswith('wheel') and p.endswith('.html') and 'trial' not in p:
        m = re.search(r'\{"ahn":\d+,"gen":\d+,"pid":"P023"', s)
        if m:
            _, z = DEC.raw_decode(s[m.start():]); o = s[m.start():m.start() + z]
            for a, b in W23: o = o.replace(a, b)
            if NOTE23 not in o:
                o = re.sub(r'"notes":"((?:[^"\\]|\\.)*)"', lambda q: '"notes":"' + (q[1] + ' ' if q[1] else '') + NOTE23.replace("'", "'") + '"', o, count=1)
            s = s[:m.start()] + o + s[m.start() + z:]
    if p == 'mysteries.html':
        i = s.find('id="linda-brewer-death"')
        if i > 0:
            j = s.find('</details></li>', i); b = s[i:j]
            b = OLD_INF.sub(lambda _: NEW_INF, b)
            if 'img-wnjhpvu8rt' not in b:
                k = b.find('</ul>', b.find('<ul class="src">'))
                fam = b.find('<li><span class="rec"><span class="rec-tx"><b>Family tree and Find a Grave</b>')
                at = fam if 0 < fam < k else k
                b = b[:at] + LUCY_LI + b[at:]
                m = re.search(r'(<script type="application/json" class="my-data">)(.*?)(</script>)', b, re.S)
                d = json.loads(m[2].replace('<\\/', '</')); d['ev'].append(LUCY_EV)
                b = b[:m.start(2)] + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + b[m.end(2):]
            s = s[:i] + b + s[j:]
    for a, b in P23: s = re.sub(a, b, s)
    return s


files = [p for p in sorted(set(glob.glob('*.html') + glob.glob('*.js'))) if 'trial' not in p and p != 'whole-family-data.js']
for p in files:
    s0 = s = open(p, encoding='utf-8').read()
    for f in NOYEAR + list(NUM):
        if f not in s: continue
        for a, z in objects(s, f):
            s = s[:a] + fix(s[a:z], f) + s[z:]
    s = s.replace(OLD_T, NEW_T)
    s = samuel(p, s)
    s = dolly(p, s)
    if s != s0:
        changed.append(p)
        if not CHECK: open(p, 'w', encoding='utf-8').write(s)
for p in TRIALS:   # old trial pages (not linked): the title only
    s0 = open(p, encoding='utf-8').read(); s = s0.replace(OLD_T, NEW_T)
    if s != s0:
        changed.append(p)
        if not CHECK: open(p, 'w', encoding='utf-8').write(s)
# the title also lives in the data sources the builders read
for p in ['tools/context_captions.json', 'tools/desk-captions-26dec.json', 'tools/whats_new_snapshot.json']:
    if not os.path.exists(p): continue
    s0 = open(p, encoding='utf-8').read(); s = s0.replace(OLD_T, NEW_T)
    if s != s0:
        changed.append(p)
        if not CHECK: open(p, 'w', encoding='utf-8').write(s)
print('changed: ' + ', '.join(re.sub(r'wheel-[0-9a-f]{8,}', 'wheel*', c) for c in changed) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)
