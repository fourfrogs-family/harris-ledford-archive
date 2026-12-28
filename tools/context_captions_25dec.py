#!/usr/bin/env python3
"""Fuller captions for photos and records (Halley, 25 Dec 2026: "it could use more context"). Idempotent.
     python3 tools/context_captions_25dec.py [--check]
  tools/context_captions.json   "captions": file -> caption, graded by the Research Desk.
  Written to every copy: wheel*.html, storymap.html, album-records-data.js.
  album-records-data.js also: a typed will opens on its text, and title cards with nothing behind them are left out ("text", "drop").
Run after copy_pass_25dec.py and round3_fixes_25dec.py; then photo_people, calendar_mentions, linker, version_tags, secret_share pages."""
import glob, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
J = json.load(open('tools/context_captions.json', encoding='utf-8')); DEC = json.JSONDecoder(); changed = []


def put(raw, key, val):   # one string field inside one object, everything else left byte for byte
    m = re.search(r'"%s":(\s*)' % key, raw)
    if not m: return raw
    v, z = DEC.raw_decode(raw[m.end():])
    return raw if v == val else raw[:m.end()] + json.dumps(val, ensure_ascii=False) + raw[m.end() + z:]


def objects(s, f):   # every object that is this picture
    for m in re.finditer(r'"(?:f|url|u)":\s*"(?:\./)?(?:images/)?%s"' % re.escape(f), s):
        a = m.start()
        while True:
            a = s.rfind('{', 0, a)
            if a < 0: break
            try: d, z = DEC.raw_decode(s[a:])
            except ValueError: continue
            if a + z >= m.end(): yield a, a + z; break


for name in ['album-records-data.js', 'storymap.html'] + sorted(glob.glob('wheel*.html')):
    if 'trial' in name: continue
    s0 = s = open(name, encoding='utf-8').read()
    for f, cap in J['captions'].items():
        for a, z in reversed(sorted(set(objects(s, f)))):
            raw = s[a:z]; new = put(put(raw, 'caption', cap), 'c', cap) if '"caption"' in raw else put(raw, 'c', cap)
            s = s[:a] + new + s[z:]
    if name == 'album-records-data.js':
        texts = {}
        W = open('wheel.html', encoding='utf-8').read(); S = DEC.raw_decode(W, W.index('const SRC = ') + 12)[0]
        for v in S.values():
            if v.get('f') and v.get('tx'): texts[v['f']] = v['tx']
        i = s.index('[', s.index('FF_RECORDS = ')); L, z = DEC.raw_decode(s[i:]); lines = s[i:i + z].split('\n')[1:-1]; out = []
        for r, line in zip(L, lines):
            f = r['f'].split('/')[-1]
            if f in J['drop']: continue
            if f in J['text']:
                src, only = J['text'][f]; tx = dict(texts[src]); tx['only'] = only
                if r.get('tx') != tx: r['tx'] = tx; line = '  ' + json.dumps(r, ensure_ascii=False)
            out.append(line.rstrip(','))
        s = s[:i] + '[\n' + ',\n'.join(out) + '\n]' + s[i + z:]
    if s != s0:
        changed.append(name)
        if not CHECK: open(name, 'w', encoding='utf-8').write(s)
print('changed: ' + ', '.join(changed) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)
