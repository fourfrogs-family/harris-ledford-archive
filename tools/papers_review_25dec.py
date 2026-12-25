#!/usr/bin/env python3
"""Newspapers: one entry goes to "held for review" like the others, and the story that cited it says two notices (25 Dec 2026).
Entries keep their number, so saved links to other articles don't move. Idempotent.   [--check]"""
import hashlib, html, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
HOLD = '990202a1bc9a7a80'   # matched by hash; round2_fixes_25dec.py then leaves only the year on it
changed = []
def put(f, a, b):
    if a != b:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(b)
p = open('papers-data.js', encoding='utf-8').read(); out = p; keys = []
dec = json.JSONDecoder()
for i in [x for x in re.findall(r'"id":\s*"(page-\d+)"', out) if hashlib.sha256(x.encode()).hexdigest()[:16] == HOLD]:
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
    for o, n in [('Three notices and a familiar', 'Two notices and a familiar'), (r' in both notices and in [^.]*? notice\.', ' in both notices.'),
                 (r'June \d, \d{4}, p\. 1, (?=January 10)', '')]:
        e, k = re.subn(o, n, e); assert k == 1, o
    e = re.sub(r',"fact":\{"n":3,"t":"notices name the same daughter[^"]*"\}', '', e)
    t = t[:a] + e + t[z:]
put('discoveries-data.js', s, t)
# the entry is no longer named among the records a question is looking for (matched by hash)
WANT = '8a05792144ad3b53'
def held(x): return hashlib.sha256(html.unescape(x).encode()).hexdigest()[:16] == WANT
m = open('mysteries.html', encoding='utf-8').read()
put('mysteries.html', m, re.sub(r'<li>([^<]{5,80})</li>', lambda x: '' if held(x[1]) else x[0], m))
j = open('tools/mysteries/solve-data.json', encoding='utf-8').read()
put('tools/mysteries/solve-data.json', j, re.sub(r',\n\s*"([^"\n]{5,80})"(?=\n\s*\])', lambda x: '' if held(x[1]) else x[0], j))
print('would change' if changed and CHECK else 'updated' if changed else 'up to date', ', '.join(changed)); sys.exit(bool(changed and CHECK))
