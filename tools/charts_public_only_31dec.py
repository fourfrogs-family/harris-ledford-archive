"""Charts and the birthplaces map use publicly shown people only (Council review 30 Dec 2026, item 6).
Rows for living or held relatives, and rows that only add to a total, are not published and are never counted.
Run from the archive root: python3 -I tools/charts_public_only_31dec.py [--check], then tools/version_tags.py"""
import sys, json, hashlib
CHECK = '--check' in sys.argv
CHARTS = ['clint-patterns-1812b.js', 'clint-patterns-1812.js', 'family-charts-878fd14.js']
PLACES = ['clint-birthplaces-1812b.js', 'clint-birthplaces-1812.js']
HOLD = {'b21ed13af82e5827c461282933cfab0406c71ffd46379df6355b2eb3984aba1c', 'ef9e65756b2d423440dc67d25a759f31843194d497bece418c6503938be27506'}   # sha256 of a row id, the same hold as the Whole family page
held = lambda i: hashlib.sha256(('hl-charts:' + i).encode()).hexdigest() in HOLD
DEC = json.JSONDecoder()
dump = lambda d: json.dumps(d, ensure_ascii=False, separators=(',', ':'))
TEXT = [
    ("    C.extra.forEach(function(g){total+=g[2]; if(g[1])c[g[1]]=(c[g[1]]||0)+g[2];else single+=g[2];});\n", ""),
    ("total=L.length, single=0;", "total=L.length;"),
    ("once = single + Object.keys(c)", "once = Object.keys(c)"),
    (" Living relatives count too. Some contribute only to totals. ", " "),
    ("C.extra.forEach(function(g){if(g[1]===S.name)group(g[0],g[2])});", ""),
    ("      '<p class=\"ffc-note\">'+D.length+' dated dots · '+W.length+' listed · '+(c[S.name]-W.length)+' counted only</p>'+generations(W)+", "      generations(W)+"),
    ("      '<p class=\"ffc-note\">'+D.length+' dated dots · '+W.length+' listed · '+(c[S.name]-W.length)+' counted only</p><ul", "      '<ul"),
]
GUARD = {True: ";\nwindow.HLNumbers.P=window.HLNumbers.P.filter(function(p){return p.n&&!p.living});   // shown people only", False: ".filter(r=>r[1]);   // shown people only"}
bad = 0
for f in CHARTS + PLACES:
    t = open(f, encoding='utf-8').read(); key = 'window.HLNumbers=' if f in CHARTS else 'const data='
    a = t.index(key) + len(key); d, n = DEC.raw_decode(t[a:])
    if f in CHARTS:
        new = {'P': [p for p in d['P'] if not p.get('living') and p.get('n') and not held(p['id'])]}
        gone = len(d['P']) - len(new['P']) + len(d.get('extra', []))
    else:
        new = [r for r in d if r[1] and not held(r[0])]; gone = len(d) - len(new)
    rest = t[a + n:]; g = GUARD[f in CHARTS]
    if not rest.startswith(g): rest = g + rest[1:]   # the data's own ";" gives way to the guard
    o = t[:a] + dump(new) + rest
    if f in CHARTS:
        for x, y in TEXT: o = o.replace(x, y)
        gone += sum(o.count(x) for x in ('C.extra', 'counted only', 'Living relatives count'))
    if CHECK:
        print(f, 'OK' if o == t and not gone else 'NOT CLEAN'); bad += o != t or bool(gone)
    elif o != t:
        open(f, 'w', encoding='utf-8').write(o); print(f, 'cleaned')
t = open('discoveries.html', encoding='utf-8').read()
o = t.replace("    var extra=lines?[]:N.extra.filter(function(g){return match(g[0])});\n", "").replace("P: scoped, all: N.P, extra: extra,", "P: scoped, all: N.P,")
if CHECK:
    ok = 'N.extra' not in o and o == t; print('discoveries.html', 'OK' if ok else 'NOT CLEAN'); bad += not ok
elif o != t: open('discoveries.html', 'w', encoding='utf-8').write(o); print('discoveries.html cleaned')
sys.exit(1 if bad else 0)
