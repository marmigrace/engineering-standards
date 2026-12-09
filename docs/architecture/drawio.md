# draw.io diagrams

[draw.io](https://www.drawio.com/) (also called diagrams.net) is a free diagram editor that runs in the browser, as a desktop app and inside VS Code. Use it when layout matters or the figure needs official vendor icons, and when it goes into a document, slide or print. Read [diagrams and drawings](diagrams-and-drawings.md) first: it sets the views, notation and review checklist that this page applies.

## When to use it

- Deployment, network and threat-model views, where the position of each box inside its boundary carries meaning.
- Figures with official cloud icons, such as the Azure, AWS or Google Cloud libraries built into draw.io.
- Figures for Word, PowerPoint, PDF or print.

Use [Mermaid](mermaid.md) instead when the diagram lives in Markdown and an automatic layout is good enough, because its text diffs are easier to review.

## Files

| Format | What it is | Use it for |
| --- | --- | --- |
| `.drawio` | Uncompressed XML, the editor's default and recommended format | The source of truth in the repository |
| `.drawio.svg` | An SVG image with the diagram embedded, so it opens again in the editor | A README or docs page that shows the figure and keeps it editable |
| `.drawio.png` | A PNG image with the diagram embedded | Destinations that don't show SVG |
| `.svg` or `.png` without the diagram | A flattened export | Slides, Word and PDF, where the editable copy isn't needed |

([draw.io file formats](https://www.drawio.com/docs/manual/editor/save-file-formats/), [export formats](https://www.drawio.com/docs/manual/export/export-diagram/))

- Commit the `.drawio` file. Keep it uncompressed so a reviewer can see in the diff which labels and shapes changed. If the editor has compressed it, turn compression off (in the desktop app, **File > Properties**, untick **Compressed**) and save again.
- A `.drawio.svg` or `.drawio.png` is handy because GitHub shows it as an image and the editor reopens it, but its diff is unreadable. When reviewers need to see the change, keep a `.drawio` source beside it.
- Some tools strip the embedded diagram, and pasting into Office does too. Keep the source even when an export is editable.
- Name files in lower case with hyphens, after the view and subject: `deployment-order-service.drawio`. Give the export the same base name.
- Put several related views in one file as separate pages, one view per page, and name each page after its view.

## Draw

1. **Plan.** Write the reader, question, view and source of truth in a text box on a hidden layer or in the pull request (see [before you draw](diagrams-and-drawings.md#before-you-draw)).
2. **Shapes and connectors.** Use editable shapes and connectors that are attached to both ends, so they follow when a box moves. Use orthogonal connectors and avoid crossings where you can.
3. **Labels.** Name each box for its job and label each connector with what happens. Follow the [notation](diagrams-and-drawings.md#notation): solid for always, dashed only for optional or async with the condition beside it, and a labelled container for each boundary.
4. **Icons.** Use the official icon for a selected product, unaltered and at one size across the figure, with the product name under it. Use a plain shape and a capability name, such as "Message queue", where no product has been chosen. Check the vendor's current icon terms, such as the [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) terms.
5. **Legend.** Add a small legend for the line styles, tags and colours the page uses.
6. **Alt text.** Give each page alt text. draw.io writes a page's alt text into the SVG's title when you export ([SVG export](https://www.drawio.com/docs/manual/export/export-to-svg/)).

## A house palette and default styles

Set colours and fonts once in the editor's configuration rather than styling every shape by hand. In the editor, open **Extras > Configuration** and paste a JSON object ([configure the editor](https://www.drawio.com/docs/reference/configure-diagram-editor/)):

```json
{
  "customColorSchemes": [[
    {"title": "Neutral", "fill": "#EEF2F5", "stroke": "#5B6773", "font": "#14202B"},
    {"title": "Subject", "fill": "#E3EEF5", "stroke": "#2B6A8F", "font": "#14202B"},
    {"title": "Verified", "fill": "#E2F2EA", "stroke": "#276E4F", "font": "#14202B"}
  ]],
  "customPresetColors": ["14202B", "5B6773", "EEF2F5", "2B6A8F", "E3EEF5", "276E4F", "E2F2EA"],
  "defaultVertexStyle": {"fontFamily": "Helvetica", "fontSize": "14", "strokeWidth": "1.5"},
  "defaultEdgeStyle": {"fontFamily": "Helvetica", "fontSize": "13", "strokeWidth": "2", "edgeStyle": "orthogonalEdgeStyle", "rounded": "0"}
}
```

- `customColorSchemes` adds swatches to the style panel, each with a fill, stroke and font colour. `customPresetColors` adds colours to the colour picker.
- `defaultVertexStyle` and `defaultEdgeStyle` set the starting style for every new shape and connector. Keep them short, because they override inherited styles.
- The values above are an example of the roles in [colour and type](diagrams-and-drawings.md#colour-and-type), not a required palette. An organisation keeps its own configuration in its own guide, and everyone pastes the same one.
- Keep the configuration file in the repository so the palette is versioned. The configuration is per browser or per desktop install, so each person applies it once.

## Export

- Export from the `.drawio` source each time, and update every copy that embeds the figure in the same pull request.
- For SVG, leave **Embed Images** on so icons travel with the file, and add a border so the figure doesn't touch the edge. If text renders wrongly in another viewer, follow draw.io's [SVG text troubleshooting](https://www.drawio.com/docs/manual/export/svg-export-text-problems/).
- The desktop app can export from the command line, which keeps exports repeatable. For example, `drawio --export --format svg --embed-diagram --output docs/diagrams/deployment-order-service.drawio.svg docs/diagrams/deployment-order-service.drawio`. Run `drawio --help` for the options your version supports.
- To compare two versions of a figure, export both to PNG and look at them side by side. Don't rely on the image diff alone.

## Review

Open the `.drawio` file in the editor, and look at the export at the size the reader will see it, in light and dark mode where the destination has both. Run the [review checklist](diagrams-and-drawings.md#review-checklist), and add these draw.io checks:

- [ ] The `.drawio` source is committed and uncompressed.
- [ ] Every connector is attached at both ends.
- [ ] Icons are official, unaltered and the same size, and each has its product name.
- [ ] Each page has alt text, and the export is current.

## Sources

- [draw.io file formats](https://www.drawio.com/docs/manual/editor/save-file-formats/), [export formats](https://www.drawio.com/docs/manual/export/export-diagram/) and [SVG export](https://www.drawio.com/docs/manual/export/export-to-svg/).
- [Configure the draw.io editor](https://www.drawio.com/docs/reference/configure-diagram-editor/) and [customise and configure draw.io](https://www.drawio.com/docs/manual/advanced/configure-drawio/).
- [VS Code draw.io extension](https://github.com/hediet/vscode-drawio), which edits `.drawio`, `.drawio.svg` and `.drawio.png` files in the editor.
- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/).
