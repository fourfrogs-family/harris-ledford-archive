"""Builds Clint's discoveries.html from the model site's Discoveries page, so his site has the same Crossings,
Bookshelf and Numbers (founder, 6 Dec 2026, 10:45 am: "clint's site ... should still have crossings and bookshelf
and numbers, too. just numbers only showing graphs that have been approved"). The Hillbilly Highway keeps its
card and gets a tab in Discoveries' own row. No Subway map on this site yet.

    python3 -I tools/build_discoveries.py                      (writes discoveries-data.js from this site's pages)
    python3 -I tools/discoveries/make_full_discoveries.py      (writes discoveries.html)
    python3 -I tools/focus_room.py discoveries.html

The model page is pinned in tools/discoveries/model_discoveries.html (georgeson-hiam 55aed7f, 6 Dec 2026). Numbers
there already shows only the approved charts (At your age, Branch trading cards, Miles travelled, Name river,
Birthdays and weddings, Countries; the Generation ladder came off on 6 Dec). Every edit below must match exactly
once (or the stated count), so a newer model that has moved stops the build instead of producing a wrong page.
Replaces tools/discoveries/make_discoveries.py (the 4 Dec cards-only page).
"""
import re, sys

MODEL = 'tools/discoveries/model_discoveries.html'
s = open(MODEL, encoding='utf-8').read()
cal = open('calendar.html', encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit('model has changed: %r found %d times, expected %d' % (old[:70], n, count))
    s = s.replace(old, new)


# 1. Head lines: this site's own (from its Calendar), with this page's title and address.
a, b = s.index('<meta charset="UTF-8" />'), s.index('<link rel="preconnect"')
ca, cb = cal.index('<meta charset="UTF-8" />'), cal.index('<link rel="preconnect"')
head = cal[ca:cb]
t0 = head
head = head.replace('<title>Harris &amp; Ledford Family Archive: Family Calendar</title>',
                    '<title>Discoveries: Harris &amp; Ledford Family Archive</title>').replace('/calendar.html"', '/discoveries.html"')
assert head != t0 and '<meta name="robots" content="noindex" />' in head, 'Calendar head has changed shape'
s = s[:a] + head + s[b:]

# 2. Branches: keys, names and colours.
KEY = [('georgeson', 'harris', 'Georgeson', 'Harris', '#3B5B8C', '#B5532A'),
       ('rosenow', 'lunsford', 'Rosenow', 'Lunsford', '#7A3E5C', '#2A7F86'),
       ('hiam', 'ledford', 'Hiam', 'Ledford', '#2E5E4E', '#6B4E9B'),
       ('berg', 'gibson', 'Berg', 'Gibson', '#8C5A2B', '#C29A2B')]
rep('--georgeson:#3B5B8C; --rosenow:#7A3E5C; --hiam:#2E5E4E; --berg:#8C5A2B;',
    '--harris:#B5532A; --lunsford:#2A7F86; --ledford:#6B4E9B; --gibson:#C29A2B;')
rep('var(--georgeson) 0 25%, var(--rosenow) 25% 50%, var(--hiam) 50% 75%, var(--berg) 75%',
    'var(--harris) 0 25%, var(--lunsford) 25% 50%, var(--ledford) 50% 75%, var(--gibson) 75%')
rep("var BR = [['georgeson', 'Georgeson'], ['rosenow', 'Rosenow'], ['hiam', 'Hiam'], ['berg', 'Berg']];",
    "var BR = [['harris', 'Harris'], ['lunsford', 'Lunsford'], ['ledford', 'Ledford'], ['gibson', 'Gibson']];")
for old, new, _, _, hx, nx in KEY:
    s = s.replace(hx, nx)   # the branch colours in the card drawings and the race
# One lane per branch across the Atlantic, drawn for the race and not the real route (Europe first).
i = s.index('  var LANES = {'); j = s.index('  };', i) + len('  };')
s = s[:i] + '''  var LANES = {   // [lat, lng] points, Europe first. Clint's site: England to New England, London to Virginia,
                  // Ulster to Virginia; Gibson has no crossing yet but keeps a lane (6 Dec 2026)
    harris:   [[51.3, -5.6], [51.0, -11], [49.0, -30], [43.3, -50], [42.3, -69.5]],
    lunsford: [[50.9, 1.2], [50.0, -5.0], [47.0, -30], [40.5, -50], [37.0, -75.8]],
    ledford:  [[55.2, -6.2], [55.4, -10.5], [51.5, -30], [44.5, -50], [38.6, -74.8]],
    gibson:   [[53.4, -3.2], [52.0, -10.0], [45.0, -30], [39.0, -50], [36.0, -75.4]]
  };''' + s[j:]
i = s.index('  var SUBC = {'); j = s.index('};', i) + 2
s = s[:i] + "  var SUBC = { harris: ['#B5532A'], lunsford: ['#2A7F86'], ledford: ['#6B4E9B'], gibson: ['#C29A2B'] };   // no Subway map on this site yet" + s[j:]
left = [k for k in ('georgeson', 'rosenow', "'hiam'", "'berg'", 'hiam:', 'berg:') if k in s]
assert not left, 'model branch names left: %s' % left

# 3. This site's own files: no lighter-copy picture scripts (no story pictures here yet).
rep('<script src="pictures-web.js?v=28212beb"></script><script src="pictures.js?v=025cdd3f"></script>\n', '')

# 4. Discoveries' own row: no Subway map; the Hillbilly Highway joins as a plain link.
rep('  <a href="discoveries.html?view=subway" data-view="subway" class="site-tab">Subway map</a>\n',
    '  <a href="highway.html" class="site-tab">Hillbilly Highway</a>\n')
i = s.index('    <a class="card" href="discoveries.html?view=subway" data-view="subway">'); j = s.index('    </a>\n', i) + len('    </a>\n')
s = s[:i] + '''    <a class="card" href="highway.html">
      <svg viewBox="0 0 300 110" aria-hidden="true">
        <rect x="14" y="10" width="272" height="92" rx="10" fill="#EEF2F1"/>
        <path d="M40 92 C80 70 110 82 150 60 S230 36 262 22" fill="none" stroke="#6B4E9B" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 9"/>
        <path d="M40 92 C80 70 110 82 150 60 S230 36 262 22" fill="none" stroke="#2A7F86" stroke-width="3" stroke-linecap="round" opacity=".8"/>
        <circle cx="40" cy="92" r="6" fill="#fff" stroke="#1E2421" stroke-width="2.5"/><circle cx="262" cy="22" r="6" fill="#1E2421"/>
      </svg>
      <span class="eyebrow">Up north and home again</span>
      <h2>The Hillbilly Highway</h2>
      <p>Seven family trips between the Kentucky hills and the Ohio mill towns, from 1900 to 2011, each with the wagon, train or car of its day.</p>
      <span class="go">Ride the Hillbilly Highway &rarr;</span>
    </a>
''' + s[j:]
i = s.index('<main id="view-subway" hidden>'); j = s.index('</main>', i) + len('</main>\n')
s = s[:i] + s[j:]
rep("var NOT_LIVE_YET = ['subway'];", "var NOT_LIVE_YET = [];   // no Subway map on this site; nothing else held back")
rep("var VIEWS = { numbers: ['By the numbers', renderNumbers], stories: ['Bookshelf', renderStories], crossings: ['Crossings', renderCrossings], subway: ['Subway map', renderSubway] };",
    "var VIEWS = { numbers: ['By the numbers', renderNumbers], stories: ['Bookshelf', renderStories], crossings: ['Crossings', renderCrossings] };")

# 5. Card words for this family (the model's name its own stories and years).
rep('<p>Charts to play with: who was alive in any year, what they were doing at your age, the four branches as trading cards, names, birthdays and countries.</p>',
    '<p>Charts to play with: what they were doing at your age, the four branches as trading cards, miles travelled, names, birthdays and weddings, and countries.</p>')
rep('<p>Every family story as a book on a shelf, oldest first. Pull one down: a pewter platter in a will, a first waltz at 88, a team of mules.</p>',
    '<p>Every family story as a book on a shelf, oldest first. Pull one down: hoe-cakes at seven, a stagecoach in the rain, Black Snake John.</p>')
rep('Every ocean crossing we know of, from 1615 to 1925:', 'Every ocean crossing we know of, from 1634 to 1865:')
m = re.search(r'<p class="xfine">Four branches, four lanes, and a boat for every family that crossed\.[^<]*</p>', s)
assert m, 'Crossings small print not found'
s = s[:m.start()] + ('<p class="xfine">Four branches, four lanes, and a boat for every family that crossed. Each branch has its own lane, '
                     'drawn for the race and not the real route; each story has its own map. Every crossing here comes from a family tree '
                     'and no ship is named in a record, so each ship is our best guess for its time.</p>') + s[m.end():]

# 6. The countdown's last fact names the person who gathered the research.
#    (Halley gathered this family's too; kept as on the model.)

# 7. The data file's tag follows its contents, so a rebuild never serves a cached copy.
import hashlib
tag = hashlib.sha1(open('discoveries-data.js', 'rb').read()).hexdigest()[:8]
rep('<script src="discoveries-data.js?v=20261203b"></script>', '<script src="discoveries-data.js?v=%s"></script>' % tag)

open('discoveries.html', 'w', encoding='utf-8').write(s)
print('wrote discoveries.html from', MODEL)
