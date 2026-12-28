#!/usr/bin/env python3
"""Clint's site: 28 new Family Lore story cards (13 Dec 2026, thread "Harvest new lore and fun facts").

Data: tools/stories/lore_13dec_data.py (NEW cards, TOPICS, STARS, FACTS). The master sheet's Family Lore tab
holds the same rows first (it is the source of truth); this copies them to the site. Appends to FAMILY_LORE in
storymap.html (appended, never inserted, so existing story numbers don't move), rebuilds the Wheel's
STORY-PEOPLE / STORY-TEXT blocks from FAMILY_LORE, and writes the Bookshelf tables (STORY_TOPICS, STORY_STARS,
STORY_FACTS) in tools/build_discoveries.py. Safe to run again (matched on title). Then run
    python3 -I tools/build_discoveries.py
Visitor text follows the 12 Dec plain-text rule: certainty is said in the opener ("In his memoir",
"John Carl Harris's notes say", "The 1950 census"), living people are never named.
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lore_13dec_data import NEW, TOPICS, STARS, FACTS   # noqa: E402

CLEARED = {   # titles Halley has cleared to show despite an 'Ask the family' note (13 Dec 2026, 9:16 pm PT: "OK on clint's stories")
    'Singing with the sopranos', 'Checkers till milking time', 'Over the road, and coon hunting', 'Up the road for work',
}
KEY = 'const FAMILY_LORE = '
SITE_KEYS = ('year', 'title', 'place', 'b', 'lk', 'f', 'desc', 'll', 'pid', 'who')


def grab(t, key):
    i = t.index(key) + len(key)
    obj, n = json.JSONDecoder().raw_decode(t[i:])
    return obj, i, i + n


def py_list(items, indent):
    return '[' + ', '.join(repr(x) for x in items) + ']'


def update_builder():
    path = 'tools/build_discoveries.py'
    s = open(path, encoding='utf-8').read()
    topics, a, b = None, None, None
    m = re.search(r'STORY_TOPICS = \{', s)
    end = s.index('\n}\n', m.start()) + 2
    block = s[m.start():end]
    cur = {}
    exec(block, {}, cur)
    T = cur['STORY_TOPICS']
    for k, v in TOPICS.items():
        T.setdefault(k, [])
        T[k] += [t for t in v if t not in T[k]]
    lines = ['STORY_TOPICS = {', '    # The site chat\'s sort of Clint\'s stories into the model\'s topics (6 Dec 2026; 13 Dec additions); the owner can move any.']
    for k, v in T.items():
        lines.append('    %r: %s,' % (k, py_list(v, 8)))
    lines.append('}')
    s = s[:m.start()] + '\n'.join(lines) + s[end:]
    m = re.search(r'STORY_STARS = \[[^\n]*\n', s)
    end = s.index('\n]\n', m.start()) + 2
    cur = {}
    exec(s[m.start():end], {}, cur)
    S = cur['STORY_STARS'] + [t for t in STARS if t not in cur['STORY_STARS']]
    s = s[:m.start()] + 'STORY_STARS = [   # Surprise me draws from these (15 Dec 2026 shelf: the first 15 plus 15 new picks)\n    ' + ',\n    '.join(repr(t) for t in S) + ',\n' + s[end - 1:]
    m = re.search(r'STORY_FACTS = \{[^\n]*\n', s)
    end = s.index('\n}\n', m.start()) + 2
    cur = {}
    exec(s[m.start():end], {}, cur)
    F = cur['STORY_FACTS']
    for k, v in FACTS.items():
        F.setdefault(k, v)
    s = s[:m.start()] + 'STORY_FACTS = {   # from the Bookshelf stories, in their own words (Numbers audit 7 Dec 2026; 13 Dec additions)\n' + ''.join('    %r: %r,\n' % (k, v) for k, v in F.items()) + s[end - 1:]
    open(path, 'w', encoding='utf-8').write(s)
    print('%s: %d topics, %d stars, %d story facts' % (path, len(T), len(S), len(F)))


def main():
    t = open('storymap.html', encoding='utf-8').read()
    L, a, b = grab(t, KEY)
    # Share gate (06 F-63a): a card whose share note says "Ask the family before publishing" stays off the site
    # until Halley clears it (add its title to CLEARED). It is taken out again if an earlier run put it in.
    held = {c['title'] for c in NEW if 'Ask the family' in (c.get('share') or '') and c['title'] not in CLEARED}
    L = [x for x in L if x['title'] not in held]
    have = {x['title'] for x in L}
    added = 0
    for c in NEW:
        if c['title'] in have or c['title'] in held:
            continue
        x = {k: c.get(k, '') for k in SITE_KEYS}
        if not x['pid']:
            x.pop('pid')
        L.append(x)
        added += 1
    t = t[:a] + json.dumps(L, ensure_ascii=False) + t[b:]
    open('storymap.html', 'w', encoding='utf-8').write(t)
    print('storymap.html: %d stories (%d added, %d held back: %s)' % (len(L), added, len(held), ', '.join(sorted(held))))
    sp, st = {}, {}
    for x in L:
        for p in x['who']:
            sp.setdefault(p, []).append(x['title'])
        st[x['title']] = {'y': x['year'], 'p': x['place'], 'd': x['desc']}
    for f in ['wheel.html'] + sorted(glob.glob('wheel-trial-*.html')):
        w = open(f, encoding='utf-8').read()
        for tag, obj in (('STORY-PEOPLE', sp), ('STORY-TEXT', st)):
            s0, e0 = '/*%s-START*/' % tag, '/*%s-END*/' % tag
            if s0 not in w:
                continue
            w = w[:w.index(s0) + len(s0)] + json.dumps(obj, ensure_ascii=False) + w[w.index(e0):]
        open(f, 'w', encoding='utf-8').write(w)
        print('%s: stories for %d people' % (f, len(sp)))
    update_builder()


if __name__ == '__main__':
    main()
