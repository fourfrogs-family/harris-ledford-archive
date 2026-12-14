"""Clint's site: new Family Lore story cards (Family Lore tab rows 36-40) and the new text for row 32
"Lucy at one hundred", read from the Harris Family History Master Sheet on 4 Dec 2026 (change request
claude/change-request-harris-tree-only-wheel-4dec.md, part 3). Adds them to FAMILY_LORE in storymap.html,
then rebuilds the Wheel's STORY_PEOPLE / STORY_TEXT blocks (wheel.html and wheel-trial-*.html) from FAMILY_LORE,
so each person's card lists the stories they are in. Safe to run again (matched on title).
    python3 -I tools/stories/lore_4dec.py
"""
import json, glob, os
NEW = [
 {"year":1901,"title":"The jailer of McKee","place":"McKee, Kentucky","b":"lunsford","lk":"Lunsford","f":"",
  "desc":"Lucy Brewer Lunsford's story says her father-in-law, William Buckner Lunsford, was the jailer at McKee. He was re-elected for a second term on a Saturday and died the following Tuesday of a ruptured appendix. He was 49.",
  "ll":[37.43,-83.994],"pid":"MCKEE_KY","who":["P020"]},
 {"year":1903,"title":"Twelve and already working","place":"Jackson County, Kentucky","b":"lunsford","lk":"Brewer","f":"",
  "desc":"From girlhood Lucy Brewer was sent to help neighbours and relatives when a baby came or someone was sick. At 12, while nursing a sick aunt for two weeks, she heard the aunt's son announce that the two of them were going to be married. She would not go back to stay there again.",
  "ll":[37.42,-84.01],"pid":"JACKSON_CO_KY","who":["P011"]},
 {"year":1908,"title":"\"There goes my husband\"","place":"Sand Lick, Kentucky","b":"lunsford","lk":"Lunsford","f":"",
  "desc":"Walking to a singing school on Sand Lick, Lucy Brewer and her sister Delia saw Johnny Lunsford. Lucy said, \"There goes my husband if I never get him.\" That night they stayed with his sister Betty, and he was there.",
  "ll":[37.474,-84.041],"pid":"WANETA_KY","who":["P011","P010"]},
 {"year":1912,"title":"Everything came out red","place":"Hamilton, Ohio","b":"lunsford","lk":"Lunsford","f":"",
  "desc":"Two days after their wedding in 1912, a jolt wagon took Lucy Brewer and Johnny Lunsford to the train at Berea, in rain the whole way, and they missed the train. Lucy's secondhand red suit ran in their one suitcase, and when they got to Hamilton, all their clothes were red.",
  "ll":[39.383,-84.561],"pid":"HAMILTON_OH","who":["P010","P011"]},
 {"year":1913,"title":"The last man off Summer Street","place":"Hamilton, Ohio","b":"lunsford","lk":"Lunsford","f":"",
  "desc":"When the Great Flood came in late March 1913, Lucy Brewer Lunsford was weeks from having her first baby. She and her mother-in-law, Susan Dixon Lunsford, were taken out the kitchen window in a boat. Johnny stayed to help lift a neighbour's piano onto chairs and wouldn't get in a boat until every family was out. He was the last man off Summer Street. Back home, Lucy's new kitchen cabinet lay face down and fell to pieces when they picked it up.",
  "ll":[39.383,-84.561],"pid":"HAMILTON_OH","who":["P010","P011","P021"]},
]
LUCY100 = ("Lucy Brewer Lunsford, born in a log cabin on Sand Lick in 1891, turned 100 on 1 April 1991. At her party in Hamilton there were "
           "135 guests from eight states, and she got 91 cards. Her secret for a long life: \"Work hard. Pray a lot, and try to do the Lord's will.\" "
           "When her pastor said she'd been asleep when he visited, she told him, \"Just because my eyes are closed, doesn't mean that I am asleep.\" "
           "She lived to 101. The family has a photograph of the day.")
KEY = 'const FAMILY_LORE = '
def grab(t, key):
    i = t.index(key) + len(key); obj, n = json.JSONDecoder().raw_decode(t[i:]); return obj, i, i + n
def main():
    t = open('storymap.html', encoding='utf-8').read()
    L, a, b = grab(t, KEY)
    have = {x['title'] for x in L}
    at = next((i for i, x in enumerate(L) if x['title'] == 'Hauling fish'), len(L))
    for s in reversed(NEW):
        if s['title'] not in have: L.insert(at, s)
    for x in L:
        if x['title'] == 'Lucy at one hundred': x['desc'] = LUCY100
    t = t[:a] + json.dumps(L, ensure_ascii=False) + t[b:]
    open('storymap.html', 'w', encoding='utf-8').write(t)
    print('storymap.html: %d stories' % len(L))
    sp, st = {}, {}
    for x in L:
        for p in x['who']: sp.setdefault(p, []).append(x['title'])
        st[x['title']] = {'y': x['year'], 'p': x['place'], 'd': x['desc']}
    for f in ['wheel.html'] + sorted(glob.glob('wheel-trial-*.html')):
        w = open(f, encoding='utf-8').read()
        for tag, obj in (('STORY-PEOPLE', sp), ('STORY-TEXT', st)):
            s, e = '/*%s-START*/' % tag, '/*%s-END*/' % tag
            if s not in w: continue
            w = w[:w.index(s) + len(s)] + json.dumps(obj, ensure_ascii=False) + w[w.index(e):]
        open(f, 'w', encoding='utf-8').write(w)
        print(f, ': stories for %d people' % len(sp))
if __name__ == '__main__': main()
