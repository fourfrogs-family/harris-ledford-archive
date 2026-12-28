"""Discoveries goes live on Clint's site (founder, 6 Dec 2026, 3:43 am: "get discovery live on his page";
the family has no links yet, so addresses may change).

    python3 -I tools/discoveries_live_6dec.py        (run from the repo root; refuses a second run)

1. Every page with the section switch gets a Discoveries tab after Calendar, as on the model site. On phones
   (under 400 px) the tabs size to their words, as on the model, so "Discoveries" fits.
2. highway-trial.html becomes highway.html (the card, the page's own address and the builders follow).
3. The two builders mark Discoveries as the current tab on discoveries.html and on the Highway page.
Then rebuild, in this order:
    python3 -I tools/highway/make_page.py calendar.html tools/highway/body.html highway.html
    python3 -I tools/highway/build_highway.py wheel.html highway.html
    python3 -I tools/discoveries/make_discoveries.py calendar.html tools/discoveries/body.html highway.html discoveries.html
    python3 -I tools/focus_room.py highway.html discoveries.html   (puts the focus-ring block back at the end of <head>)
"""
import os, re, subprocess, sys

TAB = '<a href="discoveries.html" class="site-tab">Discoveries</a>'
CAL_CUR = '<span class="site-tab is-current" aria-current="page">Calendar</span>'
CAL_LINK = '<a href="calendar.html" class="site-tab">Calendar</a>'
EQUAL = 'nav.site-nav .site-tab{flex:1 1 0!important;'
WORDS = 'nav.site-nav .site-tab{flex:1 1 auto!important;'
BUILT = {'discoveries.html', 'highway-trial.html', 'highway.html'}

if os.path.exists('highway.html') or 'discoveries.html" class="site-tab"' in open('calendar.html', encoding='utf-8').read():
    sys.exit('Already run: highway.html exists or the Calendar already has a Discoveries tab.')

# 1. Tab on every hand-kept page
pages = sorted(f for f in os.listdir('.') if f.endswith('.html') and f not in BUILT)
done = []
for f in pages:
    s = open(f, encoding='utf-8').read()
    if '<nav class="site-nav"' not in s:
        continue
    n = s.count(CAL_CUR) + s.count(CAL_LINK)
    assert n == 1, (f, n)
    for cal in (CAL_CUR, CAL_LINK):
        m = re.search(r'(\n[ \t]*)' + re.escape(cal), s)
        if m:
            s = s[:m.end()] + m.group(1) + TAB + s[m.end():]
    assert s.count(TAB) == 1, f
    # Under 400 px the tabs were forced to equal widths (a 4-tab fix); with 5 tabs "Discoveries" no longer fit.
    # Size them to their words instead, as the model site does.
    s = s.replace(EQUAL, WORDS)
    open(f, 'w', encoding='utf-8').write(s)
    done.append(f)
print('Discoveries tab added to', len(done), 'pages:', ', '.join(done))

# 2. Rename the Highway page
subprocess.run(['git', 'mv', 'highway-trial.html', 'highway.html'], check=True)

def edit(path, pairs):
    s = open(path, encoding='utf-8').read()
    for old, new, count in pairs:
        assert s.count(old) == count, (path, old, s.count(old))
        s = s.replace(old, new)
    open(path, 'w', encoding='utf-8').write(s)

edit('tools/discoveries/body.html', [('href="highway-trial.html"', 'href="highway.html"', 1)])
edit('tools/discoveries/make_discoveries.py', [('highway-trial.html', 'highway.html', 1)])
edit('tools/highway/build_highway.py', [('highway-trial.html', 'highway.html', 1)])
edit('tools/highway/body.html', [('The Hillbilly Highway (trial, 4 Dec 2026).', 'The Hillbilly Highway (4 Dec 2026; live 6 Dec 2026).', 1)])

# 3. Builders: Discoveries is the current tab
cur = '<a href="discoveries.html" class="site-tab is-current" aria-current="page">Discoveries</a>'
for b in ('tools/highway/make_page.py', 'tools/discoveries/make_discoveries.py'):
    edit(b, [("assert 'is-current' not in hdr and 'id=\"pills\"' in hdr",
              "assert 'is-current' not in hdr and 'id=\"pills\"' in hdr\n"
              "hdr = hdr.replace('" + TAB + "', '" + cur + "')\n"
              "assert hdr.count('aria-current=\"page\">Discoveries') == 1, 'Discoveries tab not found in the Calendar header'", 1)])
print('Renamed highway-trial.html to highway.html; builders updated. Now run the three rebuild lines.')
