# KVITVARDE Maritime

The website of KVITVARDE, a fictional marine equipment manufacturer that supplies 3D models for games and simulators.
It is not a supplier of physical or type-approved equipment.

Hosted on Vercel as a static site: every push to `main` is deployed. Visitor statistics go to PostHog (EU), without cookies
(`assets/analytics.js`, events carry `site = kvitvarde-maritime`).

## Contents

| Path | What |
|---|---|
| `index.html`, `products/`, `lines/`, `rooms/`, `signs/`, `software/`, `catalogues/`, `about/`, `sitemap.xml` | The pages and PDF files, generated |
| `assets/` | Style, fonts (Barlow Semi Condensed, SIL OFL), pictures |
| `data/library.json` | Facts about every product, room, sign and program, copied from the model library |
| `data/structure.json` | How the library is arranged: departments, design lines, kinds of room, and their pictures |
| `data/selection.json` | The products with a studio photo, a data sheet and a place in the PDF catalogues |
| `tools/` | The scripts that make everything |

## How the library is arranged

- **Part of the ship.** `products/<department>/index.html` lists categories, `products/<department>/<category>.html` lists products. Each category of the library is in one department.
- **Design line.** `lines/<line>.html`. The line follows from the category: `category_lines` in `data/structure.json`; the rest is Kvitvarde Today.
- **Rooms and decks.** `rooms/<layout>.html` shows an arrangement and links to everything in it.
- **Search.** `products/index.html?q=&line=&dept=` searches `assets/catalogue.json` in the browser (`assets/site.js`).

Product pages keep the address `products/<model id>.html`.

## Change the site

The model library is the private repository `NilsenTommy/kvitvarde`. Pages and PDF files are not edited by hand.

```bash
python3 tools/extract.py <library>                 # facts and pictures of the whole library
python3 tools/render.py <library> assets/img/products <id> ...    # studio photos (needs bpy, as the library does)
# assets/img/scenes/{hero,bridge}.jpg and assets/img/game/ are screenshots from a ship simulator
python3 tools/build.py                             # pages and PDF files (needs playwright with Chromium)
```

When the library has grown, run `extract.py` and `build.py`. The build stops when a new category or layout has no place in
`data/structure.json`. Set `CHROME` to a browser if playwright has none of its own.

Screen pictures for the renders are made first with the library's `software/tools/pictures.py`, into the folder named by
the `SCREENS` environment variable: one folder per model id, and one per layout for units shown mounted.

The 3D model files are not part of this repository.
