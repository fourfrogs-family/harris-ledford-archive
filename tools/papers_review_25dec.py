#!/usr/bin/env python3
"""Newspapers: one entry goes to "held for review" like the others, and the story that cited it says two notices (25 Dec 2026).
Entries keep their number, so saved links to other articles don't move. Idempotent.   [--check]"""
import json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
HOLD = ['page-1317387383']
changed = []
def put(f, a, b):
    if a != b:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(b)
p = open('papers-data.js', encoding='utf-8').read(); out = p; keys = []
dec = json.JSONDecoder()
for i in HOLD:
    k = re.search(r'"id":\s*"%s"' % re.escape(i), out).start(); a = out.rindex('{', 0, k)
    d, n = dec.raw_decode(out[a:]); m = re.search(r'img-([a-z0-9]+)\.jpg', d.get('img', ''))
    if m: keys.append(m[1])
    stub = {'id': i, 'y': d['y'], 'bs': ['privacy-hold'], 'img': '', 'head': 'Held for review', 'cap': '', 'date': '%d-01-01' % d['y'], 'cite': '', 'who': [], 'privacyHold': True, 'section': 'news'}
    if d != stub: out = out[:a] + json.dumps(stub) + out[a + n:]
put('papers-data.js', p, out)
f = open('family-media-list.js', encoding='utf-8').read(); g = f
for k in keys: g = re.sub(r'(?<=[\' ])%s ?' % k, '', g)
g = re.sub(r" (?=',?\n)", '', g)
put('family-media-list.js', f, g)
s = open('discoveries-data.js', encoding='utf-8').read(); t = s
a = t.find('"t":"Three notices and a familiar set of names"')
if a >= 0:
    z = t.index('{"y":', a) if '{"y":' in t[a:t.index(';', t.index('"fact"', a))] else t.index('}]', a) + 1
    e = t[a:z]
    for o, n in [('Three notices and a familiar', 'Two notices and a familiar'), (' in both notices and in Rosie Davidson’s 1962 notice.', ' in both notices.'),
                 ('June 7, 1962, p. 1, January 10', 'January 10')]:
        assert e.count(o) == 1, o; e = e.replace(o, n)
    e = re.sub(r',"fact":\{"n":3,"t":"notices name the same daughter[^"]*"\}', '', e)
    t = t[:a] + e + t[z:]
put('discoveries-data.js', s, t)
print('would change' if changed and CHECK else 'updated' if changed else 'up to date', ', '.join(changed)); sys.exit(bool(changed and CHECK))
