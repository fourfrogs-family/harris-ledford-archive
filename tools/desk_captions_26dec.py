#!/usr/bin/env python3
"""Desk captions for 37 of Clint's pictures, one new Family Mystery, one corrected year (Research Desk, 26 Dec 2026). Idempotent.
     python3 tools/desk_captions_26dec.py [--check]
  - tools/desk-captions-26dec.json "captions" (2 to 4 plain sentences each, written by the Desk from the pictures, the Wheel
    records and the Harris master Images tab) are merged into tools/context_captions.json, so context_captions_25dec.py
    writes them to every copy and a rebuild from the sheet can't undo them. Halley's rule (26 Dec): never an empty caption.
  - Family Mysteries "linda-brewer-death": her headstone reads 19 Feb 1953, the family tree and the Find a Grave index give
    19 Jan. Standing rule (14 Dec): records that disagree go to Family Mysteries with both sources. Her card keeps its date.
  - The 50th wedding anniversary book (img-iu55c3ji4v): John and Lucy married on 4 May 1912, so it is from 1962, not 1926.
Then run context_captions_25dec.py, calendar_mentions, linker, version_tags, secret_share pages (see MEMORY rerun order)."""
import html, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
changed = []


def rd(f): return open(f, encoding='utf-8').read()


def wr(f, old, new):
    if new != old:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(new)


# 1. captions into the caption source
NEW = json.load(open('tools/desk-captions-26dec.json', encoding='utf-8'))['captions']
s0 = rd('tools/context_captions.json'); J = json.loads(s0)
for f, c in NEW.items(): J['captions'][f] = c
wr('tools/context_captions.json', s0, json.dumps(J, ensure_ascii=False, indent=1) + '\n' if s0.endswith('\n') else json.dumps(J, ensure_ascii=False, indent=1))

# 2. the anniversary book's year, on that picture only
BOOK = 'img-iu55c3ji4v.jpg'
DEC = json.JSONDecoder()


def on_file(s, reps):
    for m in reversed(list(re.finditer(r'\{"(?:u|f)": "(?:\./)?(?:images/)?%s"' % re.escape(BOOK), s))):
        _, z = DEC.raw_decode(s[m.start():]); o = s[m.start():m.start() + z]
        for a, b in reps: o = re.sub(a, b, o)
        s = s[:m.start()] + o + s[m.start() + z:]
    return s


def wheel_obj(s):   # wheel photo records: "mXXXX": {"id": "", "title": ..., "f": "img-iu55c3ji4v.jpg", ..., "gy": 1941}
    for m in reversed(list(re.finditer(r'"f": "%s"' % re.escape(BOOK), s))):
        a = s.rfind('{"id": ', 0, m.start())
        if a < 0: continue
        _, z = DEC.raw_decode(s[a:]); o = s[a:a + z]
        o = re.sub(r'"gy": \d{4}', '"gy": 1962', o)
        s = s[:a] + o + s[a + z:]
    return s


import glob
for f in ['storymap.html', 'album-records-data.js'] + sorted(glob.glob('wheel*.html')):
    if 'trial' in f or not os.path.exists(f): continue
    s0 = s = rd(f)
    s = on_file(s, [(r'"y": 1926\b', '"y": 1962'), (r'"yl": "1926"', '"yl": "1962"')])
    if f.startswith('wheel'): s = wheel_obj(s)
    wr(f, s0, s)

# 3. the mystery, after Bertha's (same family band as the other Brewer questions)
E = lambda t: html.escape(t, quote=True)
SEE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg> '
ID = 'linda-brewer-death'
s0 = s = rd('mysteries.html')
if 'id="%s"' % ID not in s:
    a = s.index('<div class="my-band">', s.index('id="bertha-birthday"'))
    acts = s[s.index('<div class="my-acts">', a):s.index('<div class="my-slot">', a)].rstrip()
    need = "Do you know the day Dolly Brewer died, from the family, a Bible, a funeral card or another paper?"
    data = {'ev': [{'f': './images/img-j4bi5d4t9p.jpg', 't': "Joseph and Linda Brewer's headstone", 'k': 'Gravestone', 'kd': '',
                    'c': 'Birch Lick Cemetery, near McKee, Jackson County, Kentucky. Her side reads JAN. 21, 1869 and FEB. 19, 1953.',
                    'sx': "Photo saved to John Carl Harris's family tree on Ancestry.", 'pp': [['Joseph Brewer', 'P022'], ['Linda (Dolly) Johnson', 'P023']]}],
            'form': {'ask': need, 'fields': [{'k': 'date', 'label': 'The day as you know it'}], 'photo': False, 'person': 'P023'}}
    block = '''<li data-b="lunsford"><details class="my" id="%s" style="--c:#2A7F86">
      <summary>
        <h2 class="q">%s</h2>
        <span class="meta slots"><span class="s1"><b>Lunsford family</b></span><span class="s2">A record from 1953</span><span class="s3">Two records disagree</span></span>
        <span class="tog"><span class="o">Read question</span><span class="c">Close question</span></span>
      </summary>
      <div class="my-body">
        <div class="my-band">
          %s
          <div class="my-slot"></div>
          <p class="my-need">%s</p>
        </div>
        <div class="my-cols">
          <div>
            <h3>What the records say</h3>
            <ul class="src"><li><button type="button" class="rec" data-ev="0"><span class="rec-img"><img src="./images/img-j4bi5d4t9p.jpg" alt="" loading="lazy" /></span><span class="rec-tx"><b>Her headstone</b>Birch Lick Cemetery, Jackson County: FEB. 19, 1953.<span class="rec-see">%sSee it</span></span></button></li><li><span class="rec"><span class="rec-tx"><b>Family tree and Find a Grave</b>Both give 19 January 1953.<span class="rec-none">No copy here yet</span></span></span></li></ul>
          </div>
          <div>
            <h3>What we don&#x27;t know</h3><p class="inf">%s</p>
            <h3>Records we're looking for</h3>
            <ul class="next"><li>%s</li><li>%s</li></ul>
          </div>
        </div>
        <p class="links"><a href="wheel.html?person=P023">Dolly on the Family Wheel</a><a href="wheel.html?person=P022">Her husband Joseph</a></p>
        <script type="application/json" class="my-data">%s</script>
      </div>
    </details></li>''' % (ID, E('Did Dolly Brewer die on 19 January or 19 February 1953?'), acts, E(need), SEE,
                          E('Her stone says 19 February. The family tree and the Find a Grave index say 19 January. Neither the tree nor the index is a record from 1953, and a stone can be cut wrong, so we can’t choose yet.'),
                          E('Her Kentucky death certificate, 1953, from the Kentucky Office of Vital Statistics.'),
                          E('A Jackson County newspaper from January or February 1953.'),
                          json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
    z = s.index('</details></li>', s.index('id="bertha-birthday"')) + len('</details></li>')
    s = s[:z] + '\n\n    ' + block + s[z:]
wr('mysteries.html', s0, s)
print('changed: ' + ', '.join(re.sub(r'wheel-[0-9a-f]{8,}', 'wheel*', c) for c in changed) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)
