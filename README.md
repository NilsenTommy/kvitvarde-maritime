# KVITVARDE Maritime

The website of KVITVARDE, a fictional marine equipment manufacturer that supplies 3D models for games and simulators.
It is not a supplier of physical or type-approved equipment.

Hosted on Vercel as a static site: every push to `main` is deployed. Visitor statistics go to PostHog (EU), without cookies
(`assets/analytics.js`, events carry `site = kvitvarde-maritime`).

## Contents

| Path | What |
|---|---|
| `index.html`, `products/`, `software/`, `catalogues/`, `about/` | The pages and PDF files, generated |
| `assets/` | Style, fonts (Barlow Semi Condensed, SIL OFL), pictures |
| `data/` | Which products are featured, and their facts copied from the model library |
| `tools/` | The scripts that make everything |

## Change the site

The model library is the private repository `NilsenTommy/kvitvarde`. Pages and PDF files are not edited by hand.

```bash
python3 tools/extract.py <library>                 # facts and scene pictures, after editing data/selection.json
python3 tools/render.py <library> assets/img/products <id> ...    # studio photos (needs bpy, as the library does)
# assets/img/scenes/{hero,bridge}.jpg and assets/img/game/ are screenshots from a ship simulator
python3 tools/build.py                             # pages and PDF files (needs playwright with Chromium)
```

Screen pictures for the renders are made first with the library's `software/tools/pictures.py`, into the folder named by
the `SCREENS` environment variable: one folder per model id, and one per layout for units shown mounted.

The 3D model files are not part of this repository.
