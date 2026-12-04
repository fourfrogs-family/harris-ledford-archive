"""Clint's Wheel: a "Marriages" colouring (Harris storytelling chat, Halley's go 4 Dec 2026, 12:04 am).
    python3 -I tools/marriages_lens.py wheel.html wheel-trial-marriages.html     (trial)
    python3 -I tools/marriages_lens.py wheel.html wheel.html                     (when Halley says "live")
Bands: Married once, Widowed and remarried, Divorced and remarried, Not known, Living (its own band, never "not known").
The table is hand-kept (counted from the sheet's Events tab on 4 Dec 2026, 12:30 am; duplicate rows ignored), so it
doesn't depend on the Events tab's duplicates: 0 once, 1 widowed and remarried, 2 divorced and remarried, 3 not known.
No earlier spouse is named anywhere: the colouring shows only the band. Asserts its target; refuses to run twice.
"""
import sys, json, os
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
assert "key: 'marriages'" not in s, 'already has the Marriages colouring'
TABLE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'marriages_table.json')))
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
