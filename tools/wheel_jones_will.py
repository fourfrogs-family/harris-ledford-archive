#!/usr/bin/env python3
"""Add the two pages of Jones Harris's 1845 will (FamilySearch) to Leonard B.
Harris's (P030) Wheel card on Clint's site.

Text comes word for word from the Harris sheet, Images rows 269-270 (Display
title, Display caption, Display source line, Year). Card participant: P030
only, as asked; P044 (the tree's 1765 Andrew) is not tagged on the site.
Run from the repo root: python3 tools/wheel_jones_will.py [wheel.html]
Idempotent: does nothing if the entries are already there.
"""
import json, sys

PAGE = sys.argv[1] if len(sys.argv) > 1 else 'wheel.html'
SRC_LINE = ('Source: FamilySearch, Indiana, Franklin County, Probate Records, '
            'estate case file of Jones Harris (Box 05).')
NEW = {
    'mfs3QHV37B6LTSM': {
        'id': '', 'title': 'Will of Jones Harris, page 1', 'year': '1845',
        'caption': ('Jones Harris writes his will in Franklin County, Indiana, '
                    'leaving one dollar each to the heirs of his sons William '
                    'and Silas and to his son Lewis.'),
        'citation': SRC_LINE, 'type': 'Vital/Church Record',
        'f': 'zrec-P030_Will-of-Jones-Harris-page-1_1845.jpg',
        'sx': SRC_LINE, 'kd': '1845',
        'pp': [['Leonard B. Harris', 'P030']],
        'hk': 'Vital/Church Record · 1845',
        'hh': 'Will of Jones Harris, page 1',
    },
    'mfs3QHJV7B6WXJ5H': {
        'id': '', 'title': 'Will of Jones Harris, page 2', 'year': '1845',
        'caption': ('His estate is shared among Joshua Harris, Margaret Meeker '
                    'and Andrew Harris\'s heirs, "Leonard P. Harris, Mary Smith '
                    'and younger sister name not known".'),
        'citation': SRC_LINE, 'type': 'Vital/Church Record',
        'f': 'zrec-P030_Will-of-Jones-Harris-page-2_1845.jpg',
        'sx': SRC_LINE, 'kd': '1845',
        'pp': [['Leonard B. Harris', 'P030']],
        'hk': 'Vital/Church Record · 1845',
        'hh': 'Will of Jones Harris, page 2',
    },
}
BEFORE = 'mr12763280424175'  # 1850 farm schedule: the will (1845) goes just ahead of it

h = open(PAGE, encoding='utf-8').read()
dec = json.JSONDecoder()

def span(marker):
    i = h.index(marker) + len(marker)
    while h[i] in ' =\t\n':
        i += 1
    obj, n = dec.raw_decode(h[i:])
    return obj, i, i + n

src, s0, s1 = span('const SRC =')
anc, a0, a1 = span('const ANCESTORS =')
if all(k in src for k in NEW):
    print('already there; nothing to do'); sys.exit(0)

src.update(NEW)
p = [v for v in anc.values() if v.get('pid') == 'P030']
assert len(p) == 1, 'P030 not found once'
lst = p[0]['src']
at = lst.index(BEFORE)
for k in reversed(list(NEW)):
    if k not in lst:
        lst.insert(at, k)

# exact serialisation of each block as it is on the page (checked: round-trips byte for byte)
new_src = json.dumps(src, ensure_ascii=False, separators=(', ', ': '))
new_anc = json.dumps(anc, ensure_ascii=False, separators=(',', ':'))
if a0 < s0:
    h = h[:a0] + new_anc + h[a1:s0] + new_src + h[s1:]
else:
    h = h[:s0] + new_src + h[s1:a0] + new_anc + h[a1:]
open(PAGE, 'w', encoding='utf-8').write(h)
print('added', list(NEW), 'to P030; src now', len(lst))
