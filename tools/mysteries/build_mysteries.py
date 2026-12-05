"""Family mysteries: builds the list of cards for mysteries.html from what the site already publishes.

    python3 -I tools/mysteries/build_mysteries.py wheel.html mysteries.html [--wheel-link wheel.html] [--report out.txt]

--wheel-link: the Wheel page each person links to (wheel-trial-mysteries.html while on trial).

Reads only the published Wheel (its ANCESTORS and SRC data), never the master sheet, so a card can only be about a
person the site already shows. Writes the cards between /*MYSTERIES-START*/ and /*MYSTERIES-END*/ in the page.
Safe to run again: it replaces that block and nothing else, and stops if the markers are missing.

Two kinds of card:
- Automatic, from gaps in the Wheel's data: a birthday with no day, a birthplace not written down, a death date
  not known, no parents on the Wheel. Only generations 3 to 6 (grandparents to 3rd great-grandparents), because
  the family's own memories and papers rarely reach further back.
- Hand-written (HAND below), for puzzles, photos with nobody named, nicknames and family papers someone may have.
  The owner edits this list; line chats add to it.

Each card may carry chips: the facts on the person's Wheel card it is about (born, died, father, mother) and the
words of the yellow chip there ("What day?"). tools/mysteries/wheel_deck.py puts the deck and chips on the Wheel.
Questions are about the person, by the name the family uses ("Who were Leonard's parents?"), never in their voice.
(5 Dec 2026, mysteries-on-cards build.)

Never a card about: anyone living or private, anyone whose dates are known to be mixed up (SKIP), or a sensitive
matter (causes of death, divorces, first marriages, crimes). Added 4 Dec 2026 by the Harris storytelling chat.
"""
import sys, re, json

OWNER = 'Halley'          # who reviews the answers; shown on the thank-you stamp
# This site's form: answers go to its Apps Script (Mysteries tab), photos to Submissions. Site's own; never copy between sites.
ENDPOINT = 'https://script.google.com/macros/s/AKfycbyNHWEpyJo4uTma5qiEX73rzs57hfN4sF36xq845Oe-Zk1_Hr9r6rUKRQZNYBvu7tFb9g/exec'
HELP = 'ribbit@fourfrogs.family'   # shown under the deck: "Trouble sending? Email …"
MAX_GEN = 6               # automatic cards stop at the 3rd great-grandparents
# Dates or parents known to be wrong in the tree; their questions are hand-written instead.
SKIP = {'P019': 'Elizabeth Freyer: parents found (QC item 13), held until the tree has them',
        'P034': 'Stockmann couple merged (T04)', 'P035': 'Stockmann couple merged (T04)',
        'P025': 'Armilda Robberts: dates do not fit (T02)'}
BRANCH = {'Harris': 'harris', 'Lunsford': 'lunsford', 'Ledford': 'ledford', 'Gibson': 'gibson'}

# Hand-written cards. a: answer type (date, place, people, text, choice). photo: a key from the Wheel's SRC.
IDK = "I don't know"
# Evidence: documents and photos on the site that help, or make the mystery more confusing. Shown on the card.
EVIDENCE = {'who-ledford-group': [], 'fish-truck-photos': ['m84b65a0f'], 'anniversary-book': ['mf1186c57'],
            'stockmann-parents': ['mr76024117746000'], 'taylor-mother': ['mr60614300911002'],
            'poppy-nickname': ['m0fd4181a'], 'two-brewer-lines': ['mr61372TH-1971-2', 'mr67424241172-00']}
# Pictures on the site that are held (QC chat) or show living people's private details: never used as evidence.
HOLD_TITLES = r'Group portrait filed under Hermann|Franklin Burns with Bertha and the twins|Death certificate of Carl|Daughters of|granddaughters'
EVIDENCE_TYPES = r'^(Gravestone|Census|Death|Marriage|Birth|Church record|Draft card|Will|Land record|Record|Book page)'
HAND = [
  dict(id='most-wanted-leonard-b', kind='Most wanted', pid='P030', photo='m8e7e81e7', most=True,
       q="Who were Leonard's parents?", chips={'father': 'Which Andrew?', 'mother': 'Susan or Ann?'},
       known='His burial record says Andrew and Susan. The tree says Andrew and Ann, married December 1823. Or was it a younger Andrew?',
       a=dict(type='choice', choices=[dict(t='Andrew and Susan Harris', src='his burial record', doc='m3c09cec2'),
                                      dict(t='Andrew Harris and Ann Jennings', src='the family tree and the 1823 marriage', doc='mr61378TH-1-1795'),
                                      dict(t='A younger Andrew, son of Jones Harris, and Susan', src='a guess from the 1820 census and Silas Harris\'s will'),
                                      'Someone else', IDK])),
  dict(id='which-joseph-brewer-death', kind='Which is right?', pid='P022',
       q="When did Joseph die?", chips={'died': '4th or 9th?'},
       known='His death certificate was filed three years late, by a doctor who never saw him.',
       a=dict(type='choice', choices=[dict(t='9 December 1943', src='his death certificate', doc='mr1222KYVR702067'),
                                      dict(t='4 December 1943', src='his headstone', doc='mc671bb6d'), IDK])),
  dict(id='which-winfield-photo', kind='Which is right?', pid='P016',
       q='Who is the woman with Winfield and baby Leonard?',
       known='The tree says his mother, Deborah. But she died in 1859, and Leonard was born in 1883.',
       a=dict(type='choice', choices=[dict(t='Deborah, his mother', src='the family tree', doc='mdeedd3e7'),
                                      dict(t='Lizzie, his wife', src="Leonard's mother"), IDK])),
  dict(id='which-bertha-birthday', kind='Which is right?', pid='P013',
       q="When was Bertha born?", chips={'born': '3rd or 5th?'},
       known='Her headstone and her Social Security record are two days apart.',
       a=dict(type='choice', choices=[dict(t='3 July 1903', src='her headstone', doc='mc3be6a21'),
                                      dict(t='5 July 1903', src='her Social Security record'), IDK])),
  dict(id='which-poppy-death', kind='Which is right?', pid='P012',
       q="When did Poppy die?", chips={'died': '15th or 19th?'},
       known="His headstone and Kentucky's death index say the 19th. Social Security says the 15th.",
       a=dict(type='choice', choices=[dict(t='19 August 1998', src='his headstone', doc='ma81ba60e'),
                                      dict(t='15 August 1998', src='Social Security records'), IDK])),
  dict(id='which-frank-burns-birth', kind='Which is right?', pid='P026',
       q="When was Franklin born?", chips={'born': '1879 or 1880?'},
       known='In June 1880 the census taker wrote him down as a baby two months old.',
       a=dict(type='choice', choices=[dict(t='1879', src='his headstone', doc='md7b54911'),
                                      dict(t='About April 1880', src='the 1880 census', doc='mr67424241150-00'), IDK])),
  dict(id='which-andrew-age', kind='Which is right?', pid='P044',
       q="When was Andrew born?", chips={'born': 'Two Andrews?'},
       known='The 1820 census has him aged 16 to 26, and Silas Harris\'s will names a grandson Andrew. Two Andrews?',
       a=dict(type='choice', choices=[dict(t='Born about 1765', src='the family tree'),
                                      dict(t='Born about 1796, in Kentucky', src='the 1820 census and his son\'s censuses'), IDK])),
  dict(id='who-ledford-group', kind="Who's in the photo", pid='P024', photo='m0744174f',
       q='Who is in this photo?',
       known='It was kept with Taylor Ledford. Nobody is named on it.',
       a=dict(type='people')),
  dict(id='taylor-mother', kind='Missing parents', pid='P024',
       q="Who was Taylor's mother?", chips={'mother': 'Who was she?'},
       known="His father's name is on his marriage record. His mother's isn't.",
       a=dict(type='people')),
  dict(id='poppy-nickname', kind='Family names', pid='P012', photo='m9d616510',
       q="How did Thomas come to be called \"Poppy\"?",
       known='Who called him that first, and why?',
       a=dict(type='text')),
  dict(id='stockmann-parents', kind='Missing parents', pid='P018',
       q="Who was Henry's mother?", chips={'mother': 'Who was she?'},
       known='Born in Kentucky in 1865. His death certificate names his father, Herman, and leaves his mother blank.',
       a=dict(type='people')),
  dict(id='taylor-fns', kind='Settle a puzzle', pid='P024', photo='m83665b6e',
       q='Which Taylor helped build the nursing outpost on Red Bird?',
       known='This photo was taken at the Frontier Nursing Service outpost in the late 1920s.',
       a=dict(type='choice', choices=['Taylor Ledford, born 1882', 'His son, T. G. Ledford', 'Not sure'])),
  dict(id='fish-truck-photos', kind='Do you have it?', pid='P004', photo='m34a09b9d',
       q="Do you have pictures of Bud's Tanglewood Lake or the fish truck?",
       known='Bud hauled fish to stock lakes from 1939 to 1976.',
       a=dict(type='text'), share=True),
  dict(id='two-brewer-lines', kind='Settle a puzzle', pid='P027', bs=['ledford', 'lunsford'],
       q='Were the two Brewer families related?',
       known="Papa Carl's grandmother Malvory and Grandma Margaret's mother Lucy were both Brewers from the Kentucky hills.",
       a=dict(type='choice', choices=['Yes', 'No', 'Not sure'])),
  dict(id='anniversary-book', kind='Do you have it?', pid='P011', photo='mc628eb6e',
       q="Who has John and Lucy's 50th anniversary book?",
       known="A few pages are in the family tree. The rest may be in someone's drawer.",
       a=dict(type='text'), share=True),
  dict(id='who-leonard-group', kind="Who's in the photo", pid='P008', photo='m4d29dd72',
       q='Who are the others in this photo?',
       known='Leonard Stenson Harris is at the far left. What was the day?',
       a=dict(type='people')),
  dict(id='stockmann-crossing', kind='On the boat?', pid='P018',
       q="When did Henry's parents come from Germany?",
       known='Nobody has found when they came, or on what ship.',
       a=dict(type='text')),
  dict(id='who-leonard-companion', kind="Who's in the photo", pid='P008', photo='m87255cd5',
       q="Who is with Leonard?",
       known="Taken in the 1930s. The other person isn't named.",
       a=dict(type='people')),
]

# Solved by us (records checks and transcriptions), newest first. after='round5': show only once the site chat has
# applied the matching data fix from harris-site-changes-from-qc.md (Round 5), so the Wheel and this list agree.
ROUND5_LIVE = False
RESEARCH_SOLVED = [
  dict(date='2026-12-04', pid='P010', by='a transcription', source="Lucy's own story, typed out",
       q='How did John and Lucy Lunsford get to Hamilton?',
       answer='By jolt wagon to the train at Berea, in the rain, in May 1912. Her secondhand red suit ran, and everything '
              'in their one suitcase arrived red. A year later Johnny was the last man off Summer Street in the 1913 flood.'),
  dict(date='2026-12-04', pid='P032', by='a transcription', source='his own life story, written 1903 to 1910',
       q='How did John William Stenson cross the ocean?',
       answer='Alone, at 19, on a new sailing ship, the Elizabeth Bentley, from Liverpool in March 1848: about forty days, '
              'a fourteen-hour storm, and nothing to eat for days but flour baked over the fire.'),
  dict(date='2026-12-03', pid='P032', by='a records check', source='his 1910 Washington death certificate',
       q='Where did John William Stenson die?', answer='At Fairfield, Washington, in 1910. He is buried at Rosalia.'),
  dict(date='2026-12-03', pid='P012', by='a records check', source='his 1922 marriage licence',
       q='Who was Thomas "Poppy" Ledford\'s mother?', answer='Armilda Roberts. His marriage licence names Taylor Ledford and Armilda Roberts as his parents.'),
  dict(date='2026-12-03', pid='P025', by='a records check', source='her grave', after='round5',
       q='When did Armilda Roberts Ledford die?', answer='On 9 February 1916, not in 1981 as the family tree had it.'),
  dict(date='2026-12-03', pid='P015', by='a records check', source='the 1955 marriage licence and Kentucky records', after='round5',
       q='Where was Sally West born?', answer='In Kentucky, not New York.'),
  dict(date='2026-12-03', pid='P017', by='a records check', source='the California death index and her grave marker', after='round5',
       q='When did Lizzie (Stenson) Trumbull die?', answer='On 17 October 1941, not the 14th.'),
  dict(date='2026-12-03', pid='P023', by='a records check', source='her gravestone', after='round5',
       q="When was Dolly Brewer born, and when did she die?", answer='Born 21 January 1869; died 19 February 1953.'),
  dict(date='2026-12-03', pid='P018', by='a records check', source='his 1938 death certificate', after='round5',
       q="What was Henry Stockmann's father's name?", answer='Herman Stockmann. Who Herman was, and Henry\'s mother, are still a mystery.'),
  dict(date='2026-12-03', pid='P019', by='a records check', source='her 1949 death certificate',
       q="Who were Elizabeth Freyer's parents?", answer='Her death certificate names them. They will appear on the Wheel once they are added to the family tree.'),
  dict(date='2026-12-03', pid='P011', by='a records check', source='the Ohio death index',
       q='How old was Lucy Lunsford when she died?', answer='101. She died on 29 December 1992, the year after her 100th birthday party.'),
]

def grab(page, name):
    m = re.search(r'const ' + name + r' = ', page)
    assert m, 'no ' + name + ' in the Wheel page'
    obj, _ = json.JSONDecoder().raw_decode(page[m.end():])
    return obj

MONTHS = {'Jan': 'January', 'Feb': 'February', 'Mar': 'March', 'Apr': 'April', 'May': 'May', 'Jun': 'June',
          'Jul': 'July', 'Aug': 'August', 'Sep': 'September', 'Oct': 'October', 'Nov': 'November', 'Dec': 'December'}

def main():
    wheel, page = sys.argv[1], sys.argv[2]
    w = open(wheel, encoding='utf-8').read()
    A, SRC = grab(w, 'ANCESTORS'), grab(w, 'SRC')
    by_pid = {a['pid']: (int(k), a) for k, a in A.items()}

    def alive_or_private(a):
        return a['private'] or not a['lifespan'] or 'Living' in (a.get('notes') or '')

    def years(a):
        return a['lifespan'].replace(' – ', '–').replace('–?', '–').replace('– ?', '–')

    def person(pid):
        k, a = by_pid[pid]
        nick = re.search(r'\(([^)]+)\)|"([^"]+)"', a['name'])   # Linda (Dolly) Johnson is asked about as Dolly
        given = (nick.group(1) or nick.group(2)) if nick else (a['given'] or a['name']).split(' ')[0]
        return dict(pid=pid, name=a['name'], given=given, yrs=years(a),
                    b=BRANCH.get(a['branch'], ''))

    def doc(key):
        assert key in SRC, 'picture key not on the site: ' + key
        s = SRC[key]
        assert not re.search(HOLD_TITLES, s['title']), 'held picture used as evidence: ' + s['title']
        return dict(f='images/' + s['f'], k=s.get('hk') or '', t=s.get('hh') or s['title'])

    def docs_for(h):
        keys, tags = ([h['photo']] if h.get('photo') else []), {}
        for i, ch in enumerate(h['a'].get('choices', [])):
            if isinstance(ch, dict) and ch.get('doc'):
                keys.append(ch['doc']); tags[ch['doc']] = 'ABCDEFG'[i] + ': ' + ch.get('src', '')
        keys += EVIDENCE.get(h['id'], [])
        out, seen = [], set()
        for k in keys:
            if k in seen: continue
            seen.add(k); d = doc(k)
            if k in tags: d['tag'] = tags[k]
            out.append(d)
        return out

    def auto_docs(pid):
        # The person's own records and gravestones on the site, oldest first, at most three
        ks = [k for k, s in SRC.items() if any(p[1] == pid for p in s.get('pp', [])) and re.search(EVIDENCE_TYPES, s.get('hk') or '')
              and not re.search(HOLD_TITLES, s['title']) and len([p for p in s.get('pp', []) if p[1]]) <= 4]
        ks.sort(key=lambda k: SRC[k].get('gy') or 9999)
        out, seen = [], set()
        for k in ks:   # several photos of one stone count once
            d = doc(k)
            if d['t'] in seen or re.search(r'\bgate\b', d['t'], re.I): continue
            seen.add(d['t']); out.append(d)
        if not out:   # no record to show: their portrait, if the site has one
            out = [doc(k) for k, s in SRC.items() if [p[1] for p in s.get('pp', []) if p[1]] == [pid] and (s.get('hk') or '').startswith('Portrait')][:1]
        return out[:3]

    def choices(a):
        if a.get('type') != 'choice': return a
        b = dict(a); b['choices'] = []
        for ch in a['choices']:
            if isinstance(ch, str): b['choices'].append(dict(t=ch))
            else:
                c = dict(t=ch['t'], src=ch.get('src', ''))
                if ch.get('doc'): c['f'] = 'images/' + SRC[ch['doc']]['f']
                b['choices'].append(c)
        return b

    cards, report = [], []
    for h in HAND:
        assert h['pid'] in by_pid, 'hand card about someone not on the Wheel: ' + h['id']
        k, a = by_pid[h['pid']]
        assert not alive_or_private(a), 'hand card about someone living or private: ' + h['id']
        c = dict(person(h['pid']), id=h['id'], kind=h['kind'], q=h['q'], known=h['known'], a=choices(h['a']),
                 docs=docs_for(h))
        if h.get('bs'): c['bs'] = h['bs']
        if h.get('most'): c['most'] = True
        if h.get('share'): c['share'] = True
        if h.get('chips'): c['chips'] = h['chips']   # facts on the Wheel card it is about
        cards.append(c)

    # Mix the kinds at the front of the deck so it doesn't open with six puzzles in a row.
    ORDER = ['most-wanted-leonard-b', 'which-joseph-brewer-death', 'who-ledford-group', 'which-winfield-photo', 'poppy-nickname',
             'which-frank-burns-birth', 'fish-truck-photos', 'which-bertha-birthday', 'two-brewer-lines', 'who-leonard-group',
             'which-poppy-death', 'anniversary-book', 'taylor-fns', 'which-andrew-age', 'stockmann-parents', 'who-leonard-companion',
             'taylor-mother', 'stockmann-crossing']
    cards.sort(key=lambda c: ORDER.index(c['id']) if c['id'] in ORDER else len(ORDER))
    auto = []
    for k, a in sorted(A.items(), key=lambda x: int(x[0])):
        if a['gen'] < 3 or a['gen'] > MAX_GEN or alive_or_private(a): continue
        if a['pid'] in SKIP: report.append('skipped ' + a['pid'] + ': ' + SKIP[a['pid']]); continue
        p = person(a['pid']); bd = a['birthDate'] or ''; by = (re.search(r'\d{4}', bd) or [''])[0]
        if not re.match(r'^\d{1,2} \w{3} \d{4}$', bd):
            mm = re.match(r'^(\w{3}) (\d{4})$', bd)
            known = ('The family tree has ' + MONTHS[mm.group(1)] + ' ' + mm.group(2) + ', but no day.') if mm else \
                    ('The family tree only guesses ' + bd + '.') if bd.startswith('about') else \
                    ('The family tree has ' + by + ', but no day or month.')
            auto.append(dict(p, id='birthday-' + a['pid'], kind='Missing birthday',
                             q='Do you know ' + p['given'] + "'s birthday?", known=known,
                             a=dict(type='date', year=by), chips={'born': 'What day?' if mm else 'Birthday?'}))
        if not a['birthPlace']:
            auto.append(dict(p, id='birthplace-' + a['pid'], kind='Missing birthplace', q='Where was ' + p['given'] + ' born?',
                             known=('Born in ' + by + '. ' if by else '') + 'No place is written down.', a=dict(type='place'), chips={'born': 'Where?'}))
        if a['lifespan'].rstrip().endswith('?'):
            auto.append(dict(p, id='death-' + a['pid'], kind='Missing date', q='Do you know when ' + p['given'] + ' died?',
                             known='The family tree has no date. Where she or he is buried would help too.', a=dict(type='text'), chips={'died': 'When?'}))
        if str(int(k) * 2) not in A and str(int(k) * 2 + 1) not in A and a['pid'] not in {h['pid'] for h in HAND if h['kind'] == 'Missing parents'}:
            auto.append(dict(p, id='parents-' + a['pid'], kind='Missing parents', q='Who were ' + p['given'] + "'s parents?",
                             known='Nobody has found them yet.', a=dict(type='people'), chips={'father': 'Who?', 'mother': 'Who?'}))
    # Mix the automatic cards so one person's cards don't come one after another: nearer generations first.
    auto.sort(key=lambda c: (by_pid[c['pid']][1]['gen'], ['Missing birthday', 'Missing parents', 'Missing birthplace', 'Missing date'].index(c['kind']), by_pid[c['pid']][0]))
    mixed, last = [], None
    while auto:
        i = next((j for j, c in enumerate(auto) if c['pid'] != last), 0)
        c = auto.pop(i); mixed.append(c); last = c['pid']
    for c in mixed: c['docs'] = auto_docs(c['pid'])
    cards += mixed
    ids = [c['id'] for c in cards]
    assert len(ids) == len(set(ids)), 'two cards share an id'
    for c in cards: c['solved'] = None   # filled in by hand when an answer is accepted: {"by": "first name"}

    # Everyone on the Wheel who has died, for "Find someone" (people with no open mystery still show, with a way to help).
    people = []
    for k, a in sorted(A.items(), key=lambda x: int(x[0])):
        if a['gen'] < 3 or alive_or_private(a) or a['pid'] in {x['pid'] for x in people}: continue
        place = (a['birthPlace'] or '').split(',')[-1].strip()
        people.append(dict(person(a['pid']), born=place, gen=a['gen']))
    solved = []
    for s in RESEARCH_SOLVED:
        if s.get('after') == 'round5' and not ROUND5_LIVE: continue
        assert s['pid'] in by_pid and not alive_or_private(by_pid[s['pid']][1]), 'solved entry about someone not shown: ' + s['q']
        solved.append(dict(person(s['pid']), date=s['date'], q=s['q'], answer=s['answer'], by=s['by'], source=s['source']))
    link = sys.argv[sys.argv.index('--wheel-link') + 1] if '--wheel-link' in sys.argv else 'wheel.html'
    data = ('const OWNER = ' + json.dumps(OWNER) + ';\nconst MYSTERY_ENDPOINT = ' + json.dumps(ENDPOINT) + ';\nconst MYSTERY_HELP = ' + json.dumps(HELP) + ';\nconst WHEEL_LINK = ' + json.dumps(link) + ';\nconst MYSTERIES = ' + json.dumps(cards, ensure_ascii=False, indent=0) +
            ';\nconst MYSTERY_PEOPLE = ' + json.dumps(people, ensure_ascii=False) + ';\nconst SOLVED = ' +
            json.dumps(solved, ensure_ascii=False, indent=0) + ';\n')
    t = open(page, encoding='utf-8').read()
    a, b = t.find('/*MYSTERIES-START*/'), t.find('/*MYSTERIES-END*/')
    assert a != -1 and b > a, 'markers missing in ' + page
    t = t[:a] + '/*MYSTERIES-START*/\n' + data + t[b:]
    open(page, 'w', encoding='utf-8').write(t)
    report.append('%d cards: %d hand-written, %d automatic; %d people to find; %d solved shown (%d waiting for Round 5)' % (
        len(cards), len(HAND), len(mixed), len(people), len(solved), sum(1 for s in RESEARCH_SOLVED if s.get('after') == 'round5' and not ROUND5_LIVE)))
    print('\n'.join(report))
    if '--report' in sys.argv:
        with open(sys.argv[sys.argv.index('--report') + 1], 'w', encoding='utf-8') as fh:
            for c in cards: fh.write('%s | %s | %s | %s\n' % (c['id'], c['kind'], c['name'], c['q']))

if __name__ == '__main__':
    main()
