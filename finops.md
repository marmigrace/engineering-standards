# FinOps and value

Use cost and value evidence to make and revisit decisions, not simply to minimise spend. These are recommended practices; the private workspace's detailed frameworks and thresholds remain local and may have their own approval status.

## Estimate and allocate

- Compare viable options over a stated time horizon and demand scenario. Separate one-off and recurring costs, shared allocations and incremental new spend; do not add overlapping figures twice.
- Record assumptions, units, currency, pricing source and date, and a plausible range. Include implementation, operation, migration and exit where relevant. Mark missing prices or volumes as unknown rather than inventing totals.
- Attribute spend to accountable workloads and owners where the platform supports it. Agree allocation rules and tag keys before enforcing them; see [Azure naming and tagging](azure-naming-and-tagging.md).
- Set budgets, alerts and a response owner appropriate to the workload. Alerts are not guaranteed spending limits; test the actual control and document what happens when it triggers.

## Measure outcomes

- State the expected outcome, a measurable indicator, baseline, target, evidence source and accountable owner where known. Distinguish a proposal from an agreed target.
- Keep financial savings, cost avoidance and non-cash benefits distinct. Do not label capacity or productivity gains as cash savings without evidence that spend actually reduces.
- Compare estimates with measured costs and outcomes after deployment, explain material differences and revisit the decision when assumptions change. Use the [cost and value outline](templates/cost-and-value.md) when helpful.

## AI workloads

- Account for model use, hosting, storage, retrieval, network, licences, evaluation and operations where applicable. Keep shared platform costs and incremental model spend separate.
- Estimate demand, calls, tokens or other billing units, prices and uncertainty. Consider retries, agent loops, model changes and reprocessing. Apply tested quotas, rate limits and alerts proportional to risk; record their limitations.
- Evaluate quality, security and responsible use alongside cost. The cheapest model is not necessarily fit for the task.

For separate technology and AI value assessments, see [technology value and AI value](technology-and-ai-value.md).

Sources: [FinOps Foundation framework](https://www.finops.org/framework/) and private AI workspace [cost and value](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/cost-and-value-standard.md) and [AI cost and value](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/cost-and-value-standard-ai.md) standards.
