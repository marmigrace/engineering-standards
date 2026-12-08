# Diagrams and drawings

Recommended baseline, adapted from the existing workspace drawing guidance. Choose the views and tools to suit the reader and task rather than making every diagram mandatory.

- Decide what question each figure answers and who will use it. Show relevant systems, boundaries, responsibilities and flows without adding unsupported details.
- Keep one identified, editable source of truth. For draw.io work, retain the `.drawio` source and any generator needed to reproduce it; name the governing source if both manual and generated versions exist. Never overwrite manual edits without reconciling them.
- Produce exports from the source for their destination. Keep embedded figures in step with the source, and do not claim a flattened export is editable.
- Label elements and connections clearly; show direction, trust boundaries and a legend when needed. Use vendor icons according to their current terms and keep notation consistent.
- Check contrast and greyscale, and add meaningful alt text and a caption in the destination. Inspect the rendered figure at its actual display or print size for legibility, clipping, wrapping and correct connections.
- Review the drawing against the design and report missing facts or checks that could not be run. A diagram is not evidence that the depicted system exists or is approved.

For multi-figure documents, plan the set before drawing and record the audience, purpose, source and destination for each view. Choose formats and text sizes that the destination actually supports.

## draw.io working method

1. **Plan:** State the question, audience, scope and level of detail for each view. Keep unrelated views on separate pages. Mark unknowns rather than inventing components, controls or flows.
2. **Draw:** Use editable shapes and attached connectors. Label each component and the purpose and direction of each relationship; use separate arrows when both directions matter. Label relevant boundaries and add a compact legend for notation actually used.
3. **Keep the source:** Retain the `.drawio` file, identify the page for each figure and keep any generator script and inputs needed to reproduce it. If a script and a manually edited file differ, determine which governs and reconcile changes before regenerating. Use version control for history.
4. **Style:** Use consistent names, icon sizes, line styles and status meanings across the set. Do not rely on colour alone. For Azure views, use official Azure icons without altering them and label the service; use a neutral shape for an unselected product. Check licensing and current vendor terms.
5. **Export:** Choose a format the destination supports. Export from the governing source and update embedded copies. A PNG is a flattened image; an SVG is editable in draw.io only if it contains the necessary diagram data and has been reopened successfully. Keep the source even when an export is editable.
6. **Inspect:** Open the editable file in draw.io and inspect the exported figure at its actual display size. Check readability, contrast, greyscale, text wrapping, clipping, connections, boundaries and agreement with the design. Add alt text and a caption in the destination; do not assume they survive export. Report unavailable tools or checks.

The existing workspace chooses Segoe UI for its diagrams and maintains its own drawing and typography rules. Check font availability and licensing and report substitution; do not claim a render proves the chosen font was used when it was not.

Sources: private AI workspace [diagram standard](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/diagram-standard.md) (working draft) and [drawing method](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/diagram-standard-drawing-method.md). Its organisation-specific formats and typography remain local unless explicitly adopted.
