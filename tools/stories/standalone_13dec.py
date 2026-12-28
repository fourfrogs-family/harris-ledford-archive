#!/usr/bin/env python3
"""Stories that lean on first names now name people in full at first mention (Halley, 13 Dec 2026:
a story opened through Surprise me must stand on its own). The sheet (Family Lore, column F) was
changed first; this applies the same wording to the site files and the lore tools' own data, so a
re-run of an older tool doesn't bring the old wording back. Safe to run again.
  python3 tools/stories/standalone_13dec.py [--check]
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIXES = [
    ("When his son was three, Winfield left Kansas", "When his son Leonard was three, Winfield Scott Harris left Kansas"),
    ("Hearing his father was ill, Winfield went home", "Hearing that his father, Leonard B. Harris, was ill, Winfield Scott Harris went home"),
    ("After Winfield died in 1898, Lizzie Harris kept farming", "After her husband, Winfield Scott Harris, died in 1898, Lizzie Stenson Harris kept farming"),
    ("Lucy's story says John Lunsford's father, William, was the jailer", "Lucy Brewer Lunsford's story says her father-in-law, William Buckner Lunsford, was the jailer"),
    ("Lucy, about fifteen, rode behind her father on his horse", "Lucy Brewer, about fifteen, rode behind her father, Joseph Brewer, on his horse"),
    ("Two days after the wedding, a jolt wagon took Lucy and Johnny", "Two days after their wedding in 1912, a jolt wagon took Lucy Brewer and Johnny Lunsford"),
    ("Lucy was weeks from having her first baby. She and Grandma Lunsford were", "Lucy Brewer Lunsford was weeks from having her first baby. She and her mother-in-law, Susan Dixon Lunsford, were"),
]
FILES = ['storymap.html', 'wheel.html', 'discoveries-data.js', 'tools/stories/lore_13dec_data.py',
         'tools/stories/lore_4dec.py', 'tools/cards/cards_text.py']
check = '--check' in sys.argv
stale = []
for f in FILES:
    p = os.path.join(ROOT, f)
    if not os.path.exists(p):
        continue
    s = open(p, encoding='utf-8').read(); n = s
    for a, b in FIXES:
        n = n.replace(a, b)
    if n != s:
        stale.append(f)
        if not check:
            open(p, 'w', encoding='utf-8').write(n)
print(('out of date: ' if check else 'updated: ') + ', '.join(stale) if stale else 'up to date')
sys.exit(1 if check and stale else 0)
