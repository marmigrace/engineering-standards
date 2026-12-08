# Architecture and design

Recommended practices for making and recording design decisions. Apply them to the decision at hand rather than adding a checklist or approval process for its own sake.

- State the problem, constraints, options, relevant trade-offs, recommendation and decision needed at the level the reader requires. Explain why the chosen option fits; name material costs and operational implications.
- Prefer simple, reusable components and managed services where they satisfy the requirements. Add complexity, future-proofing or a gate only when a real requirement or risk justifies it.
- Identify responsibilities, interfaces, security boundaries, failure behaviour, observability and lifecycle needs when they matter to the design. Keep deployment and platform-specific choices explicit rather than assuming they transfer to another project.
- Link decisions and requirements to supporting evidence. Mark assumptions, missing information, risks and proposed ownership clearly; do not invent approvals or imply a proposal is already implemented.
- Keep design quality, implementation readiness and formal approval distinct. A review, score or AI-generated assessment is not itself an approval.
- Where practical, version source artefacts and make repeatable checks executable. A generated document is a view of its source only when the project defines and maintains that relationship.

For a significant or difficult-to-reverse choice, use a short [decision record](https://github.com/marmigrace/engineering-standards/blob/main/templates/architecture-decision-record.md) or the project's existing decision log. Record the context, options, choice, consequences and status; link a later decision if it supersedes the earlier one. A proposed record is not an approval and does not create an extra approval gate.

See [architecture as code and TOGAF](architecture-as-code.md) for traceable architecture and [FinOps and value](../cloud/finops.md) for cost and outcome evidence.

## Sources

- [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) and [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) for trade-offs across reliability, security, cost, operations and performance.
- [Architecture decision records](https://github.com/architecture-decision-record/architecture-decision-record) and Microsoft's [decision log](https://github.com/microsoft/code-with-engineering-playbook/tree/main/docs/design/design-reviews/decision-log) show ways to record design decisions.
