"""Copies the public facts and pictures of the whole library into data/ and assets/img/.

python3 tools/extract.py <library repo> [--no-pictures]
The library needs catalog.json, every README.md and preview.jpg under models/ and layouts/, and signs/png/.
"""
import json, re, shutil, sys
from pathlib import Path
from PIL import Image
lib = Path(sys.argv[1]); root = Path(__file__).resolve().parents[1]
cat = json.load(open(lib / 'catalog.json')); M = {m['id']: m for m in cat['models']}
S = json.load(open(root / 'data/structure.json'))

def text(s):
    """Markdown to plain text. A model id becomes {{id}}: a link on the page, the product name in a PDF file."""
    s = re.sub(r'\s*See [^.]*\[?`?guides/[^.]*(\.md[^.]*)*\.?$', '', s)
    s = re.sub(r'\[`?([^\]`]+)`?\]\([^)]*\)', r'\1', s).replace('`', '').replace('**', '')
    return re.sub(r'(?<![\w{-])([a-z0-9]+(?:-[a-z0-9.]*[a-z0-9])+)(?![\w-])', lambda m: '{{%s}}' % m[1] if m[1] in M else m[1], s).strip()
def public(s):
    """Leaves out sentences that point to files only the library's own users have."""
    return ' '.join(x for x in re.split(r'(?<=[.:!?])\s+(?=[A-Z\[`*])', s) if not re.search(r'guides?/|\.md\b(?!\))|kvitvarde\.py', re.sub(r'\]\([^)]*README\.md[^)]*\)', ']', x)))
def rows(block, text=text):
    r = [[text(public(c)) for c in l.strip().strip('|').split('|')] for l in block.splitlines() if l.startswith('|')]
    return [x for x in r if not set(''.join(x)) <= set('-: ')]
def product(i, m):
    head, *parts = re.split(r'^## ', (lib / m['path'] / 'README.md').read_text(), flags=re.M)
    sec = {p.split('\n', 1)[0].strip(): p.split('\n', 1)[1].strip() for p in parts}
    intro = [p for p in head.split('\n\n') if p.strip() and not p.strip().startswith(('#', '!', '|', '**'))]
    this = re.search(r'\*\*This model:\*\*\s*(.+)', head)
    def para(k): return [t for t in (text(public(p)) for p in sec.get(k, '').split('\n\n') if p.strip() and not p.startswith(('|', 'In the package', 'See it in place', '```'))) if t]
    # "Stands on its foot: ... The origin is ..." is written for the people who place the model
    mount = next((r[1] for r in rows(head) if r[0] == 'Mounting'), '')
    return dict(id=i, category=m['category'], name=m['name'], code=m['product'], summary=text(m['summary']), intro=text(public(' '.join(intro))) or text(m['summary']),
        this=text(this[1]) if this else '', size=m['size_mm'], era=m.get('era'), mounting=mount.split('. ', 1)[-1], controls=m['controls'], screens=m['screens'],
        triangles_far=m['far']['triangles'], far_from=m['far']['from_m'], layouts=m['layouts'], words=' '.join(w for w in [*m['aliases'], *m['keywords']] if '_' not in w),
        technical=[r for r in rows(sec.get('Technical data', '')) if any(r)], when=para('When to use it') or [text(m['use'])], where=para('Where to put it'), together=para('Works together with'),
        variants=rows(sec.get('Variants', ''))[1:], connections=rows(sec.get('Connections', ''))[1:], control_groups=rows(sec.get('Controls', ''))[1:], files=rows(sec.get('Files', ''), lambda c: c.replace('`', '').strip())[1:])

out = {i: product(i, m) for i, m in M.items()}
totals = dict(version=cat['version'], models=len(M), categories=len(cat['categories']), signs=len(cat['signs']), programs=len(cat['programs']), layouts=len(cat['layouts']), packages=len(cat['packages']), controls=sum(m['controls'] for m in M.values()))
signs = [dict(id=s['id'], group=s['group'], code=s['code'], name=s['en'], use=text(s['use'])) for s in cat['signs']]
rooms = {l['id']: dict(title=l['title'], description=S['room_text'].get(l['id']) or text(l['description']), use=text(l.get('use') or ''), models=l['models']) for l in cat['layouts']}
json.dump(dict(totals=totals, categories=[dict(id=c['id'], title=c['title'], count=c['count'], description=c['description']) for c in cat['categories']], programs=cat['programs'], rooms=rooms, signs=signs, products=out), open(root / 'data/library.json', 'w'), indent=0, ensure_ascii=False)

if '--no-pictures' not in sys.argv:
    img = root / 'assets/img'
    for d in ('scenes', 'software', 'models', 'rooms', 'signs'): (img / d).mkdir(parents=True, exist_ok=True)
    def webp(src, dst, box, q):
        im = Image.open(src); im = im.convert('RGBA' if im.mode in ('P', 'RGBA', 'LA') else 'RGB'); im.thumbnail(box); im.save(dst, quality=q, method=6)
    for i, m in M.items(): webp(lib / m['path'] / 'preview.jpg', img / f'models/{i}.webp', (780, 780), 80)
    for i in rooms:
        if (lib / f'layouts/{i}/preview.jpg').exists(): webp(lib / f'layouts/{i}/preview.jpg', img / f'rooms/{i}.webp', (1280, 1280), 80)
        else: print('NO PICTURE of the room', i)
    for s in signs:
        f = lib / f'signs/png/en/{s["id"]}.png'
        webp(f if f.exists() else lib / f'signs/png/symbol/{s["id"]}.png', img / f'signs/{s["id"]}.webp', (240, 240), 85)
    for d, keep in (('models', M), ('rooms', rooms), ('signs', {s['id'] for s in signs})):
        for f in (img / d).glob('*.webp'):
            if f.stem not in keep: f.unlink()
    # a line without a room of its own gets a picture of its products side by side
    for k, v in S['lines'].items():
        if v['picture'][0] != '@': continue
        ims = [Image.open(lib / M[i]['path'] / 'preview.jpg').convert('RGB') for i in v['picture'][1:].split(',')]
        W, H = 1280, 720; o = Image.new('RGB', (W, H), ims[0].getpixel((3, 3))); from PIL import ImageChops
        cut = []
        for im in ims:
            d = ImageChops.difference(im, Image.new('RGB', im.size, im.getpixel((3, 3)))).convert('L').point(lambda p: 255 if p > 14 else 0); cut.append(im.crop(d.getbbox()))
        real = [M[i]['size_mm'][1] for i in v['picture'][1:].split(',')]; top = max(real); hs = [470 * max(.35, (r / top) ** .8) for r in real]
        ws = [c.width * h / c.height for c, h in zip(cut, hs)]; f = min(1, (W - 60 - 24 * (len(ws) - 1)) / sum(ws)); gap = (W - sum(ws) * f) / (len(ws) + 1); x = gap
        for c, w, h in zip(cut, ws, hs): c = c.resize((round(w * f), round(h * f)), Image.LANCZOS); o.paste(c, (round(x), round(H / 2 + 235 * f - c.height))); x += w * f + gap
        o.save(img / f'rooms/line-{k}.webp', quality=84)
    SC = dict(machinery='room-main-engine', propulsion='stern-arrangements', mooring='mooring-forecastle', cargo='self-unloading-deck', wind='rotor-sail-deck', safety='boat-deck-passenger-ship', light='lighting-hall')
    for k, l in SC.items(): shutil.copy(lib / f'layouts/{l}/preview.jpg', img / f'scenes/{k}.jpg')
    for p in (lib / 'software/docs/pictures').glob('*.jpg'): shutil.copy(p, img / 'software' / p.name)
print(totals)
