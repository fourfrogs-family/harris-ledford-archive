"""Fictional checks for tools/whole_family_gedcom.py: which GEDCOM death entries count as evidence of death.
Council review 13 Dec 2026: a DEAT that holds only an inconclusive research note must not mark someone deceased.
Run: python3 tools/test_whole_family_death.py   (no private files needed)"""
import re, os
src = open(os.path.join(os.path.dirname(__file__), 'whole_family_gedcom.py'), encoding='utf-8').read()
block = src[src.index('NOT_A_DEATH = '):src.index('def dead(i):')]
g = {'re': re}; exec(block, g)
def D(val='', **kids): return {'tag': 'DEAT', 'val': val, 'kids': [{'tag': k, 'val': v, 'kids': []} for k, v in kids.items()]}
cases = [  # (fictional entry, counts as evidence of death?)
    (D(NOTE='Searched county death index 1940-1990, nothing found'), False),   # inconclusive note only
    (D(SOUR='@S1@'), False),                                                 # a citation alone
    (D(NOTE='maybe died young', SOUR='@S1@'), False),
    (D(), False),                                                            # empty structure
    (D(DATE='Unknown'), False), (D(DATE='Living'), False), (D(DATE='?'), False), (D(PLAC='unknown'), False),
    (D('Y'), True),                                                          # explicit affirmative
    (D(DATE='14 OCT 1941'), True), (D(DATE='ABT 1900', NOTE='family story'), True),
    (D(PLAC='Sample Town, Ohio'), True), (D(AGE='72y'), True), (D(CAUS='influenza'), True),
]
bad = [(c, want) for c, want in cases if g['death_asserted'](c) != want]
for c, want in bad: print('FAIL', c, 'expected', want)
print('%d/%d death-evidence cases pass' % (len(cases) - len(bad), len(cases)))
raise SystemExit(1 if bad else 0)
