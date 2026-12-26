#!/usr/bin/env python3
"""Clint's pictures: three Desk data flags, settled by the Research frog (26 Dec 2026). Idempotent.
     python3 tools/picture_flags_26dec.py [--check]
Source: captions-26dec/clint-picture-flags-settled-v1.md (project folder).
  1. Six pictures lose a year that no source gives (Images!D blank, Ancestry title has none). If a record later dates
     one, put the year back with that source. Carl Ledford's portrait also loses the Wheel's "gy": 1964.
  2. The two Harry Barnett pictures were numbered the wrong way round: img-bia9gu6n7h is 2 of 2, img-ykz3hqcdei 1 of 2.
  3. img-q47nqmf4yz shows Leonard with two women: "Leonard Stenson Harris with two women, 1930s" (no "unnamed" in a title).
Samuel Harris's birth year (flag 4) waits for the Desk readback; not here.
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


files = [p for p in sorted(set(glob.glob('*.html') + glob.glob('*.js'))) if 'trial' not in p]
for p in files:
    s0 = s = open(p, encoding='utf-8').read()
    for f in NOYEAR + list(NUM):
        if f not in s: continue
        for a, z in objects(s, f):
            s = s[:a] + fix(s[a:z], f) + s[z:]
    s = s.replace(OLD_T, NEW_T)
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
