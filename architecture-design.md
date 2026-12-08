# Architecture and design

Recommended practices distilled from existing project guidance. Apply them to the decision at hand rather than adding a checklist or approval process for its own sake.

- State the problem, constraints, options, relevant trade-offs, recommendation and decision needed at the level the reader requires. Explain why the chosen option fits; name material costs and operational implications.
- Prefer simple, reusable components and managed services where they satisfy the requirements. Add complexity, future-proofing or a gate only when a real requirement or risk justifies it.
- Identify responsibilities, interfaces, security boundaries, failure behaviour, observability and lifecycle needs when they matter to the design. Keep deployment and platform-specific choices explicit rather than assuming they transfer to another project.
- Link decisions and requirements to supporting evidence. Mark assumptions, missing information, risks and proposed ownership clearly; do not invent approvals or imply a proposal is already implemented.
- Keep design quality, implementation readiness and formal approval distinct. A review, score or AI-generated assessment is not itself an approval.
- Where practical, version source artefacts and make repeatable checks executable. A generated document is a view of its source only when the project defines and maintains that relationship.

## Sources

- Private AI workspace: [architecture design standard](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/architecture-design-standard.md) and [workspace operating standard](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/workspace-operating-standard.md).
- [Logikos Nexus](https://github.com/marmigrace/logikos) sets out evidence, traceability and deterministic assurance as design goals.
