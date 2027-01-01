"""Builds the whole site and the PDF files from data/. python3 tools/build.py [--no-pdf]"""
import itertools, functools, html, http.server, json, re, sys, threading
from pathlib import Path
R = Path(__file__).resolve().parents[1]
D = json.load(open(R / 'data/library.json')); SEL = json.load(open(R / 'data/selection.json'))
P, T = D['products'], D['totals']; ST = json.load(open(R / 'data/structure.json')); PAGES = []
LINES, DEPTS, ROOMS = ST['lines'], ST['departments'], D['rooms']; CAT = {c['id']: {**c, 'description': ST['category_text'].get(c['id'], c['description'])} for c in D['categories']}
DEPT = {c: d for d, v in DEPTS.items() for c in v['categories']}; BY = {c: [p for p in P.values() if p['category'] == c] for c in CAT}
RANGE = {i: k for k, v in SEL.items() for i in v['ids']}; FEATURED = set(RANGE); F = {i: P[i] for i in RANGE}
SIGNS = {'escape': 'Escape routes', 'emergency': 'Emergency equipment', 'lifesaving': 'Life-saving', 'launching': 'Launching instructions', 'fire': 'Fire equipment', 'plan': 'Fire plan symbols', 'prohibition': 'Prohibition', 'warning': 'Warning', 'mandatory': 'Mandatory', 'security': 'Security', 'rooms-bridge': 'Rooms: bridge and engine', 'rooms-accommodation': 'Rooms: accommodation', 'rooms-deck': 'Rooms: deck', 'pipes': 'Pipes', 'dangerous-goods': 'Dangerous goods', 'chemicals': 'Chemicals', 'garbage': 'Garbage', 'hull': 'Hull'}
REPO = 'https://github.com/NilsenTommy/kvitvarde-maritime'
STORE = 'https://www.cgtrader.com/designers/kvitvarde'
e = lambda s: html.escape(str(s))
CAIRN = (R / 'assets/cairn.svg').read_text().replace('<svg ', '<svg aria-hidden="true" ')
DISCLAIMER = 'KVITVARDE is a fictional manufacturer. We supply digital 3D models for games and simulation, not physical or type-approved equipment. Nothing here is to be used to design, buy or operate real equipment on a ship.'
CREDIT = 'Pictures from a ship simulator with KVITVARDE equipment installed. Map data © Kartverket (CC BY 4.0), with data from NGU, Kystverket and Fiskeridirektoratet (NLOD).'
NOTE = 'Sizes, ratings and weights are rounded typical values for simulation, not taken from a manufacturer\'s data sheet.'
def size(p): return ' × '.join(f'{round(x):,}' for x in p['size']) + ' mm'
def logo(root): return f'<a class="logo" href="{root}index.html">{CAIRN}<span>KVITVARDE <small>Maritime</small></span></a>'
def page(path, title, body, desc, crumbs=()):
    root = '../' * path.count('/')
    nav = ''.join(f'<a href="{root}{u}"{" aria-current=\"page\"" if path.startswith(u.split("/")[0] + "/") else ""}>{n}</a>' for u, n in (('products/index.html', 'Products'), ('lines/index.html', 'Design lines'), ('rooms/index.html', 'Rooms and decks'), ('signs/index.html', 'Signs'), ('software/index.html', 'Display software'), ('catalogues/index.html', 'Catalogues'), ('about/index.html', 'About')))
    trail = '<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>' + ''.join(f'<li><a href="{root}{u}">{e(n)}</a></li>' for u, n in crumbs) + '</ol></nav>' if crumbs else ''
    f = R / path; f.parent.mkdir(parents=True, exist_ok=True); PAGES.append(path)
    f.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="icon" href="{root}assets/favicon.svg"><link rel="stylesheet" href="{root}assets/site.css"><script defer src="{root}assets/site.js"></script><script defer src="{root}assets/analytics.js"></script></head><body>
<a class="skip" href="#main">Skip to content</a><header class="top"><div class="wrap">{logo(root)}<button type="button" class="menu" aria-expanded="false" aria-controls="nav">Menu</button><div id="nav"><nav aria-label="Main">{nav}</nav><form class="find" action="{root}products/index.html" role="search"><input type="search" name="q" aria-label="Search all products" placeholder="Search {T["models"]:,} products"><button>Search</button></form></div></div></header><main id="main">{trail}{body}</main>
<footer><div class="wrap"><div><p>{DISCLAIMER}</p><p>© 2026 KVITVARDE. All rights reserved.</p></div><div><p><a href="{STORE}">Buy models or enquire on CGTrader</a></p><p><a href="{root}catalogues/index.html">Download the catalogues</a></p></div></div></footer></body></html>''')
def cap(): return '<svg class="cap" style="background:#F3F6F5" viewBox="0 0 1440 56" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0H1440V44H1010C970 44 960 14 920 14H0Z" fill="#11191B"/><path d="M0 14H920C960 14 970 44 1010 44H1440V56H1010C964 56 954 26 914 26H0Z" fill="#fff"/></svg>'
def linked(t, root):
    """{{id}} becomes a link to the product; without a root, only its name (PDF files)."""
    return re.sub(r'\{\{([^}]+)\}\}', lambda m: f'<a href="{root}products/{m[1]}.html">{e(P[m[1]]["name"])}</a>' if root is not None else e(P[m[1]]['name']), e(t))
def bare(t): return html.unescape(linked(t, None))
def line_of(p):
    """The line follows from the category. An older unit in a category of today belongs to the collection."""
    k = ST['category_lines'].get(p['category'], 'today'); return 'period' if k == 'today' and p['era'] else k
def years(p): return f'{p["era"][0]} to {p["era"][1]}' if p['era'] else ''
def card(p, root): return f'<a class="item" href="{root}products/{p["id"]}.html"><img src="{root}assets/img/models/{p["id"]}.webp" alt="" loading="lazy" width="780" height="530"><b>{e(p["name"])}</b><span>{p["code"]}, {years(p) or size(p)}</span></a>'
def tile(href, img, title, text, count='', cls=''): return f'<a class="tile {cls}" href="{href}"><img src="{img}" alt="" loading="lazy" width="1280" height="720"><span class="t"><b>{e(title)}</b><i>{e(count)}</i></span><span>{e(text)}</span></a>'
def table(rows, head=None, root=None):
    h = '<tr>' + ''.join(f'<th>{e(x)}</th>' for x in head) + '</tr>' if head else ''
    return f'<div class="scroll"><table>{h}' + ''.join('<tr>' + ''.join(f'<td>{linked(c, root)}</td>' for c in r) + '</tr>' for r in rows) + '</table></div>'
def paras(x, root=None): return ''.join(f'<p>{linked(t, root)}</p>' for t in x)
def general(p): return [('Product number', p['code']), ('Size, width × height × depth', size(p)), ('Moving controls and parts', p['controls']), ('Screens', p['screens']), ('Distance model', f'{p["triangles_far"]:,} triangles, from {p["far_from"]} m')]


ONBOARD = ''.join(f'<figure><a href="assets/img/{f}.jpg"><img src="assets/img/{f}.jpg" alt="{t}" loading="lazy" width="2134" height="1200"></a><figcaption>{t}</figcaption></figure>' for f, t in (('scenes/bridge', 'Daytime, from behind the two operator seats'), ('game/bridge-evening', 'Low evening sun on the same desks'), ('game/bridge-twilight', 'Winter twilight with the wheelhouse lights off')))
def cat_url(c): return f'products/{DEPT[c]}/{c}.html'
def cat_title(c): return ST['category_titles'].get(c, CAT[c]['title'])
def shelves(c, root):
    """The products of a category. Long categories are divided by category_groups in structure.json: the first pattern that fits decides; oldest first."""
    grid = lambda ps: f'<div class="grid">{"".join(card(p, root) for p in ps)}</div>'
    if c not in ST['category_groups']: return grid(BY[c])
    left = sorted(BY[c], key=lambda p: (p['era'] or [0])[0]); out = []
    for n, (title, pat) in enumerate(ST['category_groups'][c]):
        ps = [p for p in left if re.match(pat, p['id'])]; left = [p for p in left if p not in ps]; assert ps, (c, title)
        out.append((f'g{n}', title, ps))
    assert not left, f'{c}: no group for {[p["id"] for p in left]}'
    return '<nav class="jump" aria-label="Groups in this category">' + ''.join(f'<a href="#{g}">{e(t)}</a>' for g, t, _ in out) + '</nav>' + ''.join(f'<div class="group"><h2 class="line" id="{g}">{e(t)} <span>{len(ps)}</span></h2>{grid(ps)}</div>' for g, t, ps in out)
def cat_line(c): return ST['category_lines'].get(c, 'today')
def cat_img(c):
    """The picture of a category: the one in structure.json, a featured product, or the product used in most rooms."""
    ps = BY[c]; return ST['category_pictures'].get(c) or next((p['id'] for p in ps if p['id'] in FEATURED), None) or max(ps, key=lambda p: len(p['layouts']))['id']
def cat_tile(c, root): return tile(root + cat_url(c), f'{root}assets/img/models/{cat_img(c)}.webp', cat_title(c), CAT[c]['description'], f'{len(BY[c])} products', 'cat')
def room_img(i):
    if (R / f'assets/img/rooms/{i}.webp').exists(): return f'assets/img/rooms/{i}.webp'
    return f'assets/img/models/{next((m for m in ROOMS[i]["models"] if m.startswith("hatch-cover")), next(iter(ROOMS[i]["models"])))}.webp'
def room_tile(i, root): r = ROOMS[i]; return tile(f'{root}rooms/{i}.html', root + room_img(i), r['title'], r['description'], '', 'cat')
def dept_count(d): return sum(len(BY[c]) for c in DEPTS[d]['categories'])
def dept_tiles(root): return '<div class="tiles dense">' + ''.join(tile(f'{root}products/{d}/index.html', f'{root}assets/img/rooms/{v["picture"]}.webp', v['title'], v['lead'], f'{dept_count(d)} products') for d, v in DEPTS.items()) + '</div>'
def line_img(k): v = LINES[k]['picture']; return f'assets/img/rooms/line-{k}.webp' if v[0] == '@' else f'assets/img/rooms/{v}.webp'
def line_count(k): return sum(line_of(p) == k for p in P.values())
def wide(k): return line_count(k) > 150   # too many for one page: show the categories instead of the products
def line_tiles(root): return '<div class="tiles">' + ''.join(tile(f'{root}lines/{k}.html', root + line_img(k), v['title'], v['lead'], f'{line_count(k):,} products') + '' for k, v in LINES.items()) + '</div>'

def check():
    placed = [c for d in DEPTS.values() for c in d['categories']]; rooms = [i for g in ST['rooms'].values() for i in g['ids']]
    for what, have, want in (('categories', placed, list(CAT)), ('rooms', rooms, list(ROOMS))):
        assert sorted(have) == sorted(want), f'data/structure.json: {what} missing {set(want) - set(have)}, unknown {set(have) - set(want)}, twice {[x for x in set(have) if have.count(x) > 1]}'

def site():
    check()
    onboard = ONBOARD
    page('index.html', 'KVITVARDE Maritime: 3D ship equipment for games and simulators', f'''
<div class="hero"><div class="wrap"><h1>Ship equipment for<br>simulators and games</h1><p>{T["models"]:,} units as 3D models, from bridge desks to main engines and rotor sails, with working controls, connection points and documentation.</p><div class="actions"><a class="btn alt" href="products/index.html">See all products</a><a class="btn" href="{STORE}">Buy on CGTrader</a></div></div></div>
<div class="heroimg"><img src="assets/img/scenes/hero.jpg" alt="KVITVARDE bridge on a coastal cargo ship under way near land, with radar, conning and chart on the displays" width="2134" height="1200"><p class="credit wrap">{CREDIT}</p></div>{cap()}
<section><div class="wrap"><h2>Products by part of the ship</h2>{dept_tiles('')}</div></section>
<section class="tint"><div class="wrap"><h2>Design lines</h2><p>Choose the line that belongs to the year your ship was built.</p>{line_tiles('')}</div></section>
<section><div class="wrap"><h2>On board, day and night</h2><p>The same bridge from morning to dusk. The displays run live software.</p><div class="onboard">{onboard}</div><p class="note">{CREDIT}</p></div></section>
<section class="tint"><div class="wrap"><h2>What comes with a unit</h2><div class="facts">
<div><h3>Three levels of detail</h3><p>A room model, a close-up model with every part loose, and a one-material model for the distance, all in glTF. A Blender source file with textures.</p></div>
<div><h3>Controls that move</h3><p>{T["controls"]:,} buttons, levers, doors and valves across the library, with positions, movement and end stops as data.</p></div>
<div><h3>Parts that fit</h3><p>Named connection points join engine to gear and shaft, conveyor to conveyor, and grab to hook.</p></div>
<div><h3>Documentation per unit</h3><p>What it is, when to use it, where to put it, variants, size and technical data.</p></div></div></div></section>
<section><div class="wrap"><h2>Display software in the same design</h2><p>{T["programs"]} programs for radar, chart, engine, ballast, alarms and more, with day, dusk and night palettes.</p><p><a href="software/index.html">See the screens</a></p><p><a href="software/index.html"><img src="assets/img/game/bridge-displays.jpg" alt="Radar, conning and chart displays on the bridge desk" loading="lazy" width="1500" height="750"></a></p></div></section>''', 'KVITVARDE supplies 3D models of ship equipment for games and simulators.')

    # products: the departments, and the finder over the whole library
    order = [c for d in DEPTS.values() for c in d['categories']]
    json.dump(dict(cats=[[cat_title(c), DEPT[c], cat_line(c)] for c in order], items=[[p['id'], p['name'], p['code'], order.index(p['category']), size(p), years(p), p['words']] for c in order for p in BY[c]]), open(R / 'assets/catalogue.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    opt = lambda items: '<option value="">All</option>' + ''.join(f'<option value="{k}">{e(v["title"])}</option>' for k, v in items.items())
    index = ''.join(f'<div><h3><a href="{d}/index.html">{e(v["title"])}</a></h3><ul>' + ''.join(f'<li><a href="{DEPT[c]}/{c}.html">{e(cat_title(c))}</a> <span>{len(BY[c])}</span></li>' for c in v['categories']) + '</ul></div>' for d, v in DEPTS.items())
    page('products/index.html', 'Products | KVITVARDE Maritime', f'''<section class="tight"><div class="wrap"><h1>Products</h1>
<form class="finder" role="search"><label class="q">Search {T["models"]:,} products<input type="search" name="q" autocomplete="off" placeholder="Name, product number or keyword"></label><label>Design line<select name="line">{opt(LINES)}</select></label><label>Part of the ship<select name="dept">{opt(DEPTS)}</select></label></form>
<div id="results" hidden><p id="count" role="status"></p><div class="grid"></div><p><button type="button" class="btn" id="more">Show more</button></p></div>
<div id="browse">{dept_tiles('../')}</div></div></section>
<section class="tint" id="all"><div class="wrap"><h2>All categories</h2><div class="index">{index}</div></div></section>''', f'All {T["models"]:,} KVITVARDE products by part of the ship and design line.')

    for d, v in DEPTS.items():
        lines = [k for k in LINES if any(cat_line(c) == k for c in v['categories'])]; body = ''
        for k in lines:
            tiles = '<div class="tiles dense">' + ''.join(cat_tile(c, '../../') for c in v['categories'] if cat_line(c) == k) + '</div>'
            body += (f'<h2 class="line"><a href="../../lines/{k}.html">{e(LINES[k]["title"])}</a> <span>{e(LINES[k]["years"])}</span></h2>' if len(lines) > 1 else '') + tiles
        # rooms that hold the most products from this department, whole ranges last
        n = {i: sum(1 for m in r['models'] if P[m]['category'] in v['categories']) / len(r['models']) for i, r in ROOMS.items() if i not in ST['rooms']['halls']['ids']}
        near = [i for i in sorted(n, key=lambda i: -n[i]) if n[i] > .25 and (R / f'assets/img/rooms/{i}.webp').exists()][:3]
        seen = f'<section class="tint"><div class="wrap"><h2>In place on a ship</h2><div class="tiles">{"".join(room_tile(i, "../../") for i in near)}</div><p class="after"><a href="../../rooms/index.html">All rooms and decks</a></p></div></section>' if near else ''
        page(f'products/{d}/index.html', f'{v["title"]} | KVITVARDE Maritime', f'<section class="tight"><div class="wrap"><h1>{e(v["title"])}</h1><p>{e(v["lead"])}</p>{body}</div></section>{seen}', v['lead'], [('products/index.html', 'Products')])
        for c in v['categories']:
            side = ''.join(f'<li><a href="{x}.html"{" aria-current=\"page\"" if x == c else ""}>{e(cat_title(x))} <span>{len(BY[x])}</span></a></li>' for x in v['categories'])
            k = cat_line(c)
            page(f'products/{d}/{c}.html', f'{cat_title(c)} | KVITVARDE Maritime', f'''<section class="tight"><div class="wrap shelf"><aside><details class="side" open><summary>{e(v["title"])}</summary><ul>{side}</ul></details></aside><div><h1>{e(cat_title(c))}</h1><p>{e(CAT[c]["description"])}</p><p class="note">{len(BY[c])} products in the <a href="../../lines/{k}.html">{e(LINES[k]["title"])}</a> line</p>
<label class="narrow">Filter this list<input type="search" data-narrow placeholder="Name or number"></label><p class="none" hidden>No product here matches. <a href="../index.html">Search all products</a></p>{shelves(c, "../../")}</div></div></section>''', CAT[c]['description'], [('products/index.html', 'Products'), (f'products/{d}/index.html', v['title'])])

    for i, p in P.items():
        c = p['category']; d = DEPT[c]; k = line_of(p); blocks = []; feat = i in FEATURED; r = '../'
        blocks.append(f'<div><h2>When to use it</h2>{paras(p["when"], r)}</div>')
        if p['where']: blocks.append(f'<div><h2>Where to put it</h2>{paras(p["where"], r)}</div>')
        if p['technical']: blocks.append(f'<div><h2>Technical data</h2>{table(p["technical"], None, r)}<p class="note">{NOTE}</p></div>')
        if p['variants']: blocks.append(f'<div><h2>Variants</h2>{table(p["variants"], ("Model", "Choose it when"), r)}</div>')
        if p['together']: blocks.append(f'<div><h2>Works together with</h2>{paras(p["together"], r)}</div>')
        if p['connections']: blocks.append(f'<div><h2>Connection points</h2>{table([x[:3] + x[-1:] for x in p["connections"]], ("Node", "What", "Type", "Diameter"))}</div>')
        if p['control_groups']: blocks.append(f'<div><h2>Controls</h2>{table(p["control_groups"], ("Type", "Number", "Names"), r)}</div>')
        blocks.append(f'<div><h2>Delivered files</h2>{table(p["files"], ("File", "Size", "For"))}</div>')
        pic = f'<img src="../assets/img/products/{i}.jpg" alt="{e(p["name"])}" width="1440" height="1080">' if feat else f'<img class="plain" src="../assets/img/models/{i}.webp" alt="{e(p["name"])}" width="780" height="530">'
        halls = ST['rooms']['halls']['ids']; rooms = sorted(p['layouts'], key=lambda x: x in halls)[:3]
        where = f'<section><div class="wrap"><h2>See it in place</h2><div class="tiles">{"".join(room_tile(x, r) for x in rooms)}</div></div></section>' if rooms else ''
        shelf = BY[c]; at = shelf.index(p); near = [shelf[(at + n) % len(shelf)] for n in range(1, min(5, len(shelf)))]
        facts = [('Product number', p['code']), ('Size, width × height × depth', size(p))] + ([('Fitted new', f'About {years(p)}')] if p['era'] else []) + [('Mounting', p['mounting'])] + general(p)[2:]
        page(f'products/{i}.html', f'{p["name"]} | KVITVARDE Maritime', f'''<section class="tight"><div class="wrap"><h1 class="name">{e(p["name"])}</h1><div class="pd">{pic}<div><p>{linked(p["intro"], r)}</p>{f'<p><strong>{linked(p["this"], r)}</strong></p>' if p["this"] else ''}{'<p class="note">Shown with three 24 inch displays, which are separate units.</p>' if i == 'console-main' else ''}<p class="actions">{f'<a class="btn" href="../catalogues/datasheets/{i}.pdf">Data sheet (PDF)</a>' if feat else ''}<a class="btn alt edge" href="{STORE}" data-product="{p["code"]}">Enquire</a></p><p>Design line: <a href="../lines/{k}.html">{e(LINES[k]["title"])}</a></p>{table(facts, None, r)}</div></div></div></section>
<section class="tint"><div class="wrap cols">{''.join(blocks)}</div></section>{where}<section{' class="tint"' if where else ''}><div class="wrap"><h2>More in {e(cat_title(c))}</h2><div class="grid">{''.join(card(x, r) for x in near)}</div><p class="after"><a href="{d}/{c}.html">All {len(shelf)} products in this category</a></p></div></section>''', bare(p['summary']), [('products/index.html', 'Products'), (f'products/{d}/index.html', DEPTS[d]['title']), (cat_url(c), cat_title(c))])

    # design lines
    rows = [('Years', 'years'), ('Look', 'lead'), ('Fits', 'fits')]
    cmp = '<div class="scroll"><table class="cmp"><tr><td></td>' + ''.join(f'<th>{e(v["title"])}</th>' for v in LINES.values()) + '</tr>' + ''.join(f'<tr><td>{n}</td>' + ''.join(f'<td>{e(v[f])}</td>' for v in LINES.values()) + '</tr>' for n, f in rows) + '<tr><td>Covers</td>' + ''.join(f'<td>{e(", ".join(v["title"] for d, v in DEPTS.items() if any(cat_line(c) == k for c in v["categories"])) if k != "today" else "Every part of the ship")}</td>' for k in LINES) + '</tr></table></div>'
    page('lines/index.html', 'Design lines | KVITVARDE Maritime', f'<section class="tight"><div class="wrap"><h1>Design lines</h1><p>Ships are fitted out in the style of their time. Start with the year the equipment was made, not the year the ship sails in: an older ship with a rebuilt bridge can use two lines, each in its own room.</p>{line_tiles("../")}</div></section><section class="tint"><div class="wrap"><h2>Compare the lines</h2>{cmp}</div></section>', 'The KVITVARDE design lines and the years they belong to.')
    for k, v in LINES.items():
        groups = ''
        for d, dv in DEPTS.items():
            cs = [c for c in dv['categories'] if cat_line(c) == k]
            if not cs: continue
            if wide(k): groups += f'<div><h3><a href="../products/{d}/index.html">{e(dv["title"])}</a></h3><ul>' + ''.join(f'<li><a href="../{cat_url(c)}">{e(cat_title(c))}</a> <span>{len(BY[c])}</span></li>' for c in cs) + '</ul></div>'
            else: groups += ''.join(f'<h2 class="line"><a href="../{cat_url(c)}">{e(cat_title(c))}</a> <span>{len(BY[c])} products</span></h2><div class="grid">{"".join(card(p, "../") for p in BY[c])}</div>' for c in cs)
        groups = f'<h2>Products in this line</h2><div class="index">{groups}</div>' if wide(k) else groups
        mine = {i: sum(line_of(P[m]) == k for m in r['models']) / len(r['models']) for i, r in ROOMS.items()}   # rooms made mostly from this line, one from each kind first
        kinds = [[i for i in sorted(g['ids'], key=lambda i: -mine[i]) if mine[i] >= (.3 if k != 'today' else .9) and 'rooms/' in room_img(i)] for n, g in ST['rooms'].items() if n != 'halls']
        rs = [x for row in itertools.zip_longest(*kinds) for x in row if x][:9]
        inplace = f'<section class="tint"><div class="wrap"><h2>Put together</h2><div class="tiles">{"".join(room_tile(i, "../") for i in rs)}</div></div></section>' if rs else ''
        page(f'lines/{k}.html', f'{v["title"]} | KVITVARDE Maritime', f'<section class="tight"><div class="wrap"><div class="pd"><img class="plain" src="../{line_img(k)}" alt="{e(v["title"])} equipment" width="1280" height="720"><div><h1 class="name">{e(v["title"])}</h1><p><strong>{e(v["years"])}</strong></p><p>{e(v["lead"])}</p>{table(v["traits"])}<p class="after">{e(v["fits"])}</p></div></div></div></section>{inplace}<section><div class="wrap">{groups}</div></section>', v['lead'], [('lines/index.html', 'Design lines')])

    # rooms and decks
    jump = ''.join(f'<a href="#{g}">{e(v["title"])}</a>' for g, v in ST['rooms'].items())
    page('rooms/index.html', 'Rooms and decks | KVITVARDE Maritime', f'<section class="tight"><div class="wrap"><h1>Rooms and decks</h1><p>{len(ROOMS)} arrangements made from the products. Open one to see what is in it.</p><nav class="jump" aria-label="Kinds of room">{jump}</nav>' + ''.join(f'<h2 class="line" id="{g}">{e(v["title"])}</h2><div class="tiles dense">{"".join(room_tile(i, "../") for i in v["ids"])}</div>' for g, v in ST['rooms'].items()) + '</div></section>', 'Complete bridges, engine rooms, decks and cabins made from KVITVARDE products.')
    for g, v in ST['rooms'].items():
        for i in v['ids']:
            r = ROOMS[i]; own = 'rooms/' in room_img(i); parts = ''
            for c in order:
                ms = [m for m in r['models'] if P[m]['category'] == c]
                if ms: parts += f'<div><h3><a href="../{cat_url(c)}">{e(cat_title(c))}</a></h3><ul>' + ''.join(f'<li><a href="../products/{m}.html">{e(P[m]["name"])}</a> <span>{r["models"][m]}</span></li>' for m in ms) + '</ul></div>'
            page(f'rooms/{i}.html', f'{r["title"]} | KVITVARDE Maritime', f'<section class="tight"><div class="wrap"><h1 class="name">{e(r["title"])}</h1><p>{linked(r["description"], "../")}</p>{f"""<p class="note">For: {linked(r["use"], "../")}</p>""" if r["use"] else ""}<img class="room" src="../{room_img(i)}" alt="{e(r["title"])}" width="1280" height="720">{"" if own else """<p class="note">The picture shows one of the units, not the whole arrangement.</p>"""}</div></section><section class="tint"><div class="wrap"><h2>What is in it</h2><p>{sum(r["models"].values()):,} units of {len(r["models"])} kinds.</p><div class="index">{parts}</div></div></section>', bare(r['description']), [('rooms/index.html', 'Rooms and decks'), (f'rooms/index.html#{g}', v['title'])])

    # signs
    groups = {}
    for x in D['signs']: groups.setdefault(x['group'], []).append(x)
    names = SIGNS; assert set(names) == set(groups), set(names) ^ set(groups)
    page('signs/index.html', 'Signs | KVITVARDE Maritime', f'<section class="tight"><div class="wrap"><h1>Signs</h1><p>{T["signs"]} signs and labels, each in English, Norwegian, both together, and without text. The frames and boards that carry them are under <a href="../{cat_url("signs-and-markings")}">{e(cat_title("signs-and-markings"))}</a>.</p><nav class="jump" aria-label="Kinds of sign">' + ''.join(f'<a href="#{g}">{n}</a>' for g, n in names.items()) + '</nav><label class="narrow">Filter the signs<input type="search" data-narrow placeholder="Text or code"></label><p class="none" hidden>No sign matches.</p>' + ''.join(f'<div class="group"><h2 class="line" id="{g}">{n} <span>{len(groups[g])}</span></h2><div class="signs">' + ''.join(f'<figure title="{e(bare(x["use"]))}"><img src="../assets/img/signs/{x["id"]}.webp" alt="" loading="lazy"><figcaption><b>{e(x["name"])}</b><span>{e(x["code"] or "")}</span></figcaption></figure>' for x in groups[g]) + '</div></div>' for g, n in names.items()) + '</div></section>', f'{T["signs"]} ship signs in English and Norwegian.')
    shots = [('radar', 'Radar', 'radar'), ('chart-day', 'Chart, day', 'chart'), ('chart-night', 'Chart, night', 'chart'), ('conning', 'Conning', 'conning'), ('dp', 'Dynamic positioning', 'dp'), ('engine', 'Engine', 'engine'), ('propulsion', 'Propulsion', 'propulsion'), ('energy', 'Energy', 'energy'), ('ballast', 'Ballast', 'ballast'), ('fire', 'Fire', 'fire'), ('alerts', 'Alerts', 'alerts'), ('wind-assist', 'Rotor sails', 'wind-assist')]
    S = {x['id']: x for x in D['programs']}
    fig = ''.join(f'<figure><a href="../assets/img/software/{f}.jpg"><img src="../assets/img/software/{f}.jpg" alt="{e(n)} screen" loading="lazy"></a><figcaption><strong>{e(n)}.</strong> {e(S.get(k, {}).get("summary", ""))}</figcaption></figure>' for f, n, k in shots if (R / f'assets/img/software/{f}.jpg').exists())
    page('software/index.html', 'Display software | KVITVARDE Maritime', f'''<section><div class="wrap"><h1>Display software</h1><p>{T["programs"]} programs for the screens on our equipment, drawn in one design system. Values shown are simulated.</p><h2 style="margin-top:2.5rem">Selected screens</h2><div class="shots">{fig}</div></div></section>
<section class="tint"><div class="wrap"><h2>All programs</h2>{table([(x["group"], x["name"], x["summary"]) for x in D["programs"]], ("Group", "Program", "What it shows"))}</div></section>''', 'Radar, chart, engine and other ship displays in the KVITVARDE design.')
    li = ''.join(f'<tr><td>{e(v["title"])}</td><td>{len(v["ids"])} products</td><td><a href="{k}.pdf">Download PDF</a></td></tr>' for k, v in SEL.items())
    sheets = ''.join(f'<tr><td>{p["code"]}</td><td>{e(p["name"])}</td><td><a href="datasheets/{i}.pdf">Download PDF</a></td></tr>' for i, p in F.items())
    page('catalogues/index.html', 'Catalogues and data sheets | KVITVARDE Maritime', f'''<section><div class="wrap"><h1>Catalogues and data sheets</h1><p style="margin:1.5rem 0"><a class="btn" href="kvitvarde-product-catalogue.pdf">Complete product catalogue (PDF)</a></p><h2>By range</h2><div class="scroll"><table>{li}</table></div><h2 style="margin-top:3rem">Data sheets</h2><div class="scroll"><table>{sheets}</table></div><p class="note">{NOTE} Catalogues follow library version {T["version"]}.</p></div></section>''', 'PDF catalogues and data sheets.')
    page('about/index.html', 'About and contact | KVITVARDE Maritime', f'''<section><div class="wrap cols"><div><h1>About KVITVARDE</h1><p style="margin-top:1.2rem">KVITVARDE means white cairn: stones stacked so that you find your way. We make ship equipment as 3D assets, for studios and training developers who need bridges, engine rooms and decks that hang together.</p><p>Every unit is our own design. We study what equipment of its kind has to do, and draw our own version of it. No real products, names or logos are copied.</p><h2 style="margin-top:2.5rem">Design language</h2><p>Equipment for new ships has a dark body with one white cap along the top. The heritage lines cover older ships. <a href="../lines/index.html">See the design lines</a></p></div>
<div><h2>Using the assets</h2>{table([("Formats", "glTF binary (.glb) and Blender 5.2 (.blend)"), ("Units", "Metres in files, millimetres in documentation"), ("Screens", "Named screen surfaces, with software to draw on them"), ("Data", "One data.json per model: controls, lamps, screens, name plates"), ("Signs", f"{T['signs']} signs and labels in Norwegian and English")])}<h2 style="margin-top:2.5rem">Buy the models</h2><p>Some of the models are for sale on <a href="{STORE}">our CGTrader profile</a>. The range there is still being filled.</p><h2 style="margin-top:2.5rem">Contact</h2><p>For access, licensing or a unit you cannot find, contact us through <a href="{STORE}">our CGTrader profile</a>.</p><h2 style="margin-top:2.5rem">Visitor statistics</h2><p>We count page views, downloads and clicks on the store links with PostHog, hosted in the EU. No cookies are set and nothing is stored in your browser. Visitors are counted with an anonymous code that changes every day.</p><h2 style="margin-top:2.5rem">What we do not supply</h2><p>{DISCLAIMER}</p></div></div></section>''', 'About KVITVARDE and how to reach us.')
    page('404.html', 'Page not found | KVITVARDE Maritime', f'<section><div class="wrap"><h1>Page not found</h1><p><a href="/">Go to the front page</a></p></div></section>', 'Page not found')
    x = (R / '404.html').read_text(); x = re.sub(r'(href|src)="(?!https?:|/|#)', r'\1="/', x); (R / '404.html').write_text(x)
    (R / 'assets/favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" color="#0B7566">' + (R / 'assets/cairn.svg').read_text().split('>', 1)[1])

def sheet(title, body, code=''):
    return f'<div class="page"><div class="bar">{logo("")}<span>{e(title)}</span></div>{body}<div class="foot"><span>Digital 3D models for games and simulation, not physical or type-approved equipment. {NOTE}</span><span>{code}</span></div></div>'
def datasheet(p):
    src = f'../assets/img/products/{p["id"]}.jpg'
    tech = f'<h3>Technical data</h3>{table(p["technical"])}' if p['technical'] else ''
    conn = f'<h3>Connection points</h3>{table([r[:2] + r[-1:] for r in p["connections"]], ("Node", "What", "Diameter"))}' if p['connections'] and len(p['technical']) < 10 else ''
    one = sheet(SEL[RANGE[p['id']]]['title'], f'<h2>{e(p["name"])}</h2><img class="photo" src="{src}"><p>{linked(p["intro"], None)}</p><div class="two"><div><h3>General</h3>{table(general(p))}<h3>Files</h3>{table([r[:2] for r in p["files"]])}</div><div>{tech}{conn}</div></div>', p['code'])
    var = f'<h3>Variants</h3>{table(p["variants"], ("Model", "Choose it when"))}' if p['variants'] else ''
    ctr = f'<h3>Controls</h3>{table(p["control_groups"], ("Type", "Number", "Names"))}' if p['control_groups'] else ''
    where = f'<h3>Where to put it</h3>{paras(p["where"])}' if p['where'] else ''
    two = sheet(SEL[RANGE[p['id']]]['title'], f'<h2>{e(p["name"])}: use and installation</h2><h3>When to use it</h3>{paras(p["when"])}{where}{var}{ctr}', p['code'])
    return one + two
def cover(title, lead, img):
    return f'<div class="page cover"><div class="in">{logo("")}<h1>{e(title)}</h1><p>{e(lead)}</p></div><img class="scene" src="../assets/img/scenes/{img}.jpg"><div class="fine">{DISCLAIMER} Library version {T["version"]}, December 2026.{(" " + CREDIT) if img in ("hero", "bridge") else ""}</div></div>'
def pdfs():
    from playwright.sync_api import sync_playwright
    tmp = R / '_print'; tmp.mkdir(exist_ok=True); (R / 'catalogues/datasheets').mkdir(parents=True, exist_ok=True)
    jobs = {}
    for k, v in SEL.items(): jobs[f'catalogues/{k}.pdf'] = cover(v['title'], v['lead'], k) + ''.join(datasheet(P[i]) for i in v['ids'])
    jobs['catalogues/kvitvarde-product-catalogue.pdf'] = cover('Product catalogue', f'Featured equipment from a library of {T["models"]:,} 3D models.', 'hero') + ''.join(datasheet(p) for p in F.values())
    for i, p in F.items(): jobs[f'catalogues/datasheets/{i}.pdf'] = datasheet(p)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s, *a): pass
    h = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=R)); threading.Thread(target=h.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=__import__('os').environ.get('CHROME')); g = b.new_page(viewport=dict(width=794, height=1123))
        for out, body in jobs.items():
            name = re.sub(r'\W', '-', out) + '.html'   # a name of its own: the browser may keep an earlier page with the same address
            (tmp / name).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>KVITVARDE</title><link rel="stylesheet" href="../assets/print.css"></head><body>{body}</body></html>')
            g.goto(f'http://127.0.0.1:{h.server_port}/_print/{name}', wait_until='networkidle'); g.emulate_media(media='print')
            over = g.evaluate('''[...document.querySelectorAll('.page:not(.cover)')].map(p=>{const f=p.querySelector('.foot').getBoundingClientRect().top;const m=Math.max(...[...p.children].filter(c=>!c.matches('.foot')).map(c=>c.getBoundingClientRect().bottom));return [p.querySelector('h2').textContent,Math.round(m-f)]}).filter(x=>x[1]>0)''')
            if over and 'datasheets' in out: print('OVERFLOW', over)
            g.pdf(path=str(R / out), print_background=True, prefer_css_page_size=True); (tmp / name).unlink()
        b.close()
    tmp.rmdir(); print(len(jobs), 'PDF files')
site()
(R / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>https://kvitvarde-maritime.vercel.app/{re.sub("index.html$", "", p)}</loc></url>' for p in PAGES if p != '404.html') + '</urlset>')
for d in ('products', 'lines', 'rooms', 'signs'):   # pages of products that are gone
    for f in (R / d).rglob('*.html'):
        if str(f.relative_to(R)) not in PAGES: f.unlink(); print('removed', f.relative_to(R))
if '--no-pdf' not in sys.argv: pdfs()
print('site built')
