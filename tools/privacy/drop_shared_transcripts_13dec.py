#!/usr/bin/env python3
"""Take down two word-for-word family write-ups copied from other members' Ancestry trees (13 Dec 2026).

The 1999 "Family life of Joseph and Dolly Brewer" names relatives it describes as living, and the master
sheet's Family Lore tab marks both Brewer write-ups "Sheet only until the writer or the family says it can be
published". The photo/document record stays, and so do our own retold story cards; only the "tx" (the
transcript panel) goes. Matched by title, so it is safe to run again.
    python3 -I tools/privacy/drop_shared_transcripts_13dec.py
"""
import json, re
FILES = ['storymap.html', 'wheel.html', 'wheel-trial-mysteries.html', 'wheel-trial-marriages.html']
TITLES = {'The family life of Joseph and Dolly Brewer', 'Joseph and Dolly Johnson Brewer: a sketch by their daughter Lucy'}
NEEDLES = ['My oldest brother living', 'Written by,Mary Jane Brewer Jones']

def main():
    for f in FILES:
        t = open(f, encoding='utf-8').read()
        n = 0
        # every JSON object holding a "tx" panel: find the panel, walk back to the record's title
        for m in list(re.finditer(r',\s*"tx":\s*\{', t))[::-1]:
            start = m.start()
            obj, end = json.JSONDecoder().raw_decode(t[m.end() - 1:])
            end = m.end() - 1 + end
            head = t[max(0, start - 6000):start]
            titles = re.findall(r'"(?:t|title)":\s*"((?:[^"\\]|\\.)*)"', head)
            if titles and json.loads('"%s"' % titles[-1]) in TITLES:
                t = t[:start] + t[end:]
                n += 1
        left = sum(t.count(x) for x in NEEDLES)
        open(f, 'w', encoding='utf-8').write(t)
        print('%s: %d transcript panels removed; %d tell-tale lines left' % (f, n, left))
        if left:
            raise SystemExit('still present in ' + f)

if __name__ == '__main__':
    main()
