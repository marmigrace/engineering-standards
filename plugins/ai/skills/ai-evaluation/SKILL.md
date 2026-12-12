---
name: ai-evaluation
description: Plan or review an evaluation of AI prompts, agents or model-driven features, including safety and regression cases.
---

# AI evaluation

1. Define the intended behaviour, risk, acceptance criteria and evidence to retain.
2. Choose representative normal, boundary, missing-information and adversarial cases. Use authorised or synthetic data and reserve cases for checking generalisation.
3. Prefer deterministic checks where they can reliably verify the result; test each check with passing and failing examples. Use a documented human or model-assisted rubric for judgments that cannot be checked this way, and keep its scores in a separate `eval-judgement/1` file that never changes the deterministic result.
4. Run each case k times and report pass@k (at least one run passed) and pass^k (every run passed). Use pass^k for anything that runs unattended. Record k, the threshold and why they fit the risk and budget.
5. Record the model and version, surface, relevant configuration, cases, outcomes and limitations. Write the cases as an `eval-suite/1` file and keep the `eval-result/1` receipt ([evaluation contract](https://marmigrace.github.io/engineering-standards/ai/evaluation-contract/)). Check a suite offline with `python3 scripts/run_evals.py SUITE --outputs OUTPUTS`, where the repository has it. Give each active lesson a case with its `lesson` ID.
6. Report failures and unrun cases honestly. A model judge or evaluation score alone is not independent approval. Before calling a skill released, meet the [release evidence](https://marmigrace.github.io/engineering-standards/ai/evaluation-contract/#release-evidence).

See [agent harness](https://marmigrace.github.io/engineering-standards/ai/agent-harness/#measure-reliability-not-one-lucky-run) for pass^k.
