#!/usr/bin/env python3
"""Harris family portraits: take off a name the dates rule out (Christmas review, 25 Dec 2026).

Two portraits carry the tree's title naming Deborah (Jennings) beside Leonard S. Harris. Deborah Jennings died in 1859
and Leonard was born in 1883, so she can't be the woman pictured. The title now names only Winfield and Leonard, and the
caption asks who she is. Nobody is put in her place without evidence. Safe to run twice.

Run:  python3 tools/portrait_names_25dec.py [--check], then tools/version_tags.py
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = 'Winfield Scott, Deborah (Jennings) and Leonard S. Harris'
NEW = 'Winfield Scott Harris and Leonard S. Harris'
ASK = 'The family tree names the woman as Deborah Jennings, but she died in 1859 and Leonard was born in 1883, so the woman in the photo is someone else.'
FILES = ['album-records-data.js', 'storymap.html', 'mysteries-trial.html', 'tools/whats_new_snapshot.json'] + \
        sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'wheel*.html')))
# the caption key straight after the title (album, StoryMap, Wheel and Mysteries each spell it their own way)
CAP = re.compile(r'(' + re.escape(NEW) + r'", ?(?:"(?:y|year)": ?(?:"\d*"|\d+|null), ?)?"(?:c|caption)": ?")((?:Restored copy\.)?)(")')

todo = []
for f in FILES:
    p = os.path.join(ROOT, f)
    if not os.path.exists(p): continue
    s = open(p, encoding='utf-8').read()
    t = CAP.sub(lambda m: m.group(1) + (m.group(2) + ' ' if m.group(2) else '') + ASK + m.group(3), s.replace(OLD, NEW))
    if t != s:
        todo.append('%s (%d titles, %d captions)' % (f, s.count(OLD), t.count(ASK) - s.count(ASK)))
        if '--check' not in sys.argv: open(p, 'w', encoding='utf-8').write(t)
print('portrait_names_25dec: ' + (('needs ' if '--check' in sys.argv else '') + ', '.join(todo) if todo else 'ok'))
if todo and '--check' in sys.argv: sys.exit(1)
