"""Builds discoveries.html, the cards page for the playful pages, with the shared head and header taken from calendar.html
(the same way tools/highway/make_page.py does), so it starts exactly like every other page.

    python3 -I tools/discoveries/make_discoveries.py calendar.html tools/discoveries/body.html highway.html discoveries.html

The Hillbilly Highway card counts the trips on the branches picked; the trips' branches are read from the built
highway page (HW_TRIPS), so run tools/highway/ first. Stops if the Calendar's head or header has changed shape.
Follows the Discoveries pattern on Halley's site (a card per page). Added 4 Dec 2026 by the site chat.
"""
import sys, re, json

cal_path, body_path, hw_path, out = sys.argv[1:5]
cal = open(cal_path, encoding='utf-8').read()
head = cal[:cal.index('</head>')]
hdr = cal[cal.index('<header class="top">'):cal.index('</header>') + len('</header>')]
t0 = head
head = head.replace('<title>Harris &amp; Ledford Family Archive: Family Calendar</title>',
                    '<title>Discoveries: Harris &amp; Ledford Family Archive</title>').replace('/calendar.html"', '/discoveries.html"')
assert head != t0, 'Calendar title or address not found'
assert '<meta name="robots" content="noindex" />' in head, 'noindex line missing from the Calendar head'
# Keep the shared lines of the Calendar's first style block (header, pills) and drop the Calendar's own.
i = head.index('<style>'); j = head.index('</style>', i)
keep = []
for ln in head[i:j].split('\n'):
    keep.append(ln)
    if '@media (max-width:640px){ .pl-long' in ln: break
else:
    raise SystemExit('Calendar pill styles not found')
head = head[:i] + '\n'.join(keep) + '\n  @media (max-width:640px){ header.top { padding-left:16px; padding-right:16px; } }\n' + head[j:]
assert '.monthhead' not in head and '#pills' in head
hdr = hdr.replace('<span class="site-tab is-current" aria-current="page">Calendar</span>', '<a href="calendar.html" class="site-tab">Calendar</a>')
assert 'is-current' not in hdr and 'id="pills"' in hdr
hdr = hdr.replace('<a href="discoveries.html" class="site-tab">Discoveries</a>', '<a href="discoveries.html" class="site-tab is-current" aria-current="page">Discoveries</a>')
assert hdr.count('aria-current="page">Discoveries') == 1, 'Discoveries tab not found in the Calendar header'

hw = open(hw_path, encoding='utf-8').read()
m = re.search(r'const HW_TRIPS = ', hw)
assert m, 'no HW_TRIPS in the highway page: run tools/highway/ first'
trips, _ = json.JSONDecoder().raw_decode(hw[m.end():])
data = 'var DISC_HIGHWAY = ' + json.dumps([t['b'] for t in trips]) + ';'

body = open(body_path, encoding='utf-8').read()
assert '@@HEADER@@' in body and '/*DISC-START*//*DISC-END*/' in body
body = body.replace('@@HEADER@@', hdr).replace('/*DISC-START*//*DISC-END*/', '/*DISC-START*/' + data + '/*DISC-END*/')
open(out, 'w', encoding='utf-8').write(head + body)
print('wrote', out, '(%d highway trips)' % len(trips))
