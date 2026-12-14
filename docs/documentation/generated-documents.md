# Generated documents and diagrams

Source files are the truth; Word, PowerPoint and PDF files are build outputs. This page covers where generated documents live, which diagram format to use, and the accessibility checks every published document and figure passes. For drawing practice, see [diagrams and drawings](../architecture/diagrams-and-drawings.md).

**Baseline control:** [BL-18](../baseline/index.md#bl-18-image-alt-text): Markdown images and HTML `<img>` tags have alternative text, checked automatically.

## Generate; do not hand-edit

- Keep the Markdown, YAML and diagram sources in Git and regenerate `.docx`, `.pptx` and `.pdf` from them. An edit made in the output is lost at the next build.
- Do not commit generated Office or PDF files to `main`. They bloat history and diff as noise. Build them and attach them to a GitHub release or a workflow artefact instead.
- If a copy must live in the repository, for example for a reader who only has a phone, keep just the latest and configure a text diff locally:

```gitattributes
*.docx diff=pandoc
```

```sh
git config diff.pandoc.textconv "pandoc --to=markdown"
```

- For PDFs, use Typst, Quarto or Pandoc with WeasyPrint. Do not start new work on `wkhtmltopdf`, which is archived.

## Choose the diagram format

| Format | Use for |
| --- | --- |
| **Excalidraw** (default) | README figures, flows, sequences, states and other diagrams that explain; commit the `.excalidraw` JSON source with light and dark `.excalidraw.svg` exports ([guide](../architecture/excalidraw.md)) |
| **Structurizr DSL** | C4 models where several views must stay consistent with one model |
| **D2** | Complex technical diagrams generated from text |
| **draw.io** | Official architecture artifacts: reference architectures, deployment and network views, standards and threat models; save uncompressed `.drawio` or `.drawio.svg` so Git diffs stay readable ([guide](../architecture/drawio.md)) |

Never commit a PNG without the source it came from. Check Excalidraw sources in CI or pre-commit (`npx @excalidraw/cli check diagram.excalidraw`, with the version pinned), and regenerate exports from the source when it changes. Mermaid is retired as a default: convert old diagrams when you next change the page.

## Accessibility: WCAG 2.2 AA basics

- **Alternative text:** every image has alt text that says what it shows or why it is there: `![Request flow from browser to API](flow.svg)` in Markdown, `alt` on HTML `<img>`, `<title>` (and `<desc>` where useful) inside SVGs, and alt text in Word and PowerPoint. Keep alt text concise (`<= 150` characters) and skip redundant prefixes such as "Image of" ([Microsoft Writing Style Guide — Art](https://learn.microsoft.com/en-us/style-guide/art/)). A purely decorative HTML image takes `alt=""`; the BL-18 check accepts that but not a missing attribute or an empty Markdown alt.
- **Contrast:** at least 4.5:1 for body text and 3:1 for large text, diagram lines and icons that carry meaning. Keep dark text on pastel fills.
- **Colour is never the only signal:** pair it with a label, pattern or icon.
- **Structure:** headings in order without skipped levels, tables with header rows, descriptive link text (never "click here"), and tagged PDFs.

Automated checks for Office files and SVGs on Linux are incomplete. Run Word's and PowerPoint's built-in Accessibility Checker on the final file before publishing, and use `markdownlint-cli2` (rules MD001 heading levels and MD045 image alt text) if the project lints Markdown.

## Sources

Read on 2026-12-09.

- W3C [WCAG 2.2](https://www.w3.org/TR/WCAG22/) (Recommendation, 2023): success criteria 1.1.1 non-text content, 1.4.3 and 1.4.11 contrast, 1.4.1 use of colour.
- Microsoft Support, [make your Word documents accessible](https://support.microsoft.com/en-us/office/make-your-word-documents-accessible-to-people-with-disabilities-d9bf3683-87ac-47ea-b91a-78dcacb3c66d) and [make your PowerPoint presentations accessible](https://support.microsoft.com/en-us/office/make-your-powerpoint-presentations-accessible-to-people-with-disabilities-6f7772b2-2f33-4bd2-8ca7-dae3b2b3ef25).
- [Microsoft Writing Style Guide — Art](https://learn.microsoft.com/en-us/style-guide/art/) and [Colors and patterns in text, graphics, and design](https://learn.microsoft.com/en-us/style-guide/color-patterns-text-graphics/).
- [Excalidraw CLI](https://github.com/excalidraw/cli), [draw.io](https://www.drawio.com/doc/), [Structurizr DSL](https://docs.structurizr.com/dsl), [D2](https://d2lang.com/) and [Pandoc manual](https://pandoc.org/MANUAL.html).
- [markdownlint rules](https://github.com/DavidAnson/markdownlint/blob/main/doc/Rules.md) (MD001, MD045).
