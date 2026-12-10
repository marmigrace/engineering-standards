---
name: draw-diagram
description: Use when asked to draw, redraw or fix a diagram, such as "add a diagram to the README", "our drawings are ugly" or "convert this Mermaid". Picks the tool (Excalidraw for explanatory drawings, draw.io for official architecture), draws or converts it, then exports light and dark versions and embeds them. Not for editing an existing draw.io file's content beyond what was asked.
---

# Draw a diagram

Draw one diagram that a reader understands at a glance, in the tool the standard names for its job. Leave an editable source beside the image. The rules are in [diagrams and drawings](https://marmigrace.github.io/engineering-standards/architecture/diagrams-and-drawings/), the [Excalidraw guide](https://marmigrace.github.io/engineering-standards/architecture/excalidraw/) and the [draw.io guide](https://marmigrace.github.io/engineering-standards/architecture/drawio/).

## Use when

- Someone asks for a new diagram, or to redraw, tidy or convert one.
- A Markdown file holds a Mermaid block and the diagram check flags it.

## Do not use when

- The drawing is a `.drawio` or `.drawio.svg` file. Never convert it to Excalidraw. Edit it in draw.io only if asked.
- The job is a slide, a banner or a brand asset. Those follow the brand kit.

## Inputs

- What the diagram must explain and who reads it.
- The existing diagram or Mermaid source, if there is one.
- The repository's `docs/diagrams/` folder and its README.

## Procedure

1. Pick the tool. Official artifacts (reference architectures, architecture views, threat model data flows, standards) go in draw.io as an editable `.drawio.svg` saved with "Include a copy of my diagram". README and explanatory drawings (flows, how it works, lifecycles, timelines) go in Excalidraw. Mermaid is retired, so don't write new Mermaid.
2. For Excalidraw, set up the renderer once: `cd tools/excalidraw && npm ci && npm run build` (copy `tools/excalidraw` from engineering-standards if the repository lacks it).
3. Convert or draw. From Mermaid: `npx excalidraw mermaid x.mmd --out docs/diagrams/NAME.excalidraw`. From scratch: write a skeleton scene, or draw in excalidraw.com or the VS Code extension and save the `.excalidraw` file.
4. Restyle: `python3 restyle.py docs/diagrams/NAME.excalidraw [--mermaid x.mmd]`. At most one warm box, for the one step a person does.
5. Export: `node render.mjs --png docs/diagrams/NAME.excalidraw`. Look at both PNGs.
6. Check: `npx excalidraw check docs/diagrams/NAME.excalidraw`. Fix every error. Fix warnings where the layout allows.
7. Embed with a `<picture>` block: the dark SVG as a `<source media="(prefers-color-scheme: dark)">` and the light SVG as the `<img>`, with alt text that says what the diagram shows in reading order.
8. Delete the PNGs and any `.mmd` file. Run the repository's check command.

## Read an `.excalidraw` file

It's JSON. `elements` holds the shapes. A label is a `text` element whose `containerId` names its box. An arrow's `startBinding.elementId` and `endBinding.elementId` name the boxes it joins. To read the flow, list the boxes by label and follow the arrows. An `.excalidraw.svg` carries the same scene, compressed, between `payload-start` and `payload-end` in its `<metadata>`.

## Output

- `docs/diagrams/NAME.excalidraw`, `NAME-light.excalidraw.svg` and `NAME-dark.excalidraw.svg`, or one `NAME.drawio.svg`.
- The Markdown file with the `<picture>` block or image in place of the old diagram.

## Checks and stop conditions

- `scripts/check_diagrams.py` passes: no Mermaid block without a `<!-- mermaid-allowed: reason -->` marker, each SVG has its partner and source, each SVG embeds its scene, `.drawio` files are uncompressed.
- Every box and arrow from the source is still there. Compare labels one by one.
- Stop and ask if the diagram is an official artifact and only Mermaid exists: redrawing it in draw.io is a design job, not a conversion.

## Links

Excalidraw: [excalidraw.com](https://excalidraw.com), [repo](https://github.com/excalidraw/excalidraw), [docs](https://docs.excalidraw.com), [libraries](https://libraries.excalidraw.com) and [their repo](https://github.com/excalidraw/excalidraw-libraries), VS Code `pomdtr.excalidraw-editor`, [CLI](https://github.com/excalidraw/cli), [Mermaid to Excalidraw](https://plus.excalidraw.com/docs/mermaid-to-excalidraw) and [its repo](https://github.com/excalidraw/mermaid-to-excalidraw), [MCP server](https://github.com/excalidraw/excalidraw-mcp), [brute export CLI](https://github.com/realazthat/excalidraw-brute-export-cli), [diagram generator skill](https://github.com/github/awesome-copilot/tree/main/skills/excalidraw-diagram-generator).

draw.io: [app.diagrams.net](https://app.diagrams.net), [drawio.com](https://www.drawio.com), [repo](https://github.com/jgraph/drawio), [docs](https://www.drawio.com/doc/), VS Code `hediet.vscode-drawio`, [export action](https://github.com/rlespinasse/drawio-export-action).
