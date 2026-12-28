"""Family mysteries on the Wheel's person cards: the flash-card deck after the facts (A) and the yellow "?" chips (C).

    python3 -I tools/mysteries/wheel_deck.py WHEEL_PAGE MYSTERIES_PAGE

Reads the cards build_mysteries.py wrote into MYSTERIES_PAGE (never the master sheet), keeps the open ones, and writes
them into WHEEL_PAGE between /*MYSTERY-DECK-START*/ and /*MYSTERY-DECK-END*/, grouped by person in deck order, with the
people in the order of the Wheel (for "Next person with mysteries"). The first run also adds, once each:
  - mysteries.css and mysteries.js in the page head (the deck itself; version tags come from tools/version_tags.py),
  - the hook that puts the deck on a person's card after the Wheel draws it (wraps renderDossier, as the
    Family stories block does).
It removes the old one-line link tools/mysteries/wheel_link.py added (4 Dec trial), if it is there.
Safe to run again: it refreshes the data and adds nothing twice. Stops if an anchor it needs has changed shape.
Run it after every rebuild of either page. Added 5 Dec 2026 by the mysteries-on-cards chat.
"""
import sys, re, json

wheel_path, myst_path = sys.argv[1], sys.argv[2]
m = open(myst_path, encoding='utf-8').read()

def grab(name):
    i = m.index('const ' + name + ' = ') + len('const ' + name + ' = ')
    return json.JSONDecoder().raw_decode(m[i:])[0]

cards, owner, endpoint, helpaddr = grab('MYSTERIES'), grab('OWNER'), grab('MYSTERY_ENDPOINT'), grab('MYSTERY_HELP')
w = open(wheel_path, encoding='utf-8').read()
i = w.index('const ANCESTORS = ') + len('const ANCESTORS = ')
A = json.JSONDecoder().raw_decode(w[i:])[0]
ahn = {}
for k, a in A.items():
    if not a.get('private') and a.get('pid') and a['pid'] not in ahn: ahn[a['pid']] = int(k)

KEEP = ['id', 'pid', 'name', 'given', 'b', 'bs', 'kind', 'q', 'known', 'a', 'docs', 'chips', 'share', 'most']
deck = {}
for c in cards:
    if c.get('solved'): continue
    assert c['pid'] in ahn, 'a mystery about someone not on the Wheel: ' + c['id']
    d = {k: c[k] for k in KEEP if c.get(k) not in (None, '', [], {})}
    # Up to two records. The person's own portrait is left off (it is already at the top of their card), unless the
    # photo is the question.
    d['docs'] = [x for x in (c.get('docs') or []) if c['kind'] == "Who's in the photo" or not (x.get('k') or '').startswith('Portrait')][:2]
    if d['a'].get('choices'):   # the back shows each choice's words and source; its picture is already a tile on the front
        d['a'] = dict(d['a'], choices=[{k: v for k, v in ch.items() if k != 'f'} for ch in d['a']['choices']])
    # File names only: the Wheel puts its own picture folder (IMG_DIR, from site.json) in front, as for every Wheel picture.
    d['docs'] = [dict(x, f=x['f'][len('images/'):] if x['f'].startswith('images/') else x['f']) for x in d['docs']]
    deck.setdefault(c['pid'], []).append(d)
order = sorted(deck, key=lambda p: ahn[p])
data = {'owner': owner, 'endpoint': endpoint, 'help': helpaddr, 'order': order, 'cards': deck}
block = '/*MYSTERY-DECK-START*/' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '/*MYSTERY-DECK-END*/'

# The old 4 Dec line ("3 family mysteries about Franklin. Can you help?") and its counts: the section replaces them.
w = re.sub(r'\n    // Open family mysteries per person \(tools/mysteries/wheel_link\.py\)[^\n]*\n    const MYSTERY_COUNT = /\*MYSTERY-COUNT-START\*/.*?/\*MYSTERY-COUNT-END\*/;', '', w, flags=re.S)
w = re.sub(r'\n            \$\{MYSTERY_COUNT\[p\.pid\] \? `<a class="mys-link".*?` : \'\'\}', '', w, flags=re.S)
assert 'MYSTERY_COUNT' not in w, 'the old mysteries link is still in the page; remove it by hand'

if '/*MYSTERY-DECK-START*/' in w:
    w = re.sub(r'/\*MYSTERY-DECK-START\*/.*?/\*MYSTERY-DECK-END\*/', lambda _: block, w, count=1, flags=re.S)
else:
    anchor = '    // Sun signs by person ID'
    assert w.count(anchor) == 1, 'the Sun signs line (just after the Family stories block) was not found once'
    hook = ('    // Family mysteries on the person\'s card (Halley\'s A + C, 5 Dec 2026): a deck of flash cards right after the facts,\n'
            '    // and yellow "?" chips on the facts a mystery is about. Data: tools/mysteries/wheel_deck.py; the deck: mysteries.js.\n'
            '    const MYSTERY_DECK = ' + block + ';\n'
            '    { const inner = renderDossier;\n'
            '      renderDossier = function (ahn) {\n'
            '        const out = inner.apply(this, arguments), p = ANCESTORS[ahn];\n'
            '        if (p && !p.private && p.pid && window.FFMysteries) FFMysteries.mount(document.getElementById(\'dossier-content\'), p.pid, MYSTERY_DECK, {\n'
            '          open: (pid) => { const k = Object.keys(ANCESTORS).find((x) => !ANCESTORS[x].private && ANCESTORS[x].pid === pid); if (k) selectAncestor(+k, true); return !!k; },\n'
            '          imgDir: IMG_DIR,\n'
            '          show: () => document.getElementById(\'dossier-panel\').classList.remove(\'translate-x-full\') });   // a mystery link (?person=…&m=…) opens the card on a phone too\n'
            '        return out;\n'
            '      }; }\n')
    w = w.replace(anchor, hook + anchor, 1)

if 'src="mysteries.js' not in w:
    head = '</head>'
    assert w.count(head) == 1, '</head> not found once'
    w = w.replace(head, '  <link rel="stylesheet" href="mysteries.css" />\n  <script src="mysteries.js" defer></script>\n' + head, 1)

open(wheel_path, 'w', encoding='utf-8').write(w)
print('mysteries on the Wheel: %d open cards for %d people; chips on %d cards' % (
    sum(len(v) for v in deck.values()), len(deck), sum(1 for v in deck.values() for c in v if c.get('chips'))))
