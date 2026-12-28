"""Builds the whole site and the PDF files from data/. python3 tools/build.py [--no-pdf]"""
import functools, html, http.server, json, re, sys, threading
from pathlib import Path
R = Path(__file__).resolve().parents[1]
D = json.load(open(R / 'data/library.json')); SEL = json.load(open(R / 'data/selection.json'))
P, T = D['products'], D['totals']; REPO = 'https://github.com/NilsenTommy/kvitvarde-maritime'
STORE = 'https://www.cgtrader.com/designers/kvitvarde'
e = lambda s: html.escape(str(s))
CAIRN = (R / 'assets/cairn.svg').read_text().replace('<svg ', '<svg aria-hidden="true" ')
DISCLAIMER = 'KVITVARDE is a fictional manufacturer. We supply digital 3D models for games and simulation, not physical or type-approved equipment. Nothing here is to be used to design, buy or operate real equipment on a ship.'
CREDIT = 'Pictures from a ship simulator with KVITVARDE equipment installed. Map data © Kartverket (CC BY 4.0), with data from NGU, Kystverket and Fiskeridirektoratet (NLOD).'
NOTE = 'Sizes, ratings and weights are rounded typical values for simulation, not taken from a manufacturer\'s data sheet.'
def size(p): return ' × '.join(f'{round(x):,}' for x in p['size']) + ' mm'
def logo(root): return f'<a class="logo" href="{root}index.html">{CAIRN}<span>KVITVARDE <small>Maritime</small></span></a>'
def page(path, title, body, desc):
    root = '../' * path.count('/')
    nav = ''.join(f'<a href="{root}{u}"{" aria-current=\"page\"" if path.startswith(u.split("/")[0]) else ""}>{n}</a>' for u, n in (('products/index.html', 'Products'), ('software/index.html', 'Display software'), ('catalogues/index.html', 'Catalogues'), ('about/index.html', 'About and contact')))
    f = R / path; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="icon" href="{root}assets/favicon.svg"><link rel="stylesheet" href="{root}assets/site.css"><script defer src="{root}assets/analytics.js"></script></head><body>
<header class="top"><div class="wrap">{logo(root)}<nav aria-label="Main">{nav}<a href="{STORE}">Buy on CGTrader</a></nav></div></header><main>{body}</main>
<footer><div class="wrap"><div><p>{DISCLAIMER}</p><p>© 2026 KVITVARDE. All rights reserved.</p></div><div><p><a href="{STORE}">Buy models on CGTrader</a></p><p><a href="{REPO}/issues/new">Send an enquiry</a></p><p><a href="{root}catalogues/index.html">Download the catalogues</a></p></div></div></footer></body></html>''')
def cap(): return '<svg class="cap" style="background:#F3F6F5" viewBox="0 0 1440 56" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0H1440V44H1010C970 44 960 14 920 14H0Z" fill="#11191B"/><path d="M0 14H920C960 14 970 44 1010 44H1440V56H1010C964 56 954 26 914 26H0Z" fill="#fff"/></svg>'
def card(p, root): return f'<a class="item" data-range="{p["range"]}" href="{root}products/{p["id"]}.html"><img src="{root}assets/img/products/{p["id"]}.jpg" alt="{e(p["name"])}" loading="lazy" width="1440" height="1080"><b>{e(p["name"])}</b><span>{p["code"]}, {size(p)}</span></a>'
def table(rows, head=None):
    h = '<tr>' + ''.join(f'<th>{e(x)}</th>' for x in head) + '</tr>' if head else ''
    return f'<div class="scroll"><table>{h}' + ''.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in r) + '</tr>' for r in rows) + '</table></div>'
def paras(x): return ''.join(f'<p>{e(t)}</p>' for t in x)
def general(p): return [('Product number', p['code']), ('Size, width × height × depth', size(p)), ('Moving controls and parts', p['controls']), ('Screens', p['screens']), ('Distance model', f'{p["triangles_far"]:,} triangles, from {p["far_from"]} m')]

def site():
    ranges = ''
    for k, v in SEL.items():
        li = ''.join(f'<li><a href="products/{i}.html"><span>{e(P[i]["name"])}</span><span>{P[i]["code"]}</span></a></li>' for i in v['ids'])
        ranges += f'<div class="range" id="{k}"><figure><img src="assets/img/scenes/{k}.jpg" alt="{e(v["title"])}: KVITVARDE equipment arranged together" loading="lazy"></figure><div><h3>{e(v["title"])}</h3><p>{e(v["lead"])}</p><ul>{li}</ul><a href="catalogues/{k}.pdf">Catalogue (PDF)</a></div></div>'
    onboard = ''.join(f'<figure><a href="assets/img/{f}.jpg"><img src="assets/img/{f}.jpg" alt="{t}" loading="lazy" width="2134" height="1200"></a><figcaption>{t}</figcaption></figure>' for f, t in (('scenes/bridge', 'Daytime, from behind the two operator seats'), ('game/bridge-evening', 'Low evening sun on the same desks'), ('game/bridge-twilight', 'Winter twilight with the wheelhouse lights off')))
    page('index.html', 'KVITVARDE Maritime: 3D ship equipment for games and simulators', f'''
<div class="hero"><div class="wrap"><h1>Ship equipment for<br>simulators and games</h1><p>A marine equipment range delivered as 3D models: {T["models"]:,} units from bridge desks to main engines and rotor sails, with working controls, connection points and documentation.</p><div class="actions"><a class="btn alt" href="products/index.html">See the products</a><a class="btn" href="catalogues/index.html">Download catalogues</a><a class="btn" href="{STORE}">Buy on CGTrader</a></div></div></div>
<div class="heroimg"><img src="assets/img/scenes/hero.jpg" alt="KVITVARDE bridge on a coastal cargo ship under way near land, with radar, conning and chart on the displays" width="2134" height="1200"><p class="credit wrap">{CREDIT}</p></div>{cap()}
<section><div class="wrap"><h2>On board, day and night</h2><p>The same bridge from morning to dusk. The displays run live software.</p><div class="onboard">{onboard}</div><p class="note">{CREDIT}</p></div></section>
<section><div class="wrap"><h2>Product ranges</h2><p>A selection from {T["categories"]} categories. Everything shares one design language, so a ship fitted with our equipment looks like one delivery.</p>{ranges}</div></section>
<section class="tint"><div class="wrap"><h2>What comes with a unit</h2><div class="facts">
<div><h3>Three levels of detail</h3><p>A room model, a close-up model with every part loose, and a one-material model for the distance, all in glTF. A Blender source file with textures.</p></div>
<div><h3>Controls that move</h3><p>{T["controls"]:,} buttons, levers, doors and valves across the library, with positions, movement and end stops as data.</p></div>
<div><h3>Parts that fit</h3><p>Named connection points join engine to gear and shaft, conveyor to conveyor, and grab to hook.</p></div>
<div><h3>Documentation per unit</h3><p>What it is, when to use it, where to put it, variants, size and technical data.</p></div></div></div></section>
<section><div class="wrap"><h2>Display software in the same design</h2><p>{T["programs"]} programs for radar, chart, engine, ballast, alarms and more, with day, dusk and night palettes.</p><p><a href="software/index.html">See the screens</a></p><p><a href="software/index.html"><img src="assets/img/game/bridge-displays.jpg" alt="Radar, conning and chart displays on the bridge desk" loading="lazy" width="1500" height="750"></a></p></div></section>''', 'KVITVARDE supplies 3D models of ship equipment for games and simulators.')
    f = '<button type="button" data-f="all" aria-pressed="true">All ranges</button>' + ''.join(f'<button type="button" data-f="{k}" aria-pressed="false">{e(v["title"])}</button>' for k, v in SEL.items())
    cats = table([(c['title'], c['count'], c['description']) for c in D['categories']], ('Category', 'Models', 'Contents'))
    page('products/index.html', 'Products | KVITVARDE Maritime', f'''<section><div class="wrap"><h1>Products</h1><p>{len(P)} featured units. The full library holds {T["models"]:,} models.</p><div class="filters" role="group" aria-label="Filter by range">{f}</div><div class="grid">{''.join(card(p, '../') for p in P.values())}</div></div></section>
<section class="tint"><div class="wrap"><h2>All categories in the library</h2>{cats}</div></section>
<script>const B=[...document.querySelectorAll('.filters button')],go=k=>{{if(!B.some(b=>b.dataset.f===k))k='all';B.forEach(b=>b.setAttribute('aria-pressed',b.dataset.f===k));document.querySelectorAll('.item').forEach(i=>i.hidden=k!=='all'&&i.dataset.range!==k)}};B.forEach(b=>b.onclick=()=>{{history.replaceState(0,'','#'+b.dataset.f);go(b.dataset.f)}});go(location.hash.slice(1))</script>''', 'Featured KVITVARDE products with pictures and data sheets.')
    for i, p in P.items():
        v = SEL[p['range']]; blocks = []
        if p['technical']: blocks.append(f'<div><h2>Technical data</h2>{table(p["technical"])}<p class="note">{NOTE}</p></div>')
        blocks.append(f'<div><h2>When to use it</h2>{paras(p["when"])}</div>')
        if p['where']: blocks.append(f'<div><h2>Where to put it</h2>{paras(p["where"])}</div>')
        if p['variants']: blocks.append(f'<div><h2>Variants</h2>{table(p["variants"], ("Model", "Choose it when"))}</div>')
        if p['connections']: blocks.append(f'<div><h2>Connection points</h2>{table([r[:3] + r[-1:] for r in p["connections"]], ("Node", "What", "Type", "Diameter"))}</div>')
        if p['control_groups']: blocks.append(f'<div><h2>Controls</h2>{table(p["control_groups"], ("Type", "Number", "Names"))}</div>')
        blocks.append(f'<div><h2>Delivered files</h2>{table(p["files"], ("File", "Size", "For"))}</div>')
        more = ''.join(card(P[j], '../') for j in v['ids'] if j != i)
        page(f'products/{i}.html', f'{p["name"]} | KVITVARDE Maritime', f'''<section><div class="wrap"><p><a href="index.html#{p["range"]}">{e(v["title"])}</a></p><h1>{e(p["name"])}</h1><div class="pd" style="margin-top:1.8rem"><img src="../assets/img/products/{i}.jpg" alt="{e(p["name"])}" width="1440" height="1080"><div><p>{e(p["intro"])}</p><p><strong>{e(p["this"])}</strong></p>{'<p class="note">Shown with three 24 inch displays, which are separate units.</p>' if i == 'console-main' else ''}<p style="margin:1.2rem 0"><a class="btn" href="../catalogues/datasheets/{i}.pdf">Data sheet (PDF)</a><a class="btn alt" style="border:1px solid #B3BFBF" href="{REPO}/issues/new?title=Enquiry:+{p["code"]}">Enquire</a></p>{table(general(p))}</div></div></div></section>
<section class="tint"><div class="wrap cols">{''.join(blocks)}</div></section>''' + (f'<section><div class="wrap"><h2>Also in this range</h2><div class="grid">{more}</div></div></section>' if more else ''), p['summary'])
    shots = [('radar', 'Radar', 'radar'), ('chart-day', 'Chart, day', 'chart'), ('chart-night', 'Chart, night', 'chart'), ('conning', 'Conning', 'conning'), ('dp', 'Dynamic positioning', 'dp'), ('engine', 'Engine', 'engine'), ('propulsion', 'Propulsion', 'propulsion'), ('energy', 'Energy', 'energy'), ('ballast', 'Ballast', 'ballast'), ('fire', 'Fire', 'fire'), ('alerts', 'Alerts', 'alerts'), ('wind-assist', 'Rotor sails', 'wind-assist')]
    S = {x['id']: x for x in D['programs']}
    fig = ''.join(f'<figure><a href="../assets/img/software/{f}.jpg"><img src="../assets/img/software/{f}.jpg" alt="{e(n)} screen" loading="lazy"></a><figcaption><strong>{e(n)}.</strong> {e(S.get(k, {}).get("summary", ""))}</figcaption></figure>' for f, n, k in shots if (R / f'assets/img/software/{f}.jpg').exists())
    page('software/index.html', 'Display software | KVITVARDE Maritime', f'''<section><div class="wrap"><h1>Display software</h1><p>{T["programs"]} programs for the screens on our equipment, drawn in one design system. Values shown are simulated.</p><h2 style="margin-top:2.5rem">Selected screens</h2><div class="shots">{fig}</div></div></section>
<section class="tint"><div class="wrap"><h2>All programs</h2>{table([(x["group"], x["name"], x["summary"]) for x in D["programs"]], ("Group", "Program", "What it shows"))}</div></section>''', 'Radar, chart, engine and other ship displays in the KVITVARDE design.')
    li = ''.join(f'<tr><td>{e(v["title"])}</td><td>{len(v["ids"])} products</td><td><a href="{k}.pdf">Download PDF</a></td></tr>' for k, v in SEL.items())
    sheets = ''.join(f'<tr><td>{p["code"]}</td><td>{e(p["name"])}</td><td><a href="datasheets/{i}.pdf">Download PDF</a></td></tr>' for i, p in P.items())
    page('catalogues/index.html', 'Catalogues and data sheets | KVITVARDE Maritime', f'''<section><div class="wrap"><h1>Catalogues and data sheets</h1><p style="margin:1.5rem 0"><a class="btn" href="kvitvarde-product-catalogue.pdf">Complete product catalogue (PDF)</a></p><h2>By range</h2><div class="scroll"><table>{li}</table></div><h2 style="margin-top:3rem">Data sheets</h2><div class="scroll"><table>{sheets}</table></div><p class="note">{NOTE} Catalogues follow library version {T["version"]}.</p></div></section>''', 'PDF catalogues and data sheets.')
    page('about/index.html', 'About and contact | KVITVARDE Maritime', f'''<section><div class="wrap cols"><div><h1>About KVITVARDE</h1><p style="margin-top:1.2rem">KVITVARDE means white cairn: stones stacked so that you find your way. We make ship equipment as 3D assets, for studios and training developers who need bridges, engine rooms and decks that hang together.</p><p>Every unit is our own design. We study what equipment of its kind has to do, and draw our own version of it. No real products, names or logos are copied.</p><h2 style="margin-top:2.5rem">Design language</h2><p>A dark body with one white cap along the top and soft curves down to lower sections on every desk. Blue drives, red marks what you take hold of, yellow what needs care.</p></div>
<div><h2>Using the assets</h2>{table([("Formats", "glTF binary (.glb) and Blender 5.2 (.blend)"), ("Units", "Metres in files, millimetres in documentation"), ("Screens", "Named screen surfaces, with software to draw on them"), ("Data", "One data.json per model: controls, lamps, screens, name plates"), ("Signs", f"{T['signs']} signs and labels in Norwegian and English")])}<h2 style="margin-top:2.5rem">Buy the models</h2><p>Selected models are for sale on <a href="{STORE}">our CGTrader profile</a>. The range there is still being filled.</p><h2 style="margin-top:2.5rem">Contact</h2><p>For access, licensing or a unit you cannot find, <a href="{REPO}/issues/new">open an enquiry</a>. Enquiries are public, so leave out anything confidential.</p><h2 style="margin-top:2.5rem">Visitor statistics</h2><p>We count page views, downloads and clicks on the store and enquiry links with PostHog, hosted in the EU. No cookies are set and nothing is stored in your browser. Visitors are counted with an anonymous code that changes every day.</p><h2 style="margin-top:2.5rem">What we do not supply</h2><p>{DISCLAIMER}</p></div></div></section>''', 'About KVITVARDE and how to reach us.')
    page('404.html', 'Page not found | KVITVARDE Maritime', f'<section><div class="wrap"><h1>Page not found</h1><p><a href="/">Go to the front page</a></p></div></section>', 'Page not found')
    x = (R / '404.html').read_text(); x = re.sub(r'(href|src)="(?!https?:|/|#)', r'\1="/', x); (R / '404.html').write_text(x)
    (R / 'assets/favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" color="#0B7566">' + (R / 'assets/cairn.svg').read_text().split('>', 1)[1])

def sheet(title, body, code=''):
    return f'<div class="page"><div class="bar">{logo("")}<span>{e(title)}</span></div>{body}<div class="foot"><span>Digital 3D models for games and simulation, not physical or type-approved equipment. {NOTE}</span><span>{code}</span></div></div>'
def datasheet(p):
    src = f'../assets/img/products/{p["id"]}.jpg'
    tech = f'<h3>Technical data</h3>{table(p["technical"])}' if p['technical'] else ''
    conn = f'<h3>Connection points</h3>{table([r[:2] + r[-1:] for r in p["connections"]], ("Node", "What", "Diameter"))}' if p['connections'] and len(p['technical']) < 10 else ''
    one = sheet(SEL[p['range']]['title'], f'<h2>{e(p["name"])}</h2><img class="photo" src="{src}"><p>{e(p["intro"])}</p><div class="two"><div><h3>General</h3>{table(general(p))}<h3>Files</h3>{table([r[:2] for r in p["files"]])}</div><div>{tech}{conn}</div></div>', p['code'])
    var = f'<h3>Variants</h3>{table(p["variants"], ("Model", "Choose it when"))}' if p['variants'] else ''
    ctr = f'<h3>Controls</h3>{table(p["control_groups"], ("Type", "Number", "Names"))}' if p['control_groups'] else ''
    where = f'<h3>Where to put it</h3>{paras(p["where"])}' if p['where'] else ''
    two = sheet(SEL[p['range']]['title'], f'<h2>{e(p["name"])}: use and installation</h2><h3>When to use it</h3>{paras(p["when"])}{where}{var}{ctr}', p['code'])
    return one + two
def cover(title, lead, img):
    return f'<div class="page cover"><div class="in">{logo("")}<h1>{e(title)}</h1><p>{e(lead)}</p></div><img class="scene" src="../assets/img/scenes/{img}.jpg"><div class="fine">{DISCLAIMER} Library version {T["version"]}, December 2026.{(" " + CREDIT) if img in ("hero", "bridge") else ""}</div></div>'
def pdfs():
    from playwright.sync_api import sync_playwright
    tmp = R / '_print'; tmp.mkdir(exist_ok=True); (R / 'catalogues/datasheets').mkdir(parents=True, exist_ok=True)
    jobs = {}
    for k, v in SEL.items(): jobs[f'catalogues/{k}.pdf'] = cover(v['title'], v['lead'], k) + ''.join(datasheet(P[i]) for i in v['ids'])
    jobs['catalogues/kvitvarde-product-catalogue.pdf'] = cover('Product catalogue', f'Featured equipment from a library of {T["models"]:,} 3D models.', 'hero') + ''.join(datasheet(p) for p in P.values())
    for i, p in P.items(): jobs[f'catalogues/datasheets/{i}.pdf'] = datasheet(p)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s, *a): pass
    h = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=R)); threading.Thread(target=h.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        b = pw.chromium.launch(); g = b.new_page(viewport=dict(width=794, height=1123))
        for out, body in jobs.items():
            (tmp / 'x.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>KVITVARDE</title><link rel="stylesheet" href="../assets/print.css"></head><body>{body}</body></html>')
            g.goto(f'http://127.0.0.1:{h.server_port}/_print/x.html', wait_until='networkidle'); g.emulate_media(media='print')
            over = g.evaluate('''[...document.querySelectorAll('.page:not(.cover)')].map(p=>{const f=p.querySelector('.foot').getBoundingClientRect().top;const m=Math.max(...[...p.children].filter(c=>!c.matches('.foot')).map(c=>c.getBoundingClientRect().bottom));return [p.querySelector('h2').textContent,Math.round(m-f)]}).filter(x=>x[1]>0)''')
            if over and 'datasheets' in out: print('OVERFLOW', over)
            g.pdf(path=str(R / out), print_background=True, prefer_css_page_size=True)
        b.close()
    (tmp / 'x.html').unlink(); tmp.rmdir(); print(len(jobs), 'PDF files')
site()
if '--no-pdf' not in sys.argv: pdfs()
print('site built')
