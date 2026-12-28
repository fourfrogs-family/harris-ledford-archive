#!/usr/bin/env python3
"""Pair B's Christmas newspaper batch (25 Dec 2026), as accepted by the Research Desk and read back in the Harris master
(Discoveries rows 217 and 492-494). Idempotent; --check exits 1 if anything would change.
  - two new Gazette summaries at the end of the list, so no address changes (paper=108 and paper=109); no scan, no typed text
  - paper=29 rewritten from two notices a week apart, with a link to each page; its scan, tags and people stay
  - one Surprising Find for paper=29
Bear Branch in the first summary is the Clay County one, so it carries no place link (the family map's is in Leslie County).
Then run tools/secret_share.py pages and tools/version_tags.py."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
NEW = [
 {"id": "page-1317267427", "y": 1982, "bs": ["gibson"], "img": "", "head": "The two lists in Hallie’s notice",
  "cap": "Hallie Sizemore of Bear Branch died in 1982. Her obituary sorted her relatives into two groups. It listed Burley Gibson among her brothers and sisters and Mildred Ledford among her half-sisters. The notice doesn’t say which parent Hallie and Mildred shared.",
  "date": "1982-11-11", "cite": "Source: The Manchester Enterprise, 1982-11-11, p. 8.", "sourceUrl": "https://www.newspapers.com/image/1317267427/",
  "who": [["Burley Gibson", "P338"], ["Mildred Gibson Ledford", "P007"]], "tags": ["Bear Branch", "siblings"], "summaryOnly": True, "section": "obit"},
 {"id": "page-102322370", "y": 1987, "bs": ["gibson"], "img": "", "head": "A service in Oakley, a graveside in Hyden",
  "cap": "Sophia Gibson Stephenson lived in Oakley. Her Cincinnati death notice announced a Wednesday service and a graveside service on Thursday at the Gibson family cemetery in Hyden, Kentucky. It named Burley Gibson and Mildred Ledford together in one sibling list.",
  "date": "1987-06-30", "cite": "Source: The Cincinnati Enquirer, 1987-06-30, p. 22.", "sourceUrl": "https://www.newspapers.com/image/102322370/",
  "who": [["Sophia Gibson Stephenson", "P348"], ["Burley Gibson", "P338"], ["Mildred Gibson Ledford", "P007"]], "tags": ["Oakley", "Hyden", "siblings"], "summaryOnly": True, "section": "obit"},
]
OLD_HEAD, HEAD = "Bertha Ledford’s family gathers at home", "Eight names, then eleven"
OLD_CAP = "Bertha Ledford’s funeral took place at her home on April 1, 1976. The Enterprise recorded her burial at the Ledford Cemetery on Elk Creek. The notice also named her brother Lester Burns in Ohio and her sister Hester Lipps in Kentucky."
CAP = "Both April notices for Bertha Ledford reported eleven surviving children. Count the names in the first and you’ll find only eight. A week later, the Enterprise named all eleven. It also reported her funeral at her home on April 1 and her burial at the Ledford Cemetery on Elk Creek."
OLD_CITE = "The Manchester Enterprise, 1976-04-08, p. 7."
CITE = OLD_CITE + " Earlier notice in the same newspaper, 1976-04-01, p. 5."
URL, URL2 = "https://www.newspapers.com/image/1317363393/", "https://www.newspapers.com/image/1317363134/"
FIND = '{"b": "ledford", "i": 29, "n": 3, "t": "names were missing from the first list. A week later, the paper printed all eleven."}'
LINK2 = "(d.x && /^https:\\/\\/www\\.newspapers\\.com\\/image\\/[0-9]+\\/$/.test(d.x.sourceUrl2 || '') ? '<p><a href=\"' + esc(d.x.sourceUrl2) + '\">View the earlier notice</a></p>' : '')"
out = {}
def rd(f): return out.get(f) or (ROOT / f).read_text(encoding='utf-8')
def swap(s, a, b, n, what):
    if b in s and (a not in s or a in b): return s
    assert s.count(a) == n, f'{what}: expected {n}, found {s.count(a)}'
    return s.replace(a, b)

s = rd('papers-data.js')
i = s.index('"page-1317363393"'); j = s.index('"page-', i + 10); e = s[i:j]
e = swap(e, OLD_HEAD, HEAD, 1, 'title'); e = swap(e, OLD_CAP, CAP, 1, 'text')
e = swap(e, OLD_CITE + '"', CITE + '"', 1, 'citation')
if URL2 not in e: e = swap(e, f'"sourceUrl":"{URL}",', f'"sourceUrl":"{URL}",\n    "sourceUrl2":"{URL2}",', 1, 'link')
s = s[:i] + e + s[j:]
for n in NEW:
    if n['id'] not in s:
        k = s.rindex('\n];'); s = s[:k] + ',\n  ' + json.dumps(n, ensure_ascii=False, separators=(',', ':')) + s[k:]
out['papers-data.js'] = s

s = rd('wheel.html')
i = s.index('"mgz1317363393": {'); j = s.index('"hh": "', i); j = s.index('"}', j); e = s[i:j]
e = swap(e, OLD_HEAD, HEAD, 2, 'Wheel title'); e = swap(e, OLD_CAP, CAP, 1, 'Wheel text'); e = swap(e, OLD_CITE + '"', CITE + '"', 2, 'Wheel citation')
out['wheel.html'] = s[:i] + e + s[j:]

s = rd('discoveries.html')
if FIND not in s: s = swap(s, 'const newspaperFinds=[', 'const newspaperFinds=[' + FIND + ', ', 1, 'finds')
if 'sourceUrl2' not in s:
    a = "'View the original newspaper page')+'</a></p>' : '')"
    assert s.count(a) == 2, 'source link'
    s = s.replace(a, a + ' + ' + LINK2)
out['discoveries.html'] = s

ch = [f for f, t in out.items() if t != (ROOT / f).read_text(encoding='utf-8')]
if '--check' in sys.argv: print('would change ' + ', '.join(ch) if ch else 'up to date'); sys.exit(1 if ch else 0)
for f in ch: (ROOT / f).write_text(out[f], encoding='utf-8')
print('changed: ' + (', '.join(ch) or 'nothing'))
