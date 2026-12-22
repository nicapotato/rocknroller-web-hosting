# rocknroller.nicapotato.com

Static GitHub Pages site for Rock N Roller. Raw HTML/JS, no build step
(same pattern as the shaders repo). **No game payloads are committed here** —
the pages are a thin same-origin shell and the game bytes stream from S3.

## Routes

| Route | What |
| --- | --- |
| `/` | project description (landing) |
| `/about/` | **legacy redirect** → `/` |
| `/latest/` | play the newest published build (song-free; Add Folder) |
| `/latest/?demo=songs` | same build + curated demo PSARCs from S3 |
| `/latest/?demo=stems` | demos + 6-stem MP3 trees (large extra download) |
| `/0.1.35/` | play a specific version (via `404.html` path routing) |
| `/0.1.35/?demo=songs` | specific version + demo PSARCs |
| `/versions/` | version × platform table (web play + desktop zips) |
| `/features/` | technical feature breakdown (language, wasm, threading, …) |
| `/demucs-stems/` | Built-in Demucs (stems builds), standalone app, stem folder layout / mixer |
| `/keybinds/` | keyboard shortcuts (catalog + in-song) |
| `/configurations/` | what Settings / play options mean |
| `/changelog/` | library folder convention (Rocksmith root, `dlc/`, `stems/`) |
| `/manual/` | combined About + Features + Stems + Keybinds + Settings (print source) |
| `/rocknroller-manual.pdf` | downloadable offline manual (regenerate with `make pdf`) |
| `/play/?v=…` | **legacy redirect** → `/<ver>/` (preserves `?demo=`) |
| `/version/` | **legacy redirect** → `/versions/` |

`?demo=songs` or `?demo=stems` (case-insensitive) makes `player.js` fetch
`apps/released/rocknroller/demos/catalog.json` and the listed `*_p.psarc`
files. The curated demos stay PC archives; user libraries also accept
`*_m.psarc`. `?demo=stems` also downloads the 6-stem MP3 trees under
`demos/stems/{psarc_basename}/` into MEMFS at `/weblib/DemoStems/` (additive
stems root — coexists with any user-picked stems folders) before the PSARCs
are granted. Any other `?demo=` value fails loudly. Without the flag, no demo
network requests are made.

## How the player works

The document stays on this origin; `assets/player.js` pulls the build from
`s3://prod-nicapotato-public-software/apps/released/rocknroller/<ver>/web/`:

1. `coi-serviceworker.min.js` (committed here, must be same-origin) injects the
   COOP/COEP headers GitHub Pages cannot send — required for
   SharedArrayBuffer/pthreads. Isolation is applied only to player documents
   (`/latest/`, `/<semver>/`); content pages stay un-isolated so YouTube /
   itch.io iframes can load. First visit to Play reloads once.
2. `Module.locateFile` points `.wasm`/`.data` requests at S3. The bucket CORS
   allows GET from `https://rocknroller.nicapotato.com` (and
   `http://localhost:8098` / `http://127.0.0.1:8098` for `make serve`).
3. Worker scripts must be same-origin, so `RockNRoller.js` is fetched as a Blob
   and handed to `Module.mainScriptUrlOrBlob`; blob: URLs inherit this origin.

Publishing: the rocknroller CI (`publish-s3-web` job) writes the versioned
engine prefix, overwrites `latest/`, syncs curated demos to
`apps/released/rocknroller/demos/`, and merges the apps catalog with
`play_url` like `https://rocknroller.nicapotato.com/<ver>/`. This site picks
that up when pages here are deployed.

## Local dev

    make serve   # http://127.0.0.1:8098 (port is allow-listed in bucket CORS)
    make pdf     # rebuild /manual/ and print rocknroller-manual.pdf (Chrome headless)
    make diagrams  # render diagrams/*.mmd → assets/diagrams/*.svg

## Diagrams

Flow and sequence diagrams are Mermaid sources in `diagrams/`, rendered
ahead of time to SVG in `assets/diagrams/` (committed; the site has no
build step and loads no Mermaid script). `make diagrams` runs a pinned
`@mermaid-js/mermaid-cli` through `npx` with your local Chrome, then fixes
each SVG's width and height so it shows at natural size. Colours and fonts
live in `diagrams/mermaid.config.json`. Re-run it after editing a `.mmd`,
then `make pdf`.

The byte maps, fret spacing, frustum, layer stack, pitch wave, time
stretch, clock graph and long-song window in `assets/diagrams/` are
hand-written SVG (no `.mmd` source); edit them directly. Pages include
either kind as
`<figure class="hw-fig hw-fig--diagram"><img src="/assets/diagrams/…svg">`.
`web-boot` and `web-library` stay in the diagram folder but are no longer
shown on the Features page.

## Fonts

- Headings / nav / table headers: **m6x11** by Daniel Linssen
  (`assets/fonts/m6x11.ttf`, self-hosted so the PDF print embeds it).
- Logo title + buttons: **Press Start 2P** (Google Fonts).

## DNS

`CNAME` file targets `rocknroller.nicapotato.com`; the DNS record is a CNAME
from `rocknroller` → `nicapotato.github.io` at the registrar.
