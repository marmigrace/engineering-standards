# Architecture as code and TOGAF

Architecture as Code means keeping design decisions, requirements and relationships in version control so a team can review a change and test its effects. A useful model answers a question the team faces during delivery.

## Architecture as code

Start with one decision. Give it a stable ID, explain why it matters and link it to the affected systems and evidence. Record its status and who can approve a change. If the owner or decision is still open, say so.

Use a machine-readable contract or model when a tool can compare two versions, check a rule or generate a useful view. Keep the reasoning in plain language. Infrastructure as Code describes what to deploy. Policy as Code checks rules that can be expressed precisely. Architecture connects those choices to the requirement and the trade-off behind it.

### Worked example: removing a field

A team wants to remove `paymentReference` from a payments API. The API still builds. A reconciliation job uses that field to match payments to invoices. The team needs to know which consumers must migrate before the change can go ahead.

The following records are illustrative. Use the identifiers and formats your project already has.

| Record | What changes | What a reviewer can establish |
| --- | --- | --- |
| Requirement `PAY-01` | Keep each payment traceable to an invoice. | Why the field matters and what a replacement must preserve. |
| API contract | The proposed version removes `paymentReference`. | A contract comparison can flag the removal. |
| Dependency | The reconciliation job reads that field. | The recorded consumer needs a migration plan. Unrecorded consumers remain an open question. |
| Evidence | Replay a payment against the changed contract and compare the matched invoice. | A failing test shows the impact. A passing test covers that consumer and fixture only. |
| Decision | Retain the field while consumers migrate, or introduce a versioned contract. | A reviewer can weigh the compatibility risk against the cost of supporting two versions. |

If nobody can confirm whether the consumer list is complete, record that gap. An empty search result cannot establish that removal is safe.

### Review a change

1. Read the decision and [contract](events-and-apis.md). Identify what must remain true.
2. Compare the affected dependencies and run the smallest check that would catch a broken assumption. Keep the input, revision and result together.
3. Review the changed model and [diagrams](diagrams-and-drawings.md) together. Reconcile edits made outside the source before rebuilding a view.
4. Ask the authorised reviewer to record the decision, any exception and the evidence still needed. A passing check or AI suggestion cannot grant approval.

For a working infrastructure example, follow [one Event Hubs requirement](https://github.com/marmigrace/az-aac#follow-one-requirement-through-the-chain) from the standard to the deployed setting and the recorded drift test.

## TOGAF

Use [The Open Group TOGAF](https://www.opengroup.org/togaf) as a reference when enterprise architecture structure is useful. Tailor the approach to the organisation, its authority and the decision: connect business, data, application and technology concerns where relevant, and identify stakeholders, transition needs and decision ownership.

Do not add artefacts, gates or roles solely to claim framework alignment. Document which practices were adopted and why; this guide does not claim certification or reproduce the TOGAF standard.

Sources: [FINOS Architecture as Code](https://github.com/finos/architecture-as-code), [The Open Group](https://www.opengroup.org/togaf) and the [C4 model](https://c4model.com/).
