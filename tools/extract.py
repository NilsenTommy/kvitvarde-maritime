"""Copies the public product facts from the library into data/. python3 extract.py <library repo>"""
import json, re, shutil, sys
from pathlib import Path
lib = Path(sys.argv[1]); root = Path(__file__).resolve().parents[1]
cat = json.load(open(lib / 'catalog.json')); M = {m['id']: m for m in cat['models']}
sel = json.load(open(root / 'data/selection.json'))
def plain(s): return re.sub(r'\[`?([^\]`]+)`?\]\([^)]*\)', r'\1', s).replace('`', '').replace('**', '').strip()
def named(s):
    """Model ids in running text are replaced by product names."""
    return re.sub(r'\b([a-z0-9]+(?:-[a-z0-9.]+)+)\b', lambda m: M[m[1]]['name'] if m[1] in M else m[1], s)
def rows(block):
    r = [[named(plain(c)) for c in l.strip().strip('|').split('|')] for l in block.splitlines() if l.startswith('|')]
    return [x for x in r if not set(''.join(x)) <= set('-: ')]
out = {}
for key, v in sel.items():
    for i in v['ids']:
        m = M[i]; text = (lib / m['path'] / 'README.md').read_text()
        head, *parts = re.split(r'^## ', text, flags=re.M)
        S = {p.split('\n', 1)[0].strip(): p.split('\n', 1)[1].strip() for p in parts}
        intro = [p for p in head.split('\n\n') if p.strip() and not p.startswith(('#', '!', '|', '**'))]
        this = re.search(r'\*\*This model:\*\*\s*(.+)', head)
        para = lambda k: [named(plain(p)) for p in S.get(k, '').split('\n\n') if p.strip() and not p.startswith(('|', 'In the packages', 'See it in place'))]
        tech = rows(S.get('Technical data', ''))
        out[i] = dict(id=i, range=key, name=m['name'], code=m['product'], summary=m['summary'], intro=named(plain(' '.join(intro))) or m['summary'],
            this=named(plain(this[1])) if this else '', size=m['size_mm'], controls=m['controls'], screens=m['screens'], triangles_far=m['far']['triangles'], far_from=m['far']['from_m'],
            technical=[r for r in tech if any(r)], technical_note=[named(plain(p)) for p in S.get('Technical data', '').split('\n\n') if p.strip() and not p.startswith('|')],
            when=para('When to use it'), where=para('Where to put it'), variants=rows(S.get('Variants', ''))[1:],
            connections=rows(S.get('Connections', ''))[1:], control_groups=rows(S.get('Controls', ''))[1:],
            files=[r for r in rows(S.get('Files', ''))[1:]])
totals = dict(version=cat['version'], models=len(M), categories=len(cat['categories']), signs=len(cat['signs']), programs=len(cat['programs']), layouts=len(cat['layouts']), packages=len(cat['packages']), controls=sum(m['controls'] for m in M.values()))
json.dump(dict(totals=totals, products=out, programs=cat['programs'], categories=[dict(title=c['title'], count=c['count'], description=c['description']) for c in cat['categories']]), open(root / 'data/library.json', 'w'), indent=1)
img = root / 'assets/img'; (img / 'scenes').mkdir(parents=True, exist_ok=True); (img / 'software').mkdir(exist_ok=True)
SC = dict(machinery='room-main-engine', propulsion='stern-arrangements', mooring='mooring-forecastle', cargo='self-unloading-deck', wind='rotor-sail-deck', safety='boat-deck-passenger-ship', light='lighting-hall')
for k, l in SC.items(): shutil.copy(lib / f'layouts/{l}/preview.jpg', img / f'scenes/{k}.jpg')
for p in (lib / 'software/docs/pictures').glob('*.jpg'): shutil.copy(p, img / 'software' / p.name)
print(totals, len(out))
