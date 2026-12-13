"""The Hillbilly Highway: builds the trips for highway.html from a hand-kept list, checked against the published Wheel.

    python3 -I tools/highway/build_highway.py wheel.html highway.html

Each trip is a move between the Kentucky hills and the Ohio factory towns, with its source. People are checked against
the Wheel's ANCESTORS (they must be there, and must have died); places come from the Wheel's PLACES where it has them,
or from TOWNS below (road towns, approximate, for drawing only). Writes between /*HIGHWAY-START*/ and /*HIGHWAY-END*/.
Safe to run again. Added 4 Dec 2026 by the Harris storytelling chat.
"""
import sys, re, json

# Road and railroad towns the Wheel doesn't have. Approximate, for the drawing only.
TOWNS = {
    'BEREA': ('Berea', 37.569, -84.296), 'RICHMOND': ('Richmond', 37.748, -84.295), 'LEXINGTON': ('Lexington', 38.040, -84.503),
    'GEORGETOWN': ('Georgetown', 38.210, -84.559), 'WILLIAMSTOWN': ('Williamstown', 38.638, -84.561), 'COVINGTON': ('Covington', 39.084, -84.509),
    'LONDON': ('London', 37.129, -84.083), 'MT_VERNON': ('Mount Vernon', 37.353, -84.340),
    # Sand Lick: the GNIS flat point (Gem Design, 10 Dec 2026), not the Wheel's Waneta point 2.5 km off
    'SAND_LICK': ('Sand Lick', 37.4617, -84.0171),
    # Ledford Family Cemetery: no record places it (Desk, 11 Dec 2026); drawn at the Wheel's Big Creek point and labelled approximate
    'LEDFORD_CEM': ('Ledford Family Cemetery (approximate location, Clay County, Ky.)', 37.166, -83.582),
    'PARIS': ('Paris', 38.210, -84.253), 'CYNTHIANA': ('Cynthiana', 38.390, -84.294), 'FALMOUTH': ('Falmouth', 38.677, -84.330),
}
# Short names for the places the Wheel has
SHORT = {'HAMILTON_OH': 'Hamilton', 'CINCINNATI': 'Cincinnati', 'SAND_LICK': 'Sand Lick', 'JACKSON_CO_KY': 'Jackson County',
         'BIG_CREEK_KY': 'Big Creek', 'MANCHESTER_KY': 'Manchester', 'INDEPENDENCE_KY': 'Independence', 'MILL_CREEK_TWP': 'Mill Creek', 'WINTON_PLACE': 'Winton Place (Millcreek Township)', 'MORGAN_TWP_OH': 'Morgan Township'}

# The two ways north drawn on the map: the old Dixie Highway (US 25) and the railroad from Berea to Cincinnati.
ROAD = ['LONDON', 'MT_VERNON', 'BEREA', 'RICHMOND', 'LEXINGTON', 'GEORGETOWN', 'WILLIAMSTOWN', 'COVINGTON', 'CINCINNATI', 'HAMILTON_OH']
RAIL = ['LONDON', 'MT_VERNON', 'BEREA', 'RICHMOND', 'PARIS', 'CYNTHIANA', 'FALMOUTH', 'COVINGTON', 'CINCINNATI', 'HAMILTON_OH']
CLAY = ['BIG_CREEK_KY', 'MANCHESTER_KY', 'LONDON']
def rev(l): return list(reversed(l))

# mode: wagon, train, car, or mark (not known: a plain marker). guess=True: the way they went is our best guess (drawn dotted, and the page says so).
TRIPS = [
  # Lines, sources and rules: Research Desk, verified against the originals (handbook e30e53b, 8 Dec 2026) and the Highway
  # checkedBy pass (11 Dec 2026). to= overrides the end name on the card; a path of one place is a stop with no line.
  dict(id='stockmann', when='1900', short='1900', b=['harris'], who=['P018'], title='The shortest trip',
       line='Henry Stockmann was born in Kentucky in 1865. By 1900 he was a blacksmith in Winton Place, '
            'a village outside Cincinnati, across the Ohio River.',
       src='the 1900 census, Winton Place, Millcreek Township',
       legs=[dict(mode='mark', path=['WINTON_PLACE'])]),
  dict(id='lunsford-1908', when='By about 1908', short='1908', b=['lunsford'], who=['P010', 'P011'], title='Up to the paper mill',
       line="A family-written account of Lucy's life says Johnny went to Hamilton to work at the Champion paper mill, "
            "and that when he came home, Lucy, 17, wouldn't date anyone else.",
       src="a family-written account of Lucy's life",
       # How he went isn't recorded, nor the way: one dotted line, a plain marker, no Berea (Council 10 Dec, Desk 11 Dec 2026)
       legs=[dict(mode='mark', guess=True, path=['SAND_LICK', 'HAMILTON_OH'])]),
  dict(id='lunsford-1912', when='May 1912, a few days after the wedding', short='1912', b=['lunsford'], who=['P010', 'P011'], title='Everything came out red',
       line="A family-written account of Lucy's life says that a few days after their May 1912 wedding" ' they rode a wagon to Berea in the rain and missed the train. '
            "Lucy's secondhand red suit ran, and by Hamilton all their clothes were red.",
       src="a family-written account of Lucy's life",
       # The account gives the wagon and the train, not the way: both legs dotted. Berea is the only change.
       legs=[dict(mode='wagon', guess=True, path=['SAND_LICK', 'BEREA']), dict(mode='train', guess=True, path=RAIL[2:])]),
  # 1918 to 2011 follow Gem Design's Phase 2 sketch (10 Dec 2026): no shared round trip, no vehicles, stops where there was no journey
  dict(id='gordon-1918', when='September 1918 to January 1920', short='1918', b=['ledford', 'lunsford'], who=['P012', 'P010'], title='Two families, one street',
       line='In September 1918, Thomas Ledford, 18, and John Lunsford both registered for the draft giving Gordon Avenue in Hamilton: '
            "Thomas at 126, John at 106. Thomas's card gives his permanent home as Anna Lee, Clay County, Kentucky. "
            "By January 1920 he was back in his father's household in Big Creek precinct.",
       src='their 1918 draft cards and the 1920 census',
       legs=[dict(mode='mark', guess=True, path=['HAMILTON_OH', 'BIG_CREEK_KY'])]),
  dict(id='dixon-1925', when='1925', short='1925', b=['lunsford'], who=['P021'], title='Susan in Hamilton',
       line='By 1925, Susan Lunsford, widow of William, lived at 2 Gordon Avenue in Hamilton. Her headstone gives 11 Nov 1926.',
       src='the 1925 Hamilton city directory and her headstone',
       legs=[dict(mode='mark', path=['HAMILTON_OH'])]),
  dict(id='ledford-1955', when='After 1955', short='1955', b=['ledford', 'gibson'], who=['P006', 'P007'], title='Over the road',
       line='Carl Ledford married Mildred Gibson in Manchester, Kentucky, on 27 August 1955. He worked most of his life as an '
            'over-the-road truck driver, and later lived in Morgan Township, Butler County, Ohio.',
       src="Carl's obituary",
       legs=[dict(mode='mark', guess=True, path=['MANCHESTER_KY', 'MORGAN_TWP_OH'])]),
]

def grab(page, name):
    m = re.search(r'const ' + name + r' = ', page)
    assert m, 'no ' + name + ' in the Wheel page'
    obj, _ = json.JSONDecoder().raw_decode(page[m.end():])
    return obj

# Burials are not migrations (Halley, 12 Dec 2026, 10:04 pm PT: the cemetery should not be on the highway; Migrations hold
# era-specific moves only). Kept here for the planned Family graveyards map; not drawn on the highway.
GRAVEYARDS = [
  dict(id='home-big-creek', when='2009 and 2011', short='2011', b=['ledford', 'gibson'], who=['P006', 'P007'], title='The Ledford Family Cemetery',
       line='Mildred died in January 2009. Carl died in November 2011, at Hospice of Hamilton. They share a headstone, '
            'and his obituary gives the burial as the Ledford Family Cemetery.',
       src="their headstone and Carl's obituary",
       legs=[dict(mode='mark', path=['LEDFORD_CEM'])]),
]

def main():
    w = open(sys.argv[1], encoding='utf-8').read()
    A, P = grab(w, 'ANCESTORS'), grab(w, 'PLACES')
    by_pid = {a['pid']: a for a in A.values()}
    places = {}
    def place(k):
        if k in TOWNS: n, la, lo = TOWNS[k]; places[k] = dict(n=n, la=la, lo=lo, road=True)
        else:
            assert k in P, 'place not on the Wheel: ' + k
            places[k] = dict(n=SHORT.get(k, P[k]['n'].split(',')[0]), la=P[k]['lat'], lo=P[k]['lon'])
        return k
    people = {}
    trips = []
    for t in TRIPS:
        for pid in t['who'] + t.get('also', []):
            a = by_pid.get(pid)
            assert a and not a['private'] and a['lifespan'] and 'Living' not in (a.get('notes') or ''), 'not a person the Wheel shows as died: ' + pid
            people[pid] = dict(name=a['name'], short=(a['given'] or a['name']).split(' ')[0] + ' ' + (a['surname'] or ''))
        for leg in t['legs']:
            for k in leg['path']: place(k)
        trips.append(t)
    for k in ROAD + RAIL: place(k)
    data = 'const HW_TRIPS = ' + json.dumps(trips, ensure_ascii=False) + ';\nconst HW_PLACES = ' + json.dumps(places) + \
           ';\nconst HW_ROAD = ' + json.dumps(ROAD) + ';\nconst HW_RAIL = ' + json.dumps(RAIL) + ';\nconst HW_PEOPLE = ' + json.dumps(people, ensure_ascii=False) + ';\n'
    page = sys.argv[2]
    t = open(page, encoding='utf-8').read()
    a, b = t.find('/*HIGHWAY-START*/'), t.find('/*HIGHWAY-END*/')
    assert a != -1 and b > a, 'markers missing'
    open(page, 'w', encoding='utf-8').write(t[:a] + '/*HIGHWAY-START*/\n' + data + t[b:])
    print('%d trips, %d places, %d people' % (len(trips), len(places), len(people)))

if __name__ == '__main__':
    main()
