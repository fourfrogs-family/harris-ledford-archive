#!/usr/bin/env python3
"""Dates the records settle (Research Desk verdict, 25 Dec 2026). Idempotent.   python3 tools/fact_fixes_25dec.py [--check]
  Samuel Harris (P078)     died 16 January 1773: a printed county list, his will, its inventory and its probate. His gravestone
                           says 1775, so that goes to Family Mysteries. The stone's own date stays on the pictures of it.
  Ephraim Lunsford (P049)  died 22 December 1878: the death register. The family tree's 23rd goes to Family Mysteries.
  Lunsford marriage bond   dated 2 March 1874 on the page. The wedding date on the person cards comes from the tree and stays.
  Thomas Ledford, 1942     his card is from the third registration, so it gets its own "Back then" note.
John Carl Harris's own tree (whole-family-data.js) keeps the dates he entered. Run after any rebuild of the data files, before
calendar_mentions, linker, version_tags and secret_share pages."""
import glob, html, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
changed = []


def rd(f): return open(f, encoding='utf-8').read()


def wr(f, old, new):
    if new != old:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(new)


NOTE78 = 'His will was made on 4 January 1773 and proved on 30 January, and a printed county list says he died on 16 January. His gravestone says 1775.'
NOTE49 = 'The death register says 22 December 1878. The family tree says 23 December.'
WHEEL = [   # inside that person's object only
    ('P078', [('"lifespan":"1697 – 1775"', '"lifespan":"1697 – 1773"'), ('"deathDate":"16 January 1775"', '"deathDate":"16 January 1773"'),
              ('"deathDate":"16 Jan 1775"', '"deathDate":"16 Jan 1773"'), ('"ageAtDeath":78', '"ageAtDeath":75'),
              ('["Died","16 January 1775"', '["Died","16 January 1773"'), ('["Died","16 Jan 1775"', '["Died","16 Jan 1773"')], NOTE78),
    ('P049', [('"deathDate":"23 December 1878"', '"deathDate":"22 December 1878"'), ('["Died","23 December 1878"', '["Died","22 December 1878"'),
              ('"deathDate":"23 Dec 1878"', '"deathDate":"22 Dec 1878"'), ('["Died","23 Dec 1878"', '["Died","22 Dec 1878"')], NOTE49)]
for f in sorted(glob.glob('wheel*.html')):
    s0 = s = rd(f)
    for pid, reps, note in WHEEL:
        m = re.search(r'\{"ahn":\d+,"gen":\d+,"pid":"%s"' % pid, s)
        if not m: continue
        _, z = json.JSONDecoder().raw_decode(s[m.start():]); o = s[m.start():m.start() + z]
        for a, b in reps: o = o.replace(a, b)
        if 'trial' not in f and note not in o:
            o = re.sub(r'"notes":"((?:[^"\\]|\\.)*)"', lambda q: '"notes":"' + (q[1] + ' ' if q[1] else '') + note + '"', o, count=1)
        s = s[:m.start()] + o + s[m.start() + z:]
    wr(f, s0, s)

# the same two dates in the other data files, always next to the person's id or name
R = [
    (r'(\["P078", ?"Samuel Harris Sr\.", ?"1697 ?– ?)1775(")', r'\g<1>1773\2'),
    (r'("pid": "P078", "name": "Samuel Harris Sr\.", "given": "Samuel", "yrs": "1697–)1775', r'\g<1>1773'),
    (r'(\["P078","Samuel Harris Sr\.","1697–1773","harris",1697,)1775', r'\g<1>1773'),
    (r'(\{"id":"P078","n":"Samuel Harris Sr\.","a":512,"b":"harris","y":"1697 – )1775', r'\g<1>1773'),
    (r'(\{"id":"P078","n":"Samuel Harris Sr\.","s":"M","ev":\[[^{}]*?\],"dy":)1775', r'\g<1>1773'),
    (r'(\{"id":"P078","n":"Samuel Harris Sr\.","l":"1697 – )1775("[^{}]*? 1697 – )1775', r'\g<1>1773\g<2>1773'),
    (r'(\{"id":"P078","n":"Samuel Harris Sr\."(?:(?!"id":)[^\n])*?"d":\{"y":)1775(,"q":""(?:,"t":"16 January )?)(?:1775)?', None),
    (r'("f":"Samuel","bs":\["harris"\],"br":"harris","b":\{"y":1697,"q":"","m":6,"d":8\},"d":\{"y":)1775', r'\g<1>1773'),
    (r'("m":1,"d":16,"y":)1775(,"e":"Death","p":\[\["Samuel Harris Sr\.","P078"\]\])', r'\g<1>1773\2'),
    (r'"yr":\[1775,1775\](,"ev":\[\{"y":)1775(,"m":1,"d":16,"e":"Death","p":\[\["Samuel Harris Sr\.","P078"\]\])', r'"yr":[1773,1773]\g<1>1773\2'),
    (r'"yr":\[1775,1775\](,"t":"","ev":1,"np":1,"ph":0,"dc":0,"ppl":\[\["Samuel Harris Sr\.","P078"\]\])', r'"yr":[1773,1773]\1'),
    (r'("pid":"P078","n":"Samuel Harris Sr\.","text":"[^"]*","y":)1775', r'\g<1>1773'),
    (r'(Samuel Harris Sr\., died )1775', r'\g<1>1773'),
    (r'(\{"id":"P049","n":"Ephraim Sihon Lunsford"(?:(?!"id":)[^\n])*?"t":")23( December 1878","m":12,"d":)23', r'\g<1>22\g<2>22'),
    (r'("m":12,"d":)23(,"y":1878,"e":"Death","p":\[\["Ephraim)', r'\g<1>22\2'),
    (r'("y":1878,"m":12,"d":)23(,"e":"Death","p":\[\["Ephraim)', r'\g<1>22\2'),
    (r'("f":"Ephraim","bs":\["lunsford"\],"br":"lunsford","b":\{[^{}]*\},"d":\{"y":1878,"q":"","m":12,"d":)23', r'\g<1>22'),
]
FILES = ['add-date.html', 'share.html', 'calendar-data.js', 'calendar.html', 'clint-patterns-1812.js', 'clint-patterns-1812b.js', 'discoveries-data.js',
         'explore-people-data.js', 'family-charts-878fd14.js', 'ff-linker-data.js', 'graveyards-data.js', 'map-layers-data.js', 'mysteries-trial.html',
         'mysteries.html', 'photo-tags-data.js', 'places.html', 'storymap.html', 'cards.html', 'map-explore-data.js']
# the bond's own date, on the bond only
BOND = 'img-d654c7n9dq.jpg'
DEC = json.JSONDecoder()


def on_file(s, name, reps):   # replace only inside the objects that are this picture
    for m in reversed(list(re.finditer(r'\{"(?:u|f)": "(?:\./)?images/%s"' % re.escape(name), s))):
        _, z = DEC.raw_decode(s[m.start():]); o = s[m.start():m.start() + z]
        for a, b in reps: o = o.replace(a, b)
        s = s[:m.start()] + o + s[m.start() + z:]
    return s


MYST = [
    dict(id='samuel-harris-stone', b='harris', c='#B5532A', fam='Harris family', near='tg-death-date',
         q='Did Samuel Harris die in 1773 or 1775?', s2='A photo of the older stone', s3='Records disagree',
         need='Does anyone have an older photo or a copy of the words on his gravestone at Sheppards Mill?',
         recs=[('ev', 'img-acgdnecn7q.jpg', 'His gravestone', 'Says he “departed this life the 16th day of January 1775 in the 77th year of his age”.'),
               ('rec', 'img-7p2xw6rpd7.jpg', 'His will, 1773', 'Made on 4 January 1773. His goods were valued on 25 January and the will was proved on 30 January.'),
               ('rec', 'img-r992g95x5b.jpg', 'A printed book of Cumberland County families', 'Gives his birth as 1696 and his death as 16 January 1773.')],
         h='What seems likely', t='1773. A will is proved only after a death, and his was proved on 30 January 1773. Born in 1696, he was in his 77th year that January, as the stone says. In January 1775 he would have been in his 79th.',
         alt=('Against it', 'The stone is carved with 1775, and the family tree follows it.'),
         nxt=['An earlier photo or reading of the stone, in case the year was recut.', 'The original will and inventory at the New Jersey State Archives.'],
         links=[('wheel.html?person=P078', 'Samuel on the Family Wheel')], person='P078',
         ev=[dict(f='./images/img-acgdnecn7q.jpg', t='Samuel Harris headstone', k='Gravestone', kd='1775',
                  c='The gravestone of Samuel Harris at Sheppards Mill, New Jersey.', sx="Shared on Ancestry by member njleathers, 2012; saved to John Carl Harris's family tree.",
                  pp=[['Samuel Harris Sr.', 'P078']])]),
    dict(id='ephraim-lunsford-death', b='lunsford', c='#2A7F86', fam='Lunsford family', near='samuel-harris-stone',
         q='Did Ephraim Lunsford die on 22 or 23 December 1878?', s2='A Bible page or gravestone', s3='Two records disagree',
         need='Does anyone have a family Bible page or a photo of his gravestone?',
         recs=[('ev', 'img-t4s538pzy5.jpg', 'The death register, 1878', 'Says he died on 22 December 1878, of old age.'),
               ('none', '', 'Family tree', 'Gives 23 December 1878.')],
         h='What seems likely', t='22 December. The register was written close to the time, and we have seen the page. The family tree gives the 23rd.',
         alt=None, nxt=['His gravestone or a family Bible page.', 'An Estill County newspaper from the last week of December 1878.'],
         links=[('wheel.html?person=P049', 'Ephraim on the Family Wheel')], person='P049',
         ev=[dict(f='./images/img-t4s538pzy5.jpg', t='Death register: Ephraim Lunsford', k='Death record', kd='22 December 1878',
                  c='', sx='Kentucky county death register, 1878; image from Ancestry.', pp=[['Ephraim Sihon Lunsford', 'P049']])]),
]
E = lambda t: html.escape(t, quote=True)
SEE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg> '


def mystery(s, m):
    a = s.index('<div class="my-band">', s.index('id="tg-death-date"')); acts = s[s.index('<div class="my-acts">', a):s.index('<div class="my-slot">', a)].rstrip()
    li = []; n = 0
    for kind, f, b, t in m['recs']:
        tx = '<b>%s</b>%s' % (E(b), E(t))
        if kind == 'ev':
            li.append('<li><button type="button" class="rec" data-ev="%d"><span class="rec-img"><img src="./images/%s" alt="" loading="lazy" /></span><span class="rec-tx">%s<span class="rec-see">%sSee it</span></span></button></li>' % (n, f, tx, SEE)); n += 1
        elif kind == 'rec':
            li.append('<li><span class="rec"><span class="rec-tx">%s<a class="rec-see" data-me25 href="discoveries.html?view=records&amp;photo=images/%s">%sSee the record</a></span></span></li>' % (tx, f, SEE))
        else: li.append('<li><span class="rec"><span class="rec-tx">%s<span class="rec-none">No copy here yet</span></span></span></li>' % tx)
    alt = '<p class="inf inf-alt"><b>%s:</b> %s</p>' % (E(m['alt'][0]), E(m['alt'][1])) if m['alt'] else ''
    data = {'ev': m['ev'], 'form': {'ask': m['need'], 'fields': [{'k': 'note', 'label': 'What you know'}], 'photo': False, 'person': m['person']}}
    return '''<li data-b="%s"><details class="my" id="%s" style="--c:%s">
      <summary>
        <h2 class="q">%s</h2>
        <span class="meta slots"><span class="s1"><b>%s</b></span><span class="s2">%s</span><span class="s3">%s</span></span>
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
            <ul class="src">%s</ul>
          </div>
          <div>
            <h3>%s</h3><p class="inf">%s</p>%s
            <h3>Records we're looking for</h3>
            <ul class="next">%s</ul>
          </div>
        </div>
        <p class="links">%s</p>
        <script type="application/json" class="my-data">%s</script>
      </div>
    </details></li>''' % (m['b'], m['id'], m['c'], E(m['q']), m['fam'], E(m['s2']), E(m['s3']), acts, E(m['need']), ''.join(li), E(m['h']), E(m['t']), alt,
                          ''.join('<li>%s</li>' % E(x) for x in m['nxt']), ''.join('<a href="%s">%s</a>' % (E(h), E(t)) for h, t in m['links']),
                          json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))


for f in FILES:
    if not os.path.exists(f): continue
    s0 = s = rd(f)
    for p, r in R:
        s = re.sub(p, r if r else (lambda q: q[1] + '1773' + q[2] + ('1773' if q[2].endswith('January ') else '')), s)
    if f == 'storymap.html':
        s = on_file(s, BOND, [('"kd": "7 March 1874"', '"kd": "2 March 1874"'), ('Marriage · 7 March 1874', 'Marriage · 2 March 1874')])
    if f == 'mysteries.html':
        for m in MYST:
            if 'id="%s"' % m['id'] in s: continue
            z = s.index('</details></li>', s.index('id="%s"' % m['near'])) + len('</details></li>')
            s = s[:z] + '\n\n    ' + mystery(s, m) + s[z:]
    wr(f, s0, s)
s0 = s = rd('album-records-data.js')
wr('album-records-data.js', s0, on_file(s, BOND, [('"yl": "7 March 1874"', '"yl": "2 March 1874"')]))
s0 = s = rd('tools/caption_places_25dec.py')
wr('tools/caption_places_25dec.py', s0, s.replace('Susan Dickson, dated 7 March 1874', 'Susan Dickson, dated 2 March 1874'))

CTX = {'ctx': 'On 16 February 1942 men aged 20 to 44 who had not yet registered signed up in the third wartime registration.',
       'src': [['Proclamation 2535, Third Registration Day', 'https://www.presidency.ucsb.edu/documents/proclamation-2535-third-registration-day']], 'desk': True, 'id': 'R20'}
KEY = 'img-68qqt7nfdh.jpg'
s0 = s = rd('tools/papers_text.json')
if '"%s": {\n   "ctx"' % KEY not in s:
    s = s.replace('  "rec:Draft card:1942:US": {', '  "%s": %s,\n  "rec:Draft card:1942:US": {' % (KEY, json.dumps(CTX, ensure_ascii=False, indent=1).replace('\n', '\n  ')), 1)
wr('tools/papers_text.json', s0, s)
s0 = s = rd('papers-text.js')
if '"%s":{"ctx"' % KEY not in s: s = s.replace('"rec:Draft card:1942:US":', '"%s":%s,"rec:Draft card:1942:US":' % (KEY, json.dumps(CTX, ensure_ascii=False, separators=(',', ':'))), 1)
wr('papers-text.js', s0, s)
print('changed: ' + ', '.join(re.sub(r'wheel-[0-9a-f]{8,}', 'wheel*', c) for c in changed) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)
