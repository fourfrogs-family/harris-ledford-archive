#!/usr/bin/env python3
"""Family Mysteries: evidence worth solving (Halley, 25 Dec 2026; wording graded by the Research Desk the same day).

  - "What that suggests (not proof)" becomes "What seems likely" where the records support a guess, with the reason, or
    "What we don't know" where they don't. A record that points the other way is said too ("Against it").
  - The repeated "What we need" label goes; the question to the family stays (FQC-034).
  - A record this site already holds is a link that opens it, not "No copy here yet".
  - Photo questions ask about that photo.
mysteries.html is the page's source here (solve-data.json is kept in step for the wording it holds). Discoveries and the
Wheel read their question from this page.
    python3 tools/mysteries_evidence_25dec.py [--check]
"""
import html, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
L, U = 'What seems likely', "What we don't know"
paper = lambda n: 'discoveries.html?view=papers&paper=%d' % n
rec = lambda f: 'discoveries.html?view=records&photo=images/' + f
A, R, S = 'Read the article', 'See the record', 'Read the story'
# id: head, text, against, rows {start of the record's title: (href, label)}, optional need / next / rowtext / add
M = {
 'brewer-tuning-fork': dict(h=U, t="The 1999 account says Joseph taught people to sing in parts and kept the pitch with a tuning fork. It doesn't say who had the fork after he died in 1943.",
   next=["Joseph's songbooks and papers. Whoever kept them may have the fork too.", 'Old photos of Joseph or his singing classes.'],
   rowtext={'A family account, 1999': 'Remembers Joseph Brewer teaching people to sing in parts, keeping the pitch with a tuning fork.'}),
 'alfred-stenson-company': dict(h=U, t="Alfred served in the 17th Illinois Infantry. Two indexes say Company H and one headstone card says Company K, but the indexes may copy one source, so the count doesn't settle it."),
 'harris-fish-truck': dict(h=L, t="Probably a truck from Bud's fish-hauling business. John Carl Harris's notes say Bud hauled live fish from 1939 to 1976, in partnership with Virgil St. Clair of Oak Harbor, Ohio, to stock his own lakes and other people's.",
   against=("Still unknown", "Where this load was going."), add=[("John Carl Harris's notes", 'Bud built two fishing lakes and went into the business of hauling live fish.', 'STORY:Hauling fish', S)]),
 'sallie-sally-gibson': dict(h=L, t="Probably one woman. The 1963 and 1969 notices put her in the same family, and Dave and Sally Gibson lived at Big Creek, near Hyden.",
   against=('Against it', "The 1950 census has Sally's mother, written Hanna Couch, living with her, and the notices name different mothers. Only a record naming her parents can settle it."),
   rows={'Arch Davidson': (paper(105), A), 'Martha Wombles': (paper(104), A)},
   next=["Sallie Gibson's death certificate, which would name both her parents."]),
 'taylor-ledford-death-notice': dict(h=L, t='It could be our Taylor (1882–1933), who died that year. The list gives no age or place.',
   against=('Against it', 'Other Taylor Ledfords lived nearby. The 1932 papers name another Taylor, a brother of Daniel J. Ledford, at London.'),
   rows={'The Sentinel-Echo': (paper(102), A)}, add=[('Lexington papers, February 1932', 'List a Taylor among the brothers and sisters of Daniel J. Ledford.', paper(87), A)]),
 'brewer-house-dance': dict(h=U, t='Joseph promised it. The account never says whether they danced, only that his children thought the promise was unlike him.'),
 'lucy-hundred': dict(h=U, t='The party was on 30 March 1991 at Westover Retirement Community in Hamilton, two days before her birthday. The note thanks people who came and people who sent cards, but names no one.'),
 'stockmann-wagon-shop': dict(h=U, t='We know his trade, blacksmith and wagon maker, but not what the shop made or where it stood.',
   next=['Tools, ironwork or photos of the shop.', "City directories where he lived, for the shop's address."]),
 'harris-kansas-washington': dict(h=L, t='Dunlap, Kansas, then Spokane County, Washington, by June 1887, then Rosalia, where Scott died in 1898. Lizzie and Leonard were in Portland by 1903.',
   against=('Still unknown', 'The years between.'), rows={'Washington Territory census, 1887': (rec('img-i3w5x3dw7z.jpg'), R)}),
 'lunsford-parents': dict(h=L, t="Probably William and Susan. Two of John's sisters name them, and Susan lived on John's street in Hamilton in 1925.", against=('Still missing', "No record of John's own names his parents.")),
 'stenson-mother': dict(h=L, t="John Stenson is probably her father: she is in his household at 6. The 1870 census doesn't give relationships, and Charlotte's name comes only from a family tree."),
 'stockmann-parents': dict(h=L),
 'leonard-mother': dict(h=L, t="Probably a Susan. Leonard's death register and burial card both say so, and Andrew's marriage to Ann Jennings came about four months after he was born.",
   against=('Against it', 'Both 1900 records were made after his death, by someone who may not have known.')),
 'tg-death-date': dict(h=L, t='24 August. The obituary gives the date and the weekday, and they agree. The index says 23 August.'),
 'bertha-birthday': dict(h=U, t="Her family chose 3 July for her stone. The tree and Find a Grave say 5 July. None of them was made when she was born, so we can't choose."),
 'tommy-junior': dict(h=L, t="Taylor was probably his father: the 1918 draft card and the 1920 census both point to him. “Junior” may have been a family nickname, but nothing we've seen explains it."),
 'taylor-outpost-photo': dict(h=L, t="The grandfather, if the date is right. The grandson wasn't born until 1932.", against=('Still unknown', 'Who dated the photo. The date comes from the caption.')),
 'daniel-witness': dict(h=L, t="Taylor's father was named Daniel Ledford: Taylor said so in 1912. The 1898 witness and the neighbour in 1920 fit, but the name was common.", rows={'1920 census': None}),
 'taylor-divorce': dict(h=L, t='Between May 1910 and January 1912. She was listed as married in 1910, and he said he was divorced in 1912.',
   next=['Clay County, where they lived, is the first place to look: Circuit Court, Manchester, Kentucky, civil cases for 1910 to 1911.', 'The Kentucky Department for Libraries and Archives, which holds older circuit court records.']),
 'which-andrew': dict(h=L),
 'trumbull-marriage': dict(h=L, t="Probably in or soon after July 1903, in Portland. The Oregonian's licence list that week has A. L. Trumbull, 49, and Sarah D. L. Harris, 39. By June 1912 a San Bernardino deed calls her Sarah Harris Trumbull.",
   against=('Still missing', "A licence isn't proof of a wedding."),
   rows={'1900 census, Washington': (rec('img-mserii2697.jpg'), R), '1920 census, Cincinnati': (rec('img-gktxd44zjn.jpg'), R)},
   add=[('San Bernardino Sun, June 1912', 'A deed names Sarah Harris Trumbull.', paper(45), A), ('San Bernardino Sun, January 1918', 'Sarah Harris Trumbull and Albert Trumbull are on one land petition.', paper(46), A)],
   next=['Multnomah County, Oregon, marriage records from July 1903.', "Albert's death record. He probably died between January 1918 and January 1920."]),
 'harris-knight': dict(h=L),
 'thomas-harris-1630': dict(h=L),
 'lillian-hadger-hedges': dict(h=L, t='Hadger or Hedger, the name in the 1923 notice. Hedges comes only from an online tree.'),
 'photo-3xni7thehr': dict(need='Who are the others with Rose and Bud?'),
 'photo-4i5zbr8jt9': dict(h=L, need="Who are these men? We don't have a date or a place for this one."),
 'photo-q47nqmf4yz': dict(need='Who is with Leonard?'),
 'photo-xqvgtjt3g5': dict(need='Leonard is at the far left. Who are the others?'),
 'photo-2ww9wgy2d4': dict(need="Who are these people? The photo was filed under Taylor Ledford. We don't have a date or a place."),
}
esc = lambda s: html.escape(s, quote=True)
SEE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg> '
NONE = '<span class="rec-none">No copy here yet</span>'
def link(h, lab): return '<a class="rec-see" data-me25 href="%s">%s%s</a>' % (esc(h), SEE, lab)
def books():
    s = open('discoveries-data.js', encoding='utf-8').read(); return s
def block(b, id):
    m = M[id]
    def one(o, n, c):
        assert c.count(o) == 1, (id, o[:60], c.count(o)); return c.replace(o, n)
    b = b.replace('<span class="lab">What we need</span>', '')
    if m.get('need'): b = re.sub(r'(<p class="my-need">).*?(</p>)', lambda x: x[1] + esc(m['need']) + x[2], b, count=1)
    if id.startswith('photo-'): b = b.replace(NONE, '')
    if m.get('h'):
        r = re.compile(r'<h3>(?:What that suggests <span class="tag">\(not proof\)</span>|What seems likely|What we don&#x27;t know)</h3><p class="inf">(.*?)</p>(?:<p class="inf inf-alt">.*?</p>)?', re.S)
        assert len(r.findall(b)) == 1, id
        t = esc(m['t']) if m.get('t') else r.search(b)[1]
        alt = '<p class="inf inf-alt"><b>%s:</b> %s</p>' % (esc(m['against'][0]), esc(m['against'][1])) if m.get('against') else ''
        b = r.sub(lambda x: '<h3>%s</h3><p class="inf">%s</p>%s' % (esc(m['h']), t, alt), b)
    for k, v in (m.get('rows') or {}).items():
        if not v: continue
        i = b.index('<b>' + esc(k)); j = b.index('</li>', i); seg = b[i:j]
        new = re.sub(r'<span class="rec-none">No copy here yet</span>|<a class="rec-see" data-me25.*?</a>', lambda x: link(*v), seg)
        assert 'data-me25' in new, (id, k); b = b[:i] + new + b[j:]
    for k, v in (m.get('rowtext') or {}).items():
        b = re.sub(r'(<b>' + re.escape(esc(k)) + r'</b>).*?(<span class="rec-(?:see|none)")', lambda x: x[1] + esc(v) + x[2], b, count=1)
    b = re.sub(r'<li data-me25-add>.*?</li>', '', b, flags=re.S)
    add = ''
    for t, x, h, lab in m.get('add') or []:
        if h and h.startswith('STORY:'): h = 'discoveries.html?view=stories&book=%d' % BOOK[h[6:]]
        add += '<li data-me25-add><span class="rec"><span class="rec-tx"><b>%s</b>%s%s</span></span></li>' % (esc(t), esc(x), link(h, lab) if h else NONE)
    if add: i = b.index('<ul class="src">'); j = b.index('</ul>', i); b = b[:j] + add + b[j:]
    if m.get('next'): b = re.sub(r'(<ul class="next">).*?(</ul>)', lambda x: x[1] + ''.join('<li>%s</li>' % esc(n) for n in m['next']) + x[2], b, count=1, flags=re.S)
    return b
BOOK = {}
bk = open('discoveries.html', encoding='utf-8').read()
D = open('discoveries-data.js', encoding='utf-8').read()
mm = re.search(r'STORIES\s*=\s*(\[)|"stories":\s*(\[)', D)
def load_books():
    # the stories array in the order the page numbers them (?book=N)
    dec = json.JSONDecoder()
    for m in re.finditer(r'\[\{"y":', D):
        try: arr, _ = dec.raw_decode(D[m.start():])
        except ValueError: continue
        if len(arr) > 40 and 't' in arr[0]: return {x['t']: i for i, x in enumerate(arr)}
    raise SystemExit('stories not found')
BOOK = load_books()
CSS_A, CSS_Z = '/* MYST-EVIDENCE-25DEC */', '/* MYST-EVIDENCE-25DEC-END */'
CSS = CSS_A + ' .my .inf-alt{margin-top:.35em} .my a.rec-see{text-decoration:underline;text-underline-offset:2px;min-height:28px} ' + CSS_Z
s0 = s = open('mysteries.html', encoding='utf-8').read()
n = 0
COUNCIL = json.load(open('tools/mysteries/council_31dec.json', encoding='utf-8'))['q'] if os.path.exists('tools/mysteries/council_31dec.json') else {}
def sub(x):
    global n
    if x[1] in COUNCIL: n += 1; return x[0]   # 31 Dec: worded by tools/mysteries/council_31dec.json
    if x[1] not in M: raise SystemExit('no wording for ' + x[1])
    n += 1; return block(x[0], x[1])
s = re.sub(r'<details class="my" id="([^"]+)".*?</script>', sub, s, flags=re.S)
s = re.sub(re.escape(CSS_A) + '.*?' + re.escape(CSS_Z), '', s, flags=re.S)
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
out = {'mysteries.html': (s0, s)}
d0 = d = bk
d = d.replace("if (m.need) { var lb = document.createElement('b'); lb.textContent = 'What we need'; n.append(lb, document.createTextNode(m.need)); }", "if (m.need) n.textContent = m.need;   /* FQC-034 */")
out['discoveries.html'] = (d0, d)
p0 = p = open('mysteries-page.js', encoding='utf-8').read()
out['mysteries-page.js'] = (p0, p)
bad = 0
for f, (a, b) in out.items():
    if a != b:
        bad = 1
        if not CHECK: open(f, 'w', encoding='utf-8').write(b)
    print(f, 'up to date' if a == b else ('would change' if CHECK else 'updated'))
print(n, 'questions'); sys.exit(CHECK and bad)
