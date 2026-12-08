# Architecture as code and TOGAF

Recommended practices for keeping architecture useful, traceable and reviewable. Apply the amount of formality the decision and project need.

## Architecture as code

- Keep architecture source, decisions, contracts and relevant diagrams version-controlled where practical. Identify each artefact's owner, status, scope and source of truth; link decisions to the requirements and evidence they affect.
- Use machine-readable models and schemas where they enable a meaningful check, comparison or generated view. Keep the model readable, versioned and reviewable. Use deterministic validation for rules that can be checked reliably and record what needs human judgement.
- Review changes to models and generated views together. Trace diagrams and published artefacts to editable sources; reconcile external edits before rebuilding. See [diagrams and drawings](diagrams-and-drawings.md).
- Record assumptions, unresolved decisions and exceptions. Automated conformance, an AI assessment or a generated view is not architecture approval.

## TOGAF

Use [The Open Group TOGAF](https://www.opengroup.org/togaf) as a reference when enterprise architecture structure is useful. Tailor the approach to the organisation, its authority and the decision: connect business, data, application and technology concerns where relevant, and identify stakeholders, transition needs and decision ownership.

Do not add artefacts, gates or roles solely to claim framework alignment. Document which practices were adopted and why; this guide does not claim certification or reproduce the TOGAF standard.

Sources: [FINOS Architecture as Code](https://github.com/finos/architecture-as-code), [The Open Group](https://www.opengroup.org/togaf), and the private AI workspace's [Cloud Platform Architecture Framework](https://github.com/marmigrace/aac-ai-workspace/tree/dev/architecture/shared/frameworks/cpaf).
