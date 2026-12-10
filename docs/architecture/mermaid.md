# Mermaid diagrams

> **Retired as the default.** New diagrams are drawn in [Excalidraw](excalidraw.md) (explanatory diagrams and README figures) or [draw.io](drawio.md) (official architecture artifacts). Keep this page for reading and converting the Mermaid diagrams that still exist. To convert one, see [convert from Mermaid](excalidraw.md#convert-from-mermaid).

<!-- mermaid-allowed: this page documents the retired format and keeps its examples. -->

Mermaid turns a few lines of text into a diagram. GitHub renders it in Markdown files, issues and pull requests, and this docs site renders it too, so the diagram sits next to the words that explain it and changes in the same pull request. Read [diagrams and drawings](diagrams-and-drawings.md) first: it sets the views, notation and review checklist that this page applies.

## When it was used

Mermaid was used when the diagram belonged in Markdown and an automatic layout was good enough. It suits sequence, state and entity relationship diagrams, simple flows and context views. Use [draw.io](drawio.md) instead when the layout itself matters or you need official vendor icons. It's also the better choice when the figure goes into a slide, a Word document or print.

| Diagram type | Keyword | Use it for |
| --- | --- | --- |
| Flowchart | `flowchart LR` or `flowchart TD` | Context views, simple data flows and decision flows |
| Sequence | `sequenceDiagram` | Calls in order, with retries, async messages and failure paths |
| State | `stateDiagram-v2` | Lifecycles, such as an order or a deployment |
| Entity relationship | `erDiagram` | Entities, keys and cardinality |
| Class | `classDiagram` | Types and their relationships, when the code isn't enough |
| Architecture | `architecture-beta` | Services inside groups with icons. It is still in beta, so check that your renderer supports it |
| Git graph, Gantt, timeline | `gitGraph`, `gantt`, `timeline` | Branching models and plans |

## Write it so the diff reads well

- Put the diagram in a fenced code block with the `mermaid` language tag.
- Start every diagram with an accessible title and description (see below), then one statement per line.
- Give nodes short IDs and readable labels: `api[Order API]`, not `A[Order API]`. Reuse the same ID and label for the same thing everywhere in the document.
- Label every arrow with what happens: `api -->|Sends order event| bus`.
- Use `-->` for flows that always happen and `-.->` for optional or async ones, with the condition in the label: `api -.->|On failure| dlq`.
- Group with `subgraph` for a boundary, and name the boundary: `subgraph cloud [Production subscription]`.
- Keep it to about 15 nodes. Split a bigger diagram into two views rather than shrinking the text.
- Comments start with `%%` and help the next editor.

```mermaid
flowchart LR
    accTitle: Order flow, context view
    accDescr: A customer places an order through the web app. The order API stores it and publishes an event that the fulfilment service consumes. Failed events go to a dead-letter queue.

    customer([Customer]) -->|Places order| web[Web app]
    web -->|POST /orders| api[Order API]
    api -->|Stores order| db[(Orders database)]
    api -->|Publishes order event| bus[[Event bus]]
    bus -->|Delivers event| fulfil[Fulfilment service]
    bus -.->|On repeated failure| dlq[[Dead-letter queue]]
```

## Accessibility

Every diagram carries an accessible title and description. Mermaid turns them into the SVG's `<title>` and `<desc>` elements and links them with `aria-labelledby` and `aria-describedby`, so a screen reader announces what the figure shows ([Mermaid accessibility](https://mermaid.js.org/config/accessibility.html)).

- `accTitle: ...` is one line and names the view and subject.
- `accDescr: ...` is one line, or use `accDescr { ... }` with no colon for several lines. Say what the diagram shows and the one thing to notice, in plain sentences.

Keep the sentence above the diagram as well, because not every reader uses a screen reader, and the description is hidden from sighted readers.

## Theme and colour

Most diagrams need no theme. GitHub and this docs site style Mermaid to match the page, including dark mode, and a hard-coded theme can leave a light diagram glaring on a dark page. So leave the theme alone in Markdown that both GitHub and a docs site will show.

When you need a fixed look, such as an exported image for a slide, set it in the diagram's frontmatter ([Mermaid theming](https://mermaid.js.org/config/theming.html)):

```text
---
config:
  theme: base
  themeVariables:
    fontFamily: "Segoe UI, Helvetica, Arial, sans-serif"
    primaryColor: "#EEF2F5"
    primaryTextColor: "#14202B"
    primaryBorderColor: "#5B6773"
    lineColor: "#5B6773"
---
```

- Only the `base` theme can be customised. The other built-in themes ignore `themeVariables`.
- Use hex colours only. Mermaid doesn't recognise colour names such as `red`.
- Mermaid works out related colours, such as borders, from the ones you set, so set the few you care about and check the result.
- An organisation sets its palette once in its own guide. Don't paste a palette into every diagram by hand.

To give a node a meaning, such as "verified" or "proposed", define a class and still say it in words, because colour alone doesn't carry meaning:

```text
classDef verified stroke-width:2px
classDef proposed stroke-dasharray: 5 5
api:::verified
cache[Cache, proposed]:::proposed
```

## Check and render

- **Before you push**, paste the diagram into the [Mermaid Live Editor](https://mermaid.live/) or your editor's preview, and read it at normal size in light and dark mode.
- **GitHub's version.** GitHub renders with its own Mermaid version, which can trail the latest release. A fenced block containing only `info` shows the version GitHub uses, so new syntax such as `architecture-beta` can be checked before you rely on it ([GitHub: creating diagrams](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)).
- **Images.** When the destination can't render Mermaid, such as a slide, a PDF or a README image on another site, export an SVG or PNG with the [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) (`mmdc -i diagram.mmd -o diagram.svg`). Keep the `.mmd` file as the source and give the export the same base name.
- **Review.** Run the [review checklist](diagrams-and-drawings.md#review-checklist), and check that `accTitle` and `accDescr` are present and still match the diagram after every change.

## Limits

- Automatic layout decides where boxes go. If you find yourself fighting it with invisible links and spacer nodes, move the figure to draw.io.
- Icons are limited, and GitHub doesn't load icon packs, so official vendor icons belong in draw.io.
- Click handlers, links and tooltips don't work on GitHub.
- Large diagrams become unreadable before they fail to render. Split them by view.

## Sources

- [Mermaid theming](https://mermaid.js.org/config/theming.html) and [accessibility options](https://mermaid.js.org/config/accessibility.html).
- [GitHub: creating diagrams](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams).
- [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) and the [Mermaid Live Editor](https://mermaid.live/).
