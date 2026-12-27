"""Clint's Wheel and Home: no bare "the tree" (Halley, 4 Dec 2026, about midnight: "remove the 121 mentions").

Visitors won't know whose tree "the tree" is. Every mention that means John Harris's tree names it:
"John Carl Harris's family tree on Ancestry" (the same words as on his StoryMap, tools/harris_copy_3dec.py). "Unproven (tree
only):" in the Wheel's research notes becomes "Unproven:" (the note itself says where the link comes from).
Left as they are: the literal tree ("reading his bible under the tree in the back yard"), the hidden "Twice in the tree"
colouring (not shown), and the §6 heading "Further back in the family tree" (the same on every family site).
Harris & Ledford site only. Run from the repo root; safe to run again.
    python3 -I tools/harris_tree_words.py
"""
import re

JH = "John Carl Harris's family tree on Ancestry"
KEEP = ("under the tree in the back yard", "Twice in the tree", "In the tree twice", "Further back in the family tree")

def fix(s):
    s = s.replace("Unproven (tree only): the link to parents comes from the family tree on Ancestry",
                  f"Unproven: the link to parents comes from {JH}")
    s = s.replace("(From John Harris's notes in the family tree", "(From John Harris's notes in his family tree on Ancestry")
    s = s.replace("and the tree lists his will", "and it lists his will")
    s = s.replace("A story attached in the tree is titled", f"A story attached to {JH} is titled")
    s = s.replace("rests on the tree alone", f"rests on {JH} alone")
    s = re.sub(r"\bthe family tree on Ancestry\b", JH, s)
    s = re.sub(r"\b(in|from|under|by) the (?:family )?tree\b", lambda m: f"{m.group(1)} {JH}", s)
    s = re.sub(r"(?<![\w'])The (?:family )?tree (?=(?:cites|gives|lists|records|says|has|names|places)\b)", JH + " ", s)
    s = re.sub(r"\bHealth note from " + re.escape(JH), "Health note from " + JH, s)
    return s

for p in ['wheel.html', 'index.html']:
    s = open(p, encoding='utf-8').read(); print(p)
    # protect the lines that stay
    held = {}
    for i, k in enumerate(KEEP):
        tok = f'\u0000KEEP{i}\u0000'; held[tok] = k; s = s.replace(k, tok)
    n0 = len(re.findall(r'\b[Tt]he (?:family )?tree\b', s))
    s = fix(s)
    n1 = len(re.findall(r'\b[Tt]he (?:family )?tree\b', s))
    for tok, k in held.items(): s = s.replace(tok, k)
    open(p, 'w', encoding='utf-8').write(s)
    print(f'  "the tree" mentions: {n0} before, {n1} after' + ('' if n1 else ''))
    left = re.findall(r'[^."{}\[\]]{0,50}\b[Tt]he (?:family )?tree\b[^."{}\[\]]{0,40}', s)
    for x in left: print('   still:', x.strip()[:110])
print('Done.')
