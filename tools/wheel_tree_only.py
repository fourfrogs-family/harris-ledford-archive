"""Bring the tree-only generations onto Clint's Wheel (Halley's call B, 4 Dec 2026: "i have repeatedly asked for 'tree only'
people to be brought into clint's wheel").

    python3 -I tools/wheel_tree_only.py                 # patches wheel.html (and any wheel-trial-*.html), calendar.html, calendar-data.js
    python3 -I tools/wheel_tree_only.py --data tools/tree_only_ancestors.json

What it does
  - Adds every direct ancestor the sheet held back ("Sheet only: held back (generation 8 or earlier, tree only)", 74 people,
    generations 8 to 17) to ANCESTORS, marked the same way as the tree-only people already on the Wheel: uncertainty
    "Working Theory" and the standard "Unproven: ... John Carl Harris's family tree on Ancestry ..." note.
  - On the Harris line above Leonard B. (everyone above Andrew Harris, ahn 64) adds one sentence saying a records check
    points to a different Andrew, so the line may belong to another family (Harris QC, 3 Dec 2026).
  - Adds the places they need to PLACES, and empties DEEP (the "Further back" lists), since everyone in them is now on the Wheel.
  - On the Calendar, gives those people their Wheel id, so their names link to their card, and changes the label
    "from a family tree, unsourced" to "From a family tree, no other sources" (Clint and Halley, 4 Dec).
The data file is extracted from the Harris Master Sheet (People, Events, Places); re-extract it after sheet changes.
Living people: none (all are born before 1850; asserted). Safe to run again. Added 4 Dec 2026 by the Harris storytelling chat.
"""
import sys, re, json, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from visitor_text import visitor   # viewers get the short, plain version (Halley 12 Dec 2026); full wording stays in the data file

DATA = 'tools/tree_only_ancestors.json'
if '--data' in sys.argv: DATA = sys.argv[sys.argv.index('--data') + 1]
TREE_LABEL = "From a family tree, no other sources"   # Halley's wording, 4 Dec 11:55 am
PROOF = "Unproven: the link to parents comes from John Carl Harris's family tree on Ancestry and no record has been seen yet."
HARRIS_DOUBT = ("A records check in December 2026 suggests Leonard B. Harris's father was a younger Andrew Harris than the one in the tree, "
                "so this Harris line above Leonard B. may belong to another family.")

def grab(t, name):
    m = re.search(r'const ' + name + r' = ', t)
    assert m, 'no ' + name
    obj, end = json.JSONDecoder().raw_decode(t[m.end():])
    return obj, m.end(), m.end() + end

def put(t, name, obj):
    _, a, b = grab(t, name)
    return t[:a] + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + t[b:]

def above_andrew(ahn):
    while ahn > 64: ahn //= 2
    return ahn == 64

def main():
    D = json.load(open(DATA, encoding='utf-8'))
    people, places = D['people'], D['places']
    for p in people: assert int(p['ahn']) >= 128 and p['born'] < 1850, p['name']
    pages = [f for f in ['wheel.html'] + sorted(glob.glob('wheel-trial-*.html')) if os.path.exists(f)]
    for f in pages:
        t = open(f, encoding='utf-8').read()
        A, _, _ = grab(t, 'ANCESTORS'); P, _, _ = grab(t, 'PLACES')
        added = 0
        for p in people:
            e = dict(p['entry'])
            if above_andrew(e['ahn']) and HARRIS_DOUBT not in e['notes']:
                e['notes'] = (e['notes'] + ' ' + HARRIS_DOUBT).strip()
            for k in ('notes', 'proofNote', 'source'):
                if e.get(k): e[k] = visitor(e[k], field=k)
            if str(e['ahn']) not in A: added += 1
            A[str(e['ahn'])] = e
        for k, q in places.items():
            if k not in P: P[k] = q
        A = dict(sorted(A.items(), key=lambda kv: int(kv[0])))
        t = put(t, 'ANCESTORS', A); t = put(t, 'PLACES', P)
        if 'const DEEP = ' in t: t = put(t, 'DEEP', {})
        open(f, 'w', encoding='utf-8').write(t)
        print(f, ': %d added, %d on the Wheel now' % (added, len(A)))
    # Calendar: their names link to their card. Matched on name and year, since a name can belong to two people (two Thomas Harrises).
    by_name = {}
    for p in people:
        e = p['entry']
        yrs = {int(y) for x in e['life'] for y in re.findall(r'\d{4}', x[1])}
        by_name.setdefault(e['name'].lower(), []).append((e['pid'], yrs))
    for f in ['calendar.html', 'calendar-data.js']:
        if not os.path.exists(f): continue
        t = open(f, encoding='utf-8').read(); n = [0, 0]
        def fix(m):
            row = m.group(0)
            ym = re.search(r'"y":(-?\d+)', row); year = int(ym.group(1)) if ym else None
            def one(pm):
                cands = by_name.get(json.loads(pm.group(1)).lower(), [])
                hit = [pid for pid, yrs in cands if year in yrs] or ([cands[0][0]] if len(cands) == 1 else [])
                if len(hit) != 1:
                    if cands: n[1] += 1
                    return pm.group(0)
                n[0] += 1
                return '[' + pm.group(1) + ',"' + hit[0] + '"]'
            return re.sub(r'\[("(?:[^"\\]|\\.)*"),""\]', one, row)
        t = re.sub(r'\{"m":[^{}]*\}', fix, t)
        # Clint (4 Dec): "family tree is a source", so never "unsourced". Halley's wording.
        t = t.replace('"q":"from a family tree, unsourced"', '"q":"' + TREE_LABEL + '"')
        open(f, 'w', encoding='utf-8').write(t)
        print(f, ': %d names now link to the Wheel%s' % (n[0], ', %d left plain (name not matched to one person)' % n[1] if n[1] else ''))

if __name__ == '__main__':
    main()
