"""Every Wheel card links to the person's whole family on family.html ("Everyone in the family tree"), 13 Dec 2026.
Shown only on archives that have whole-family-data.js: the link is switched on by WHOLE_FAMILY_PAGE in wheel.html.
    python3 -I tools/wheel_whole_family_link.py     # from the repo root; safe to run again
"""
import glob, os
OLD = """    function familyHtml(ahn) {
      const f = FAMILY[ahn]; if (!f) return '';"""
NEW = """    const WHOLE_FAMILY_PAGE = 'family.html';   // Everyone in the family tree (tools/whole_family_gedcom.py)
    function familyHtml(ahn) {
      const wf = typeof WHOLE_FAMILY_PAGE === 'string' && ahn > 1
        ? `<div class="pt-3 border-t border-hairline"><a href="${WHOLE_FAMILY_PAGE}#a${ahn}" class="text-xs font-semibold text-ink underline decoration-hairline underline-offset-2 hover:decoration-ink" style="display:inline-flex;align-items:center;min-height:44px">Their whole family in the family tree</a></div>` : '';
      const f = FAMILY[ahn]; if (!f) return wf;"""
OLD_RET = """      return block('Siblings', f.s, f.sx) + block('Half-siblings', f.h, 0) + block('Children', f.k, f.kx);
    }"""
NEW_RET = """      return block('Siblings', f.s, f.sx) + block('Half-siblings', f.h, 0) + block('Children', f.k, f.kx) + wf;
    }"""
if not os.path.exists('whole-family-data.js'): raise SystemExit('no whole-family-data.js here: build it first')
for f in sorted(glob.glob('wheel*.html')):
    t = open(f, encoding='utf-8').read()
    if 'WHOLE_FAMILY_PAGE' in t: print(f, 'already done'); continue
    if t.count(OLD) != 1 or t.count(OLD_RET) != 1: print(f, 'skipped (no family block)'); continue
    open(f, 'w', encoding='utf-8').write(t.replace(OLD, NEW).replace(OLD_RET, NEW_RET)); print(f, 'patched')
