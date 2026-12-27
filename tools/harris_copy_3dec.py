"""Clint's StoryMap and Timeline words (Halley, 3 Dec 2026, about 10:40 pm). Harris & Ledford site only: the data is his.

  C1 "the tree": visitors won't know who "the tree" is. Where a stop or crossing is already marked as unproven (dashed
     line, dashed timeline card, the stop's "Unproven" box), the "The tree says / has / names" lead-in goes and the fact
     is said plainly. Where the tree has to stay the subject, it is named: "John Carl Harris's family tree on Ancestry".
     (The Wheel pages' ~121 mentions go to the Harris QC chat as a change request, with his sheet updated to match.)
  C2 the Stockmann stop: "The pin marks the country; his home town has not been found." comes out of the text; the stop
     is drawn as a wide hollow ring instead of a dot, and the Map key gains "Wide ring: only the country is known"
     (shown only when such a stop is on the map). The ring code is generic: any era with "area": true gets it.
Run from the repo root; safe to run again ("already" when done). Every replacement asserts it found its target.
    python3 -I tools/harris_copy_3dec.py
"""
def load(p): return open(p, encoding='utf-8').read()
def save(p, s): open(p, 'w', encoding='utf-8').write(s)

JH = "John Carl Harris's family tree on Ancestry"
EDITS = [
    ("The family tree carries the Harris name further back, to a Cotswold village", "The Harris name goes further back, to a Cotswold village"),
    ("The family tree takes the Brewers back to London and tidewater Virginia by 1635", "The Brewers go back to London and tidewater Virginia by 1635"),
    ("The family tree traces one Davidson grandmother to the north of Ireland", "One Davidson grandmother's family goes back to the north of Ireland"),
    ("At its furthest reach the family tree puts the Harris name in an Essex parish by the Thames mouth.", "At its furthest reach the Harris name goes back to an Essex parish by the Thames mouth."),
    ("The tree names a John Harris at Prittlewell, near Rochford, before 1425, his son Sir William Harris, a knight, and a grandson John Arthur Harris, born there in 1475.",
     "A John Harris lived at Prittlewell, near Rochford, before 1425, with his son Sir William Harris, a knight, and a grandson John Arthur Harris, born there in 1475."),
    ("Unproven: this stop comes from the family tree on Ancestry and no record", f"Unproven: this stop comes from {JH} and no record"),
    ("The family tree carries the Harris name back to a Cotswold village.", "The Harris name goes back to a Cotswold village."),
    ("The tree places William Harris at Hatherop, where he died in 1599, and says his son Thomas was born there in 1590.",
     "William Harris died at Hatherop in 1599; his son Thomas was born there in 1590."),
    ("By 1634 the tree has the family across the Atlantic, on the north shore of Boston Harbor.", "By 1634 the family was across the Atlantic, on the north shore of Boston Harbor."),
    ("The tree says Thomas Harris died at Chelsea, then called Winnisimmet, on 11 April 1634, and that his widow Elizabeth died at Charlestown in 1670.",
     "Thomas Harris died at Chelsea, then called Winnisimmet, on 11 April 1634, and his widow Elizabeth died at Charlestown in 1670."),
    ("The tree has Daniel Harris and Mary Weld at Middletown, where their son Thomas was born on 20 May 1657.",
     "Daniel Harris and Mary Weld lived at Middletown, where their son Thomas was born on 20 May 1657."),
    ("the tree brings the Coleys and Pruddens from Hertfordshire to Milford, Connecticut", "the Coleys and Pruddens came from Hertfordshire to Milford, Connecticut"),
    ("Unproven: the tree makes Andrew Harris (born 1765)", f"Unproven: {JH} makes Andrew Harris (born 1765)"),
    ("Unproven: both deaths come from the tree without a source", f"Unproven: both deaths come from {JH}, without a source"),
    ("Unproven: the tree merges two Stockmann couples", f"Unproven: {JH} merges two Stockmann couples"),
    ("before the marriage the tree gives for her parents", f"before the marriage {JH} gives for her parents"),
    ("The tree takes the Brewers back to a Somerset market town.", "The Brewers go back to a Somerset market town."),
    ("The tree says Joseph Brewer was born at Chard in 1500 and his son William in Somerset in 1520.", "Joseph Brewer was born at Chard in 1500 and his son William in Somerset in 1520."),
    ("The family tree starts the Brewers in London.", "The Brewers start in London."),
    ("The tree says John Brewer was born in London in 1600 and died in Isle of Wight County, Virginia, in 1669.",
     "John Brewer was born in London in 1600 and died in Isle of Wight County, Virginia, in 1669."),
    ("The earliest Brewer generations in the tree have dates", f"The earliest Brewer generations in {JH} have dates"),
    ("By 1635 the tree has the Brewers on the south side of the James River.", "By 1635 the Brewers were on the south side of the James River."),
    ("whose parents are not in the tree, and the tree gives him two overlapping families", f"whose parents are not in {JH}, which gives him two overlapping families"),
    ("The tree says John McConnell was born in the north of Ireland in 1721 and died in Iredell County, North Carolina, in 1801.",
     "John McConnell was born in the north of Ireland in 1721 and died in Iredell County, North Carolina, in 1801."),
    ("Unproven: this is the shortest branch in the tree", f"Unproven: this is the shortest branch in {JH}"),
    ("The tree has John Percy Harris born at Hatherop in 1513.", "John Percy Harris was born at Hatherop in 1513."),
    ("in 1634, the first of the family the tree places in America", "in 1634, the first of the family in America"),
    ("Filed under Taylor Ledford in the family tree.", f"Filed under Taylor Ledford in {JH}."),
    ("crossing, which rests on the family tree alone", f"crossing, which rests on {JH} alone"),
    ("and the tree does not say where in Germany the Stockmanns came from", f"and {JH} does not say where in Germany the Stockmanns came from"),
    ("in the five crossings the family tree records, the family left", "in five crossings, the family left"),
    ("crossings that rest on the family tree alone and are not yet proven", f"crossings that rest on {JH} alone and are not yet proven"),
    # C2
    ('"hook": "Hermann Stockmann was born in Germany in 1818. The pin marks the country; his home town has not been found."',
     '"hook": "Hermann Stockmann was born in Germany in 1818.", "area": true'),
]

RING_CSS = '''    /* a stop pinned to a country, not a town (Halley, 3 Dec 2026): a wide hollow ring instead of a dot; the Map key says so */
    .era-pin-wrapper.era-pin-area .era-pin-dot { width: 30px; height: 30px; margin: -3px; background-color: transparent; border-width: 2.5px; box-shadow: 0 0 0 1px rgba(255,255,255,.9); }
    .era-pin-wrapper.era-pin-area.active .era-pin-dot { background-color: color-mix(in srgb, var(--pin, var(--branch-color)) 22%, transparent); transform: scale(1.3); }
    .era-pin-dot {'''
LEGEND = '''        <div id="legend-area-row" class="flex items-center gap-2" style="display:none">
          <span class="inline-block rounded-full" style="box-sizing:border-box;width:20px;height:20px;border:2.5px solid var(--branch-color)"></span>
          <span>Wide ring: only the country is known</span>
        </div>
        <div id="legend-lore-row"'''

p = 'storymap.html'; s = load(p); print(p)
for old, new in EDITS:
    if old not in s:
        assert new in s, f'not found: {old[:70]}'
        print('  already:', new[:60]); continue
    print(f'  done ({s.count(old)}x):', new[:60]); s = s.replace(old, new)
def once(s, old, new, label):
    if new in s: print('  already:', label); return s
    assert s.count(old) == 1, f'{label}: target found {s.count(old)} times'
    print('  done:', label); return s.replace(old, new)
s = once(s, '    .era-pin-dot {', RING_CSS, 'C2 ring style')
s = once(s, 'html: `<div class="era-pin-wrapper era-pin-idx-${localIdx}">', 'html: `<div class="era-pin-wrapper era-pin-idx-${localIdx}${era.area ? \' era-pin-area\' : \'\'}">', 'C2 ring pin')
s = once(s, '      branchEras.forEach((era, localIdx) => {\n        if (!Number.isFinite(era.lat) || !Number.isFinite(era.lng)) return;\n',
            '      { const ar = document.getElementById(\'legend-area-row\'); if (ar) ar.style.display = branchEras.some((e) => e.area) ? \'\' : \'none\'; }   // C2\n'
            '      branchEras.forEach((era, localIdx) => {\n        if (!Number.isFinite(era.lat) || !Number.isFinite(era.lng)) return;\n', 'C2 key line shows when a ring is on the map')
s = once(s, '        <div id="legend-lore-row"', LEGEND, 'C2 key line')
save(p, s)
print('Harris copy done.')
