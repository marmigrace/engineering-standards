# Excalidraw renderer

Turns Mermaid or a hand-drawn scene into a styled Excalidraw drawing with light and dark SVGs. The rules for when and how to draw are in the [Excalidraw guide](../../docs/architecture/excalidraw.md).

## Set up

You need Node 20 or later, Python 3 and a Chromium or Chrome binary.

```sh
cd tools/excalidraw
npm ci
npm run build
export EXCALIDRAW_BROWSER_PATH=/path/to/chromium   # only if the CLI can't find a browser
```

`npm run build` bundles the Excalidraw library into `bundle.js`. It isn't committed.

## Use it

```sh
npx excalidraw mermaid flow.mmd --out ../../docs/diagrams/flow.excalidraw   # Mermaid to shapes
python3 restyle.py ../../docs/diagrams/flow.excalidraw --mermaid flow.mmd     # colour roles
node render.mjs --png ../../docs/diagrams/flow.excalidraw                      # light and dark SVGs, PNG previews
npx excalidraw check ../../docs/diagrams/flow.excalidraw                       # layout errors and warnings
```

| File | What it does |
| --- | --- |
| `restyle.py` | Applies the colour roles in `palette.json`: neutral, subject (blue class), verified (green class) and one human step at most (orange class, or a label such as "a person approves"), with plain boundaries. Rounds boxes and mutes arrows. Fails if a colour has no dark partner. |
| `render.mjs` | Draws `NAME-light.excalidraw.svg` and `NAME-dark.excalidraw.svg` with the official CLI and embeds the light scene in both, so either SVG reopens as an editable drawing. |
| `palette.json` | Background colours, the colour roles and the light to dark swap table. Change it to change the look of every drawing. |
| `entry.js`, `index.html` | The page `render.mjs` loads in a headless browser to build the embedded scene. |

Delete the PNG previews before you commit. Keep the `.excalidraw` file and both SVGs.
