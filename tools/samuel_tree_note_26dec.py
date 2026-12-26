#!/usr/bin/env python3
"""Samuel Harris Sr. (P078): the family tree's 8 June 1697 birth at Fairfield, Connecticut stays on the map, marked as the
tree's (Research call on 06 L-pf-b, 26 Dec 2026; whole-family rule). The Desk's birth is 1696 with no place
(tools/picture_flags_26dec.py). Idempotent:  python3 tools/samuel_tree_note_26dec.py [--check]
Run after picture_flags_26dec.py, before linker, version_tags and secret_share pages."""
import os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
NOTE = 'From a family tree'
REPS = {
    'storymap.html': [('"storyNote": "Samuel Harris, born in Connecticut in 1697, was in Cumberland County',
                       '"storyNote": "John Carl Harris\'s family tree says Samuel Harris was born at Fairfield, Connecticut, in 1697. He was in Cumberland County')],
    'places.html': [(r'(\{"y":1697,"m":6,"d":8,"e":"Birth","p":\[\["Samuel Harris Sr\.","P078"\]\],"b":"harris","k":"\{w\} was born")\}', r'\1,"n":"%s"}' % NOTE)],
    'map-explore-data.js': [(r'(\{"y":1697,"d":"8 June 1697","n":"Samuel Harris Sr\.","pid":"P078","e":"","b":"harris")\}', r'\1,"t":"%s"}' % NOTE)],
}
changed = []
for f, reps in REPS.items():
    s0 = s = open(f, encoding='utf-8').read()
    for a, b in reps:
        s = s.replace(a, b) if not a.startswith('(') else re.sub(a, b, s)
    if s != s0:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(s)
print('changed: ' + ', '.join(changed) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)
