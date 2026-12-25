#!/usr/bin/env python3
"""Leave held rows off the Wheel family cards (25 Dec 2026, 06 QA H-fs-a). Same rule as the other hold lists:
rows are matched by the sha256 of the name, so the name is never written here. Removes the matching undated
sibling/child rows from FAMILY in every wheel*.html. Idempotent; --check exits 1 if anything would change."""
import sys, json, re, hashlib, pathlib
HOLD = {'9ee241b3850298bd8edab9565ab06b02a88bf348c536e1c33de8e5420abb9889'}
ROOT = pathlib.Path(__file__).resolve().parent.parent
def held(e): return isinstance(e, dict) and not e.get('a') and not re.search(r'\d{4}', json.dumps(e)) and hashlib.sha256(e.get('n', '').encode()).hexdigest() in HOLD
def main():
    changed = []
    for p in sorted(ROOT.glob('wheel*.html')):
        s = p.read_text(encoding='utf-8'); m = re.search(r'const FAMILY = (\{.*?\});\n', s)
        if not m: continue
        F = json.loads(m.group(1)); n = 0
        for k, f in F.items():
            for t in ('s', 'h', 'k'):
                if isinstance(f, dict) and isinstance(f.get(t), list):
                    keep = [e for e in f[t] if not held(e)]; n += len(f[t]) - len(keep)
                    if keep: f[t] = keep
                    else: del f[t]   # a card with no rows of a kind has no list, as elsewhere
        if n:
            s2 = s[:m.start(1)] + json.dumps(F, ensure_ascii=False) + s[m.end(1):]
            changed.append(f'{p.name} ({n})')
            if '--check' not in sys.argv: p.write_text(s2, encoding='utf-8')
    if changed and '--check' in sys.argv: print('would change', ', '.join(changed)); sys.exit(1)
    print('removed rows: ' + ', '.join(changed) if changed else 'nothing to change')
if __name__ == '__main__': main()
