---
name: ai-evaluation
description: Plan or review an evaluation of AI prompts, agents or model-driven features, including safety and regression cases.
---

# AI evaluation

1. Define the intended behaviour, risk, acceptance criteria and evidence to retain.
2. Choose representative normal, boundary, missing-information and adversarial cases. Use authorised or synthetic data and reserve cases for checking generalisation.
3. Prefer deterministic checks where they can reliably verify the result; test each check with passing and failing examples. Use a documented human or model-assisted rubric for judgments that cannot be checked this way.
4. Record the model and version, surface, relevant configuration, cases, outcomes and limitations. Choose repetitions and thresholds for the risk and budget.
5. Report failures and unrun cases honestly. A model judge or evaluation score alone is not independent approval.
