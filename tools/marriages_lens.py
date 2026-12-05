"""Clint's Wheel: a "Marriages" colouring (Harris storytelling chat, Halley's go 4 Dec 2026, 12:04 am).
    python3 -I tools/marriages_lens.py wheel.html wheel-trial-marriages.html Events.csv     (trial)
    python3 -I tools/marriages_lens.py wheel.html wheel.html Events.csv                     (when Halley says "live")
Events.csv is the sheet's Events tab exported as CSV (keep it outside the repo; columns found by header).
Bands: Married once, Widowed and remarried, Divorced and remarried, Not known, Living (its own band, never "not known").
Bands are worked out from the Events tab for every person on the Wheel (5 Dec 2026, 02 Data Engineering F4; this replaced
the hand-kept tools/marriages_table.json, which matched these results for all 64 ancestors it listed; the other 74
Wheel ancestors, "not known" before, now get a band when the Events tab has their marriage): distinct couples in
Marriage rows (so duplicate rows count once); none = 3 not known, one = 0 once, more than one = 2 divorced and remarried
if the person has a Divorce row, else 1 widowed and remarried.
No earlier spouse is named anywhere: the colouring shows only the band. Asserts its target; refuses to run twice.
"""
import sys, json, os, re, csv, collections
src, dst, events_csv = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding='utf-8').read()
assert "key: 'marriages'" not in s, 'already has the Marriages colouring'
EV = list(csv.DictReader(open(events_csv, encoding='utf-8-sig', newline='')))
assert EV and all(c in EV[0] for c in ('Person ID(s)', 'Event')), 'Events.csv needs "Person ID(s)" and "Event" columns'
def _ids(c): return [x for x in re.split(r'[,;\s]+', c or '') if re.fullmatch(r'P\d+', x)]
_couples, _div = collections.defaultdict(set), collections.defaultdict(int)
for r in EV:
    e = r['Event'].strip().lower()
    for pid in _ids(r['Person ID(s)']):
        if e == 'marriage': _couples[pid].add(tuple(sorted(_ids(r['Person ID(s)']))))
        if 'divorc' in e: _div[pid] += 1
def _band(pid):
    n = len(_couples[pid])
    return 3 if n == 0 else 0 if n == 1 else (2 if _div[pid] else 1)
_anc = json.loads(re.search(r'const ANCESTORS = (\{.*?\});\n', s, flags=re.S).group(1))
TABLE = {v['pid']: _band(v['pid']) for v in _anc.values() if v.get('pid') and not v.get('private')}
anchor = "      { key: 'names', group: 'who', label: 'Shared first names',"
assert s.count(anchor) == 1, 'Shared first names entry not found once'
entry = ("      { key: 'marriages', group: 'who', label: 'Marriages', note: 'How many times each ancestor married, as far as the records go.',\n"
         "        bands: [['Married once', '#5F9A84'], ['Widowed and remarried', '#B0742A'], ['Divorced and remarried', '#7A3E5C'], ['Not known', LENS_BLANK], ['Living', '#D9D3C7']],\n"
         "        band: (p) => { if (lensLiving(p)) return 4; const b = LENS_MARRIAGES[p.pid]; return b === undefined ? 3 : b; } },\n")
s = s.replace(anchor, entry + anchor)
decl = "    const LENS_BLANK = '#EFEBE2';   // nothing known, or a living person\n"
assert s.count(decl) == 1, 'LENS_BLANK line not found once'
s = s.replace(decl, decl + "    // Marriages colouring (4 Dec 2026): hand-kept bands from the sheet's Events tab; see tools/marriages_lens.py\n"
              "    const LENS_MARRIAGES = " + json.dumps(TABLE, separators=(',', ':'), sort_keys=True) + ";\n")
open(dst, 'w', encoding='utf-8').write(s)
print('wrote', dst)
