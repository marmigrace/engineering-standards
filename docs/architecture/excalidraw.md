# Excalidraw diagrams

[Excalidraw](https://excalidraw.com) is a free, open-source whiteboard with a hand-drawn look. It is the default tool for diagrams that explain: README figures, how-it-works flows, operating models, timelines and anything a reader should understand at a glance. Read [diagrams and drawings](diagrams-and-drawings.md) first. It sets the views, notation and review checklist that this page applies.

Official architecture artifacts, such as reference architectures, deployment and network views, standards and threat models, are drawn in [draw.io](drawio.md) instead.

## Reference links

These are the links people and agents use to work with Excalidraw. Keep them here so nobody has to search for them.

| What | Link | Use it for |
| --- | --- | --- |
| Web app | [excalidraw.com](https://excalidraw.com) | Draw or edit a diagram in the browser. Open a `.excalidraw` or `.excalidraw.svg` file with **Open** |
| Source code | [excalidraw/excalidraw](https://github.com/excalidraw/excalidraw) | The editor, the npm packages and the developer docs (in `dev-docs/`) |
| Documentation | [docs.excalidraw.com](https://docs.excalidraw.com) | The JSON format, the export utilities and the element skeleton API |
| Shape and icon libraries | [libraries.excalidraw.com](https://libraries.excalidraw.com), with its source in [excalidraw/excalidraw-libraries](https://github.com/excalidraw/excalidraw-libraries) | Community libraries, including AWS, Azure, Kubernetes and architecture shapes |
| Excalidraw CLI | [excalidraw/cli](https://github.com/excalidraw/cli) (`@excalidraw/cli`, [docs](https://plus.excalidraw.com/docs/cli)) | Rendering to PNG or SVG, converting Mermaid, laying out diagrams from JSON and checking layout, locally with no account |
| Mermaid to Excalidraw | [excalidraw/mermaid-to-excalidraw](https://github.com/excalidraw/mermaid-to-excalidraw) and [its guide](https://plus.excalidraw.com/docs/mermaid-to-excalidraw) | The library behind the conversion, for use in your own code |
| MCP server | [excalidraw/excalidraw-mcp](https://github.com/excalidraw/excalidraw-mcp) | Letting an assistant draw and edit diagrams through the Model Context Protocol |
| Agent skill | [excalidraw-diagram-generator](https://github.com/github/awesome-copilot/tree/main/skills/excalidraw-diagram-generator) in GitHub Awesome Copilot | An example skill that writes `.excalidraw` JSON from a description |
| VS Code extension | [Excalidraw (`pomdtr.excalidraw-editor`)](https://marketplace.visualstudio.com/items?itemName=pomdtr.excalidraw-editor) | Creating and editing `.excalidraw`, `.excalidraw.svg` and `.excalidraw.png` files inside VS Code |
| Pipeline export | [excalidraw-brute-export-cli](https://github.com/realazthat/excalidraw-brute-export-cli) | An older community exporter that drives a headless browser against excalidraw.com or a copy you host |
| House renderer | [`tools/excalidraw/`](https://github.com/marmigrace/engineering-standards/tree/main/tools/excalidraw) in this repository | Restyling a scene into the house look and exporting light and dark SVGs with the scene embedded |

## When to use it

- A README figure or a how-it-works diagram that sits next to the text.
- Flows, loops, operating models, timelines, state changes and simple sequences.
- Sketches for a decision record or a design discussion.

Use [draw.io](drawio.md) instead when the figure is an official architecture artifact, when layout inside boundaries carries meaning or when it needs official vendor icons. Mermaid is no longer used for new diagrams. The [Mermaid page](mermaid.md) stays for reading and converting old ones.

## Files

| File | What it is | Use it for |
| --- | --- | --- |
| `name.excalidraw` | Plain JSON, the editable source | The source of truth in the repository. Reviewers and agents can read the diff |
| `name-light.excalidraw.svg` and `name-dark.excalidraw.svg` | SVG images with the scene embedded, so they reopen as drawings | The README or docs page, one for each colour mode |
| `name.excalidraw.png` | A PNG with the scene embedded | Destinations that don't show SVG |

- Commit the `.excalidraw` source beside its exports, in `docs/diagrams/` or next to the document that uses it. Give every export the same base name as its source.
- Turn on **Embed scene** when you export, and keep `.excalidraw` in the file name. The web app and the VS Code extension then recognise the image as an editable drawing.
- Name files in lower case with hyphens, after the view and subject, such as `flow-order-checkout.excalidraw`.

## Embed it in a README

GitHub picks the image that matches the reader's colour mode:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/architecture-dark.excalidraw.svg">
  <img alt="System architecture: requests flow from the web app through the API to the database" src="./docs/diagrams/architecture-light.excalidraw.svg">
</picture>
```

Write the alt text as one sentence that says what the figure shows. Put a sentence of context above the figure as well.

## Draw

1. **Plan.** Write down the reader, question, view and source of truth (see [before you draw](diagrams-and-drawings.md#before-you-draw)).
2. **Style.** Keep the hand-drawn look tidy: the hand-drawn font (Excalifont) for labels, the code font for commands and paths, sloppiness on **Artist** (`roughness: 1`), **Solid** fill, rounded corners and stroke width 2. Line boxes up on the grid and keep gaps even.
3. **Colour.** Use the roles in [colour and type](diagrams-and-drawings.md#colour-and-type). Most boxes are neutral, the subject takes the accent, green marks only verified results and at most one box shows the step where a person approves. Every coloured meaning also has words.
4. **Arrows.** Bind each arrow to both boxes so it follows them, and label it with what happens. Dashed means optional or asynchronous only.
5. **Icons.** Community libraries are handy for sketches. Check each library's licence before you use it. Official artifacts with vendor icons belong in draw.io.

An assistant can also draw from a description: with the [MCP server](https://github.com/excalidraw/excalidraw-mcp), with `npx excalidraw diagram` from a JSON list of nodes and edges, or by writing element skeletons. Restyle, render and check the result the same way as a converted diagram.

## Convert from Mermaid

The [Excalidraw CLI](https://github.com/excalidraw/cli) turns Mermaid into editable shapes: flowcharts, sequence, class, entity relationship and state diagrams, mind maps, Gantt charts and timelines. It draws elbow arrows and checks the layout, and it runs locally with the browser you already have. The converted drawing keeps Mermaid's meaning but uses the CLI's colours, so restyle it and check every box against the source before you commit it.

The [house renderer](https://github.com/marmigrace/engineering-standards/tree/main/tools/excalidraw) does the restyling and the light and dark export:

```sh
cd tools/excalidraw && npm ci && npm run build
npx excalidraw mermaid flow.mmd --out ../../docs/diagrams/flow-order-checkout.excalidraw
python3 restyle.py ../../docs/diagrams/flow-order-checkout.excalidraw --mermaid flow.mmd
node render.mjs ../../docs/diagrams/flow-order-checkout.excalidraw
npx excalidraw check ../../docs/diagrams/flow-order-checkout.excalidraw
```

`restyle.py` applies the colour roles. Boxes are neutral unless the Mermaid classes made them blue, green or orange, boundaries are plain and labelled, and one warm box marks the step where a person approves. An orange class, or a label such as "a person approves", picks that box. `render.mjs` writes both SVGs. `excalidraw check` reports text that doesn't fit, arrows through shapes and labels on lines. Fix every error and as many warnings as the layout allows. Don't commit the `.mmd` file: the `.excalidraw` file is now the source.

## Export light and dark

The CLI's dark theme inverts every colour with a filter, which turns a palette into different colours. Instead, keep one light source and export a dark copy that swaps each light colour for its dark partner:

```sh
node render.mjs docs/diagrams/flow-order-checkout.excalidraw
```

The swap table is `tools/excalidraw/palette.json`, and both SVGs embed the light source scene. Without the house renderer, `npx excalidraw render name.excalidraw --out name.svg` renders a single image.

## Read an `.excalidraw` file

An `.excalidraw` file is JSON ([format](https://docs.excalidraw.com/docs/codebase/json-schema)), so an agent can read and change a diagram without opening the editor:

- The top level has `"type": "excalidraw"`, `version`, `elements`, `appState` and `files` (images only).
- Each element has an `id`, a `type` (`rectangle`, `ellipse`, `diamond`, `arrow`, `line`, `text`, `frame` or `image`), a position and size (`x`, `y`, `width`, `height`) and its look (`strokeColor`, `backgroundColor`, `fillStyle`, `strokeWidth`, `roughness`).
- A box's label is a separate `text` element whose `containerId` names the box. Read the words from `originalText`, or `text` where line breaks matter.
- An arrow's ends are in `startBinding.elementId` and `endBinding.elementId`. Its own label is a `text` element whose `containerId` is the arrow.
- Elements with `isDeleted: true` are gone: ignore them.

So, to list a flow: collect the shapes, read each one's label, then follow the arrows from start to end. To change a label, edit both `text` and `originalText` of its text element, then export again. An `.excalidraw.svg` holds the same JSON, compressed, between `payload-start` and `payload-end` markers. Read the `.excalidraw` source instead.

## Review

Open the source in the editor and look at both exports at the size the reader sees them. Run the [review checklist](diagrams-and-drawings.md#review-checklist), and add these checks:

- [ ] The `.excalidraw` source is committed next to its light and dark exports, with the same base name.
- [ ] Both exports have the scene embedded and are current.
- [ ] `npx excalidraw check` reports no errors, and every arrow is bound at both ends.
- [ ] The README uses a `<picture>` element with alt text.

## Sources

- [Excalidraw](https://excalidraw.com), its [source and developer docs](https://github.com/excalidraw/excalidraw) and [documentation](https://docs.excalidraw.com), including the [JSON format](https://docs.excalidraw.com/docs/codebase/json-schema) and [export utilities](https://docs.excalidraw.com/docs/@excalidraw/excalidraw/api/utils/export).
- [Excalidraw CLI](https://github.com/excalidraw/cli) and its [documentation](https://plus.excalidraw.com/docs/cli), [Mermaid to Excalidraw](https://plus.excalidraw.com/docs/mermaid-to-excalidraw) and the [`@excalidraw/mermaid-to-excalidraw`](https://github.com/excalidraw/mermaid-to-excalidraw) package.
- [Excalidraw libraries](https://libraries.excalidraw.com) and [their source](https://github.com/excalidraw/excalidraw-libraries), the [Excalidraw MCP server](https://github.com/excalidraw/excalidraw-mcp), the [excalidraw-diagram-generator skill](https://github.com/github/awesome-copilot/tree/main/skills/excalidraw-diagram-generator), the [VS Code extension](https://marketplace.visualstudio.com/items?itemName=pomdtr.excalidraw-editor) and [excalidraw-brute-export-cli](https://github.com/realazthat/excalidraw-brute-export-cli).
- [GitHub: specifying the theme an image is shown to](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#specifying-the-theme-an-image-is-shown-to) for the `<picture>` element.
