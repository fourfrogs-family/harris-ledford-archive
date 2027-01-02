#!/usr/bin/env python3
"""Thomas and Daniel Harris as their records have them (Research Desk, 2 Jan 2027, after Council's crossings review).
  Thomas Harris (P106)  baptized at Cheltenham 2 February 1583/84, in Massachusetts by 19 October 1630, dead by March 1633
                        (his widow joined the Charlestown church with her next husband). The tree's Hatherop 1590 and
                        11 April 1634 stay on John Carl's review list and on Family Mysteries (thomas-harris-1630).
  Daniel Harris (P098)  baptized at Newnham, Gloucestershire, 20 September 1621 (the tree has 1626).
  Elizabeth (P107)      no record gives her maiden name; the tree's Hills stays and her note says so.
Source: New England Historical and Genealogical Register, fall 2022, pp. 364-368. Idempotent; stops if neither wording is found.
Run from the archive root, before event_facts, across_accounts and version_tags:  python3 -I tools/harris_1630_2jan.py [--check]"""
import glob, json, re, sys
CHECK = '--check' in sys.argv
buf = {}


def rd(f):
    if f not in buf: t = open(f, encoding='utf-8').read(); buf[f] = [t, t]
    return buf[f][1]


def rep(f, *pairs):
    for a, b in pairs:
        t = rd(f)
        if a in t and not (a in b and b in t): buf[f][1] = t.replace(a, b)
        elif b not in t: sys.exit('harris_1630: neither wording is in %s: %s' % (f, a[:90]))


def person(f, start, pairs, note=''):
    """Replace only inside the object that begins with `start`."""
    t = rd(f); i = t.find(start)
    if i < 0: sys.exit('harris_1630: no %s in %s' % (start, f))
    z = json.JSONDecoder().raw_decode(t[i:])[1]; o = n = t[i:i + z]
    for a, b in pairs:
        if a in n: n = n.replace(a, b)
        elif b not in n: sys.exit('harris_1630: neither wording is in %s: %s' % (f, a[:90]))
    buf[f][1] = t[:i] + n + t[i + z:]


SHIP = 'Thomas Harris asked to become a freeman of Massachusetts in October 1630. He ran a ferry between Winnisimmet, now Chelsea, and Charlestown, and had died by March 1633, when his widow Elizabeth joined the Charlestown church. Their son Daniel was baptized at Newnham, Gloucestershire, in 1621.'
OLD = 'Thomas Harris died at Chelsea, then called Winnisimmet, on 11 April 1634, and his widow Elizabeth died at Charlestown in 1670. Their son Daniel, born in Gloucestershire in 1626, would have crossed as a small boy in the years of the Puritan Great Migration.'
HAT = ('William Harris died at Hatherop in 1599; his son Thomas was born there in 1590. Hatherop is', 'William Harris died at Hatherop in 1599, the family tree says. Hatherop is')
REC = 'Court and church records, New England Historical and Genealogical Register, fall 2022'
for f in ['wheel.html'] + [x for x in sorted(glob.glob('wheel-*.html')) if 'trial' not in x]:
    t = rd(f)
    def at(pid): return re.search(r'\{"ahn":\d+,"gen":\d+,"pid":"%s"' % pid, t).group(0)
    person(f, at('P106'), [('"lifespan":"1590 – 1634"', '"lifespan":"1584 – 1633"'), ('"birthDate":"1590"', '"birthDate":"2 February 1584"'),
        ('"otherNames":""', '"otherNames":"Thomas Williams alias Harris"'), ('"uncertainty":"Working Theory"', '"uncertainty":"Probable"'), ('"birthPlace":"Hatherop, Gloucestershire"', '"birthPlace":"Cheltenham, Gloucestershire"'), ('"deathDate":"11 April 1634"', '"deathDate":"by March 1633"'),
        ('"ageAtDeath":44', '"ageAtDeath":null'), ('"source":"U.S., Find', '"source":"%s; U.S., Find' % REC) if REC not in t else (REC, REC),
        ('"notes":"Likely sailed from England to Charlestown, MA with his family in 1630."', '"notes":"Asked to become a freeman of Massachusetts on 19 October 1630, as Thomas Williams, also called Harris. He ran a ferry between Winnisimmet, now Chelsea, and Charlestown. He had died by March 1633, when his widow Elizabeth joined the Charlestown church. The family tree gives his birth as 1590 at Hatherop and his death as 11 April 1634."'),
        ('["Born","1590","HATHEROP"],["Died","11 April 1634","CHELSEA_MA"]', '["Baptized","2 February 1584","CHELTENHAM"],["Died","by March 1633","CHELSEA_MA"]')])
    person(f, at('P107'), [('"notes":""', '"notes":"No record found so far gives her maiden name. The family tree calls her Elizabeth Hills."')])
    person(f, at('P098'), [('"lifespan":"1626 – 1701"', '"lifespan":"1621 – 1701"'), ('"birthDate":"1626"', '"birthDate":"20 September 1621"'), ('"birthPlace":"Gloucestershire"', '"birthPlace":"Newnham, Gloucestershire"'),
        ('"ageAtDeath":75', '"ageAtDeath":80'), ('"source":"U.S., Find', '"source":"%s; U.S., Find' % REC) if t.count(REC) < 2 else (REC, REC),
        ('"notes":""', '"notes":"Baptized at Newnham, Gloucestershire, on 20 September 1621. The family tree gives his birth as 1626."'), ('["Born","1626","GLOUCESTERSHIRE"]', '["Baptized","20 September 1621","GLOUCESTERSHIRE"]')])
for f in ('calendar.html', 'calendar-data.js'):
    Q = ',"q":"From a family tree, no other sources"'
    dead = '{"m":4,"d":11,"y":1634,"e":"Death","p":[["Thomas Harris","P106"]],"pl":"Chelsea, Massachusetts","b":"harris","t":""%s},' % Q
    buf[f] = buf.get(f) or [rd(f)] * 2; buf[f][1] = buf[f][1].replace(dead, '')
    for old, new in (('"m":0,"d":0,"y":1590,"e":"Birth","p":[["Thomas Harris","P106"]],"pl":"Hatherop, Gloucestershire, England"', '"m":2,"d":2,"y":1584,"e":"Baptism","p":[["Thomas Harris","P106"]],"pl":"Cheltenham, Gloucestershire, England"'),
                     ('"m":0,"d":0,"y":1626,"e":"Birth","p":[["Daniel Harris","P098"]],"pl":"Gloucestershire, England"', '"m":9,"d":20,"y":1621,"e":"Baptism","p":[["Daniel Harris","P098"]],"pl":"Newnham, Gloucestershire, England"')):
        if old in rd(f) or new in rd(f): rep(f, (old, new))
rep('birth-kind-data.js', ('"P106": "year"', '"P106": "baptism"'), ('"P098": "year"', '"P098": "baptism"'))
rep('ff-linker-data.js', ('{"id":"P106","n":"Thomas Harris","dy":1634}', '{"id":"P106","n":"Thomas Harris","dy":1633}'))
rep('explore-people-data.js', ('"y":"1590 – 1634"', '"y":"1584 – 1633"'), ('"b":"harris","y":"1626 – 1701"', '"b":"harris","y":"1621 – 1701"'))
rep('photo-tags-data.js', ('"P106","Thomas Harris","1590–1634","harris",1590,1634', '"P106","Thomas Harris","1584–1633","harris",1584,1633'), ('"P098","Daniel Harris","1626–1701","harris",1626,1701', '"P098","Daniel Harris","1621–1701","harris",1621,1701'))
for f in ['clint-patterns-1812b.js']:
    person(f, '{"id":"P106"', [('"b":{"y":1590,', '"b":{"y":1584,'), ('"d":{"y":1634,"q":"","m":4,"d":11}', '"d":{"y":1633,"q":"","m":0,"d":0}')])
    person(f, '{"id":"P098"', [('"b":{"y":1626,', '"b":{"y":1621,')])
rep('clint-birthplaces-1812b.js', ('["P106","Thomas Harris",["harris"],13,["Hatherop, Gloucestershire",51.742,-1.775,"town"]', '["P106","Thomas Harris",["harris"],13,["Cheltenham, Gloucestershire",51.899,-2.078,"town"]'))
person('whole-family-data.js', '{"id":"hbbe0da4"', [('"b":["1590","Hatherop, Gloucestershire"],"d":["11 April 1634","Chelsea, Massachusetts"]', '"b":["2 February 1584","Cheltenham, Gloucestershire"],"d":["by March 1633","Chelsea, Massachusetts"]'), ('"y":"1590–1634"', '"y":"1584–1633"')])
person('whole-family-data.js', '{"id":"hc770852"', [('"b":["1626","Gloucestershire"]', '"b":["20 September 1621","Newnham, Gloucestershire"]'), ('"y":"1626–1701"', '"y":"1621–1701"')])
person('site-search-data.js', '{"n":"Thomas Harris","u":"wheel.html?person=P106"', [('1590–1634', '1584–1633'), ('"x":"Hatherop, Gloucestershire;', '"x":"Cheltenham, Gloucestershire;')])
person('site-search-data.js', '{"n":"Daniel Harris","u":"wheel.html?person=P098"', [('1626–1701', '1621–1701'), ('"x":"Gloucestershire;', '"x":"Newnham, Gloucestershire;')])
person('places.html', '{"id":"P106"', [('1590 – 1634', '1584 – 1633'), ('Hatherop, Gloucestershire', 'Cheltenham, Gloucestershire')])
person('places.html', '{"id":"P098"', [('1626 – 1701', '1621 – 1701')])
rep('places.html', (OLD, SHIP), HAT, ('"y":"by 1634–1650s"', '"y":"by 1630–1650s"'), ('"s":1634}]', '"s":1630}]'), ('"y":"1513–1634"', '"y":"1513–1599"'), ('"yr":[1634,1670]', '"yr":[1630,1670]'), ('"yr":[1634,1634]', '"yr":[1630,1633]'),
    ('{"y":1634,"m":4,"d":11,"e":"Death","p":[["Thomas Harris","P106"]],"b":"harris","k":"{w} died"}', '{"y":1633,"m":0,"d":0,"e":"Death","p":[["Thomas Harris","P106"]],"b":"harris","k":"{w} had died by March"}'))
rep('storymap.html', (OLD, SHIP), HAT, ('a crossing to Massachusetts by 1634', 'a crossing to Massachusetts by 1630'), ('the Harrises were in Massachusetts by 1634 and the Brewers', 'the Harrises were in Massachusetts by 1630 and the Brewers'),
    ('"harris|1513|1634|51.742|-1.775"', '"harris|1513|1599|51.742|-1.775"'), ('"era": "1513–1634"', '"era": "1513–1599"'), ('"s": 1513, "e": 1634', '"s": 1513, "e": 1599'),
    ('"anc": "Sir John Percy Harris; William Harris; Thomas Harris & Elizabeth Hills"', '"anc": "Sir John Percy Harris; William Harris"'),
    ('"era": "by 1634–1650s"', '"era": "by 1630–1650s"'), ('"s": 1634, "e": 1657', '"s": 1630, "e": 1657'), ('By 1634 the family was across', 'By 1630 the family was across'),
    ('"anc": "Thomas Harris & Elizabeth Hills; Daniel Harris"', '"anc": "Thomas & Elizabeth Harris; Daniel Harris"'),
    ("This stop comes from John Carl Harris's family tree on Ancestry. No ship or year of crossing is given.", 'This stop comes from Massachusetts court and church records. No ship or sailing date is given.'),
    ('"from": "Hatherop, Gloucestershire, England", "fLat": 51.742, "fLng": -1.775, "to": "Chelsea & Charlestown, Massachusetts"', '"from": "Cheltenham, Gloucestershire, England", "fLat": 51.899, "fLng": -2.078, "to": "Chelsea & Charlestown, Massachusetts"'),
    ('"yL": 1634, "yA": 1634, "yt": "By 1634"', '"yL": 1630, "yA": 1630, "yt": "By 1630"'), ('"tl": "An index of early arrivals puts Thomas Harris at Charlestown in 1630. He died at Chelsea in April 1634."', '"tl": "Thomas Harris asked to become a freeman of Massachusetts in October 1630. He had died by March 1633."'),
    ('{"g":2,"y":1634,"f":1', '{"g":2,"y":1630,"f":1'), ("{ y0: 1634, y1: 1634, by: 1, b: 'harris', who: 'Harris'", "{ y0: 1630, y1: 1630, by: 1, b: 'harris', who: 'Harris'"), ("j: 'thomas-harris-1630s', a: [51.742, -1.775]", "j: 'thomas-harris-1630s', a: [51.899, -2.078]"),
    ('"CHELSEA_MA":[[1634,"harris","P106"]]', '"CHELSEA_MA":[[1633,"harris","P106"]]'), ('"yr":[1634,1670]', '"yr":[1630,1670]'), ('"yr":[1634,1634]', '"yr":[1630,1633]'))
rep('discoveries-data.js', ('["harris",1634,3196,"Hatherop, Gloucestershire, England"', '["harris",1630,3180,"Cheltenham, Gloucestershire, England"'), ('England",1513,1634,"Harris","Sir John Percy Harris; William Harris; Thomas Harris & Elizabeth Hills"', 'England",1513,1599,"Harris","Sir John Percy Harris; William Harris"'),
    ('Massachusetts",1634,1657,"Harris","Thomas Harris & Elizabeth Hills; Daniel Harris"', 'Massachusetts",1630,1657,"Harris","Thomas & Elizabeth Harris; Daniel Harris"'), ('[1,1513],[2,1634]', '[1,1513],[2,1630]'))
rep('map-explore-data.js',   # the "Where we came from" and "Where we went" ends, and two birthplaces
    ('"id":"x-from:f51.742,-1.775","group":"harris","groups":["harris"],"title":"Hatherop, Gloucestershire, England","from":"Hatherop, Gloucestershire, England","when":"By 1634","y0":1634,"y1":1634,"pts":[[51.742,-1.775]],"guess":[],"rows":[{"y":1634,', '"id":"x-from:f51.899,-2.078","group":"harris","groups":["harris"],"title":"Cheltenham, Gloucestershire, England","from":"Cheltenham, Gloucestershire, England","when":"By 1630","y0":1630,"y1":1630,"pts":[[51.899,-2.078]],"guess":[],"rows":[{"y":1630,'),
    ('"when":"By 1634","y0":1634,"y1":1634,"pts":[[42.392,-71.033]],"guess":[],"rows":[{"y":1634,"n":"Harris family","t":"from Hatherop, Gloucestershire, England"', '"when":"By 1630","y0":1630,"y1":1630,"pts":[[42.392,-71.033]],"guess":[],"rows":[{"y":1630,"n":"Harris family","t":"from Cheltenham, Gloucestershire, England"'),
    ('"b":"harris","d":"By 1634"', '"b":"harris","d":"By 1630"'), (',{"y":1590,"d":"1590","n":"Thomas Harris","pid":"P106","e":"","b":"harris"}]', ']'), ('"when":"1512 to 1590","y0":1512,"y1":1590', '"when":"1512 to 1577","y0":1512,"y1":1577'),
    ('"when":"1559","y0":1559,"y1":1559,"pts":[[51.899,-2.078]]', '"when":"1559 to 1584","y0":1559,"y1":1584,"pts":[[51.899,-2.078]]'),
    ('"when":"1626","y0":1626,"y1":1626,"pts":[[51.83,-2.2]],"guess":[],"rows":[{"y":1626,"d":"1626"', '"when":"1621","y0":1621,"y1":1621,"pts":[[51.83,-2.2]],"guess":[],"rows":[{"y":1621,"d":"20 September 1621"'))
t = rd('map-explore-data.js')
if '"y":1584,"d":"2 February 1584"' not in t:
    i = t.index('"id":"x-born:CHELTENHAM"'); j = t.index('}]}', i) + 1
    buf['map-explore-data.js'][1] = t[:j] + ',{"y":1584,"d":"2 February 1584","n":"Thomas Harris","pid":"P106","e":"","b":"harris"}' + t[j:]
# later rebuilds of the whole-family list keep the same facts
t = rd('tools/whole_family_research.json')
if 'NEHGR' not in t:
    d = json.loads(t); d['notes'].append({'who': ['Thomas Harris', 1590], 'note': 'NEHGR, fall 2022: baptized at Cheltenham 2 February 1583/84 and dead by March 1633. The tree has Hatherop 1590 and 11 April 1634.'})
    d['notes'].append({'who': ['Daniel Harris', 1626], 'note': 'NEHGR, fall 2022: baptized at Newnham, Gloucestershire, 20 September 1621. The tree has 1626.'})
    ind = len(t.split('\n')[1]) - len(t.split('\n')[1].lstrip())
    buf['tools/whole_family_research.json'][1] = json.dumps(d, ensure_ascii=False, indent=ind) + ('\n' if t.endswith('\n') else '')
ch = [f for f, (a, b) in buf.items() if a != b]
if not CHECK:
    for f in ch: open(f, 'w', encoding='utf-8').write(buf[f][1])
print('changed: ' + ', '.join(ch) if ch else 'up to date')
sys.exit(1 if CHECK and ch else 0)
