"""Builds the family trading cards trial page from tools/cards/body.html, with the shared head and header taken from calendar.html,
so it starts exactly like every other page (Home, Bigger text, section switch, branch pills).

    python3 -I tools/cards/make_page.py calendar.html tools/cards/body.html OUT.html
    python3 -I tools/cards/build_cards.py wheel.html OUT.html

Run make_page first, then build_highway to fill in the cards. Stops if the Calendar's head or header has changed
shape. Copied from tools/highway/make_page.py on 4 Dec 2026 by the trading cards chat.
"""
import sys
cal_path, body_path, out = sys.argv[1:4]
cal = open(cal_path, encoding='utf-8').read()
head = cal[:cal.index('</head>')]
hdr = cal[cal.index('<header class="top">'):cal.index('</header>') + len('</header>')]
name = out.rsplit('/', 1)[-1]
t0 = head
head = head.replace('<title>Harris &amp; Ledford Family Archive: Family Calendar</title>',
                    '<title>Family trading cards: Harris &amp; Ledford Family Archive</title>').replace('/calendar.html"', '/' + name + '"')
assert head != t0, 'Calendar title or address not found'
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
body = open(body_path, encoding='utf-8').read()
assert '@@HEADER@@' in body
open(out, 'w', encoding='utf-8').write(head + body.replace('@@HEADER@@', hdr))
print('wrote', out)
