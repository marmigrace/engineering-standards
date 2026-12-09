# Diagrams and drawings

How to plan, draw, style and review a technical diagram. A diagram answers one question for one reader. Pick the view first, get its meaning right second and lay it out third. The tool guides add the detail for [Mermaid](mermaid.md) and [draw.io](drawio.md).

## Before you draw

Write these down in the source file's header, the pull request or your working notes:

- **Reader and question.** Who will use the figure and what it must answer for them.
- **View and level.** One view from the catalogue below, at one level of detail.
- **Source of truth.** The design text, decision record or code the figure is drawn from, with its version.
- **Editable source and destination.** The file you edit and where the export ends up (README, docs site, slide, PDF).

A diagram adds no fact that the source doesn't hold. Don't invent components, controls, owners, ports, approvals or recovery paths to fill a gap. Mark the gap as an unknown and report it. A diagram is not evidence that the system exists or is approved.

For a document with several figures, plan the set before drawing any of them, so each figure has a different question and they share names and icons.

## Choose the smallest set of views

Draw only the views that answer an open question. Name the view in the title or caption.

| View | The question it answers | Typical tool |
| --- | --- | --- |
| System context ([C4](https://c4model.com/) level 1) | What is in scope, who uses it and what does it depend on? | Mermaid or draw.io |
| Container or logical (C4 level 2) | What are the main parts, what does each do and how do they talk? | Mermaid or draw.io |
| Component (C4 level 3) | How is one part built inside? Draw it only when the code doesn't make this obvious | Mermaid |
| Deployment or physical | Where does each part run and what contains it (region, network, cluster)? | draw.io with vendor icons |
| Data flow | Where does data start, move, change, rest and leave? | Mermaid or draw.io |
| Threat model (data flow with trust boundaries) | Where does trust change, and where do controls apply? | draw.io |
| Sequence | In what order do exchanges happen, including retries, async calls and failures? | Mermaid |
| State | What states can a thing be in and what moves it between them? | Mermaid |
| Entity relationship | What are the entities, their keys and their cardinality? | Mermaid |

Add a supporting view only when the main views leave its question unanswered. Keep one view per figure: a figure that mixes a deployment and a data flow answers neither question well.

## Notation

These meanings are the same in every figure and every tool, so a reader learns them once.

- **Boxes** are named for the job they do, in plain words the reader will recognise. Use the same name and the same icon for the same thing in every figure of a set.
- **Arrows** carry a short label that says what happens, such as "Sends order event" or "Pulls approved image". Spell out an unfamiliar abbreviation the first time it appears.
- **Direction.** In a data flow, the arrow points the way the data moves, not the way the call goes. When both directions matter, draw two labelled arrows.
- **Solid lines** carry every flow that always happens, including monitoring, logging and token checks.
- **Dashed lines** mean optional or asynchronous, and nothing else. Put the condition beside a dashed arrow, such as "On failure" or "Nightly".
- **Boundaries** (trust zone, network, account, environment) are labelled containers. A boundary that shows hosting looks different from one that only groups by function.
- **State tags.** Mark anything that isn't current and required with a short text tag on the shape, such as "Proposed", "Optional" or "Later", and give it a dashed border. Current, required items are solid and untagged.
- **Legend.** Add a compact legend for each line style, tag and colour the figure actually uses. Leave it out when the figure uses none.

## Colour and type

Colour supports meaning. It never carries it alone, because some readers can't see the difference and some printers drop it.

- Keep to a small set of roles. Most shapes are neutral and the subject of the figure takes one accent colour. Add at most one or two semantic colours, for example green for "verified" or "passed". Every coloured meaning also has a label, tag, icon or line style.
- Text needs a contrast of at least 4.5:1 against its fill, and lines and icons at least 3:1 against the background ([WCAG 2.2](https://www.w3.org/TR/WCAG22/), success criteria 1.4.3 and 1.4.11).
- Check the figure in greyscale. If two meanings look the same, add a label or change the line style.
- Use a font the destination reliably has and check its licence. Say so when a render substituted another font. A render doesn't prove the chosen font was used.
- Check the figure in light and dark mode wherever the destination has both, such as GitHub and most docs sites.

A project or organisation can layer its own palette and fonts on top of these rules, as long as the roles and contrast still hold.

## Choose the tool

| Use | When |
| --- | --- |
| [Mermaid](mermaid.md) | The diagram lives next to the text in Markdown and changes with the code, and a standard layout is good enough for it: sequence, state, entity relationship, simple flows and context views. Reviewers can read the diff. |
| [draw.io](drawio.md) | Layout matters or the figure needs official vendor icons. Also use it when the figure goes into a document, slide or print. Deployment, network and threat-model views usually land here. |
| A generator script | The same kind of figure is drawn many times from data, such as one per service. Keep the script and its inputs, and treat the script as the source. |

Start with Mermaid when either tool would do, because text diffs are easier to review. Move a figure to draw.io when Mermaid's automatic layout gets in the way of the question it should answer.

## Sources, exports and file names

- Keep one editable source per figure, in the repository, next to the document that uses it or under `docs/diagrams/`. If both a script and a hand-edited file exist, say which one governs. Reconcile hand edits before you regenerate.
- Name files in lower case with hyphens, after the view and subject: `context-order-service.drawio`, `sequence-checkout.md`. Give an exported image the same base name as its source.
- Export from the source for each destination, and update every embedded copy in the same pull request. A flattened PNG isn't editable, so never call it the source.
- Add alt text and a caption in the destination. Write one or two sentences above the figure that say what the reader is looking at and which flow or boundary to follow. Don't assume alt text survives an export.

## Review checklist

Check each figure at the size the reader will see it, and say which checks you couldn't run.

- [ ] It answers the stated question for the stated reader, at one level of detail.
- [ ] Every box, arrow, label and number matches the source of truth, and nothing is invented.
- [ ] Names and icons match the other figures in the set.
- [ ] Every arrow is labelled and data-flow arrows follow the data. Dashed lines mean only optional or async.
- [ ] Boundaries are labelled, and the legend covers every line style, tag and colour used.
- [ ] Text is readable at display size, and nothing is clipped, overlapping or wrapped badly.
- [ ] Contrast passes and the figure still reads in greyscale. It works in light and dark mode where both exist.
- [ ] The source is committed and the export is current. Alt text and a caption are in place.

## Sources

- [C4 model](https://c4model.com/) for levels of detail and view names.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) for contrast and text alternatives.
- [draw.io documentation](https://www.drawio.com/docs/) and [Mermaid documentation](https://mermaid.js.org/), as cited in the tool guides.
- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) and their terms, for vendor icons.
