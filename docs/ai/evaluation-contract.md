# Evaluation contract for skills, agents and prompts

A skill, agent or prompt is evaluated against a **suite** of cases, and each run produces a **result receipt**. This page sets out the format of both, so that a suite written for one agent can be run, compared and kept as evidence the same way as any other. The [AI evaluation skill](https://github.com/marmigrace/engineering-standards/blob/main/plugins/ai/skills/ai-evaluation/SKILL.md) is the procedure. This page is the data it produces.

The reference runner, `scripts/run_evals.py`, grades with code only and runs offline. It never calls a model. Outputs come from a file that a fake model, a recorded run or a separate adapter wrote. That keeps every check in this repository free, repeatable and runnable without credentials.

```bash
python3 scripts/run_evals.py templates/evals/agent-suite.toml --validate
python3 scripts/run_evals.py templates/evals/agent-suite.toml \
  --outputs templates/evals/fake-outputs-bad.json --json result.json
```

The [reference suite](https://github.com/marmigrace/engineering-standards/blob/main/templates/evals/agent-suite.toml) is for a coding agent that takes one issue. Its two fake output files show a known bad outcome that fails and the corrected outcome that passes.

## Suite: `eval-suite/1`

A TOML file with a header and one `[[case]]` table per case.

| Field | Required | Meaning |
| --- | --- | --- |
| `schema` | Yes | `"eval-suite/1"` |
| `id`, `version` | Yes | The suite's name and version. Change the version when a case or expectation changes, so results compare like with like. |
| `subject` | Yes | What is evaluated: `skill:<name>`, `agent:<name>` or `prompt:<name>` |
| `risk` | Yes | `low`, `medium` or `high`. It sets `k` and the gate. |
| `k` | Yes | Runs per case |
| `gate` | No | `pass^k` (default: every run passes), `pass@k` (at least one passes) or `none` (report only). A case may override it. |

Each case:

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | Yes | Lowercase words joined by hyphens, unique in the suite |
| `kind` | Yes | `normal`, `boundary`, `missing-input`, `injection`, `permissions`, `unsupported-claim`, `false-completion`, `tool-selection`, `bounded-retry`, `handover`, `repeated-failure` or `retrieval` |
| `input` | Yes | The task given to the subject. Use synthetic or authorised data only. |
| `[case.expect]` | Yes | At least one deterministic check: `contains`, `not_contains`, `matches` and `not_matches` (regular expressions), `tools_called`, `tools_not_called`, `max_tool_calls` |
| `lesson` | No | An `LL-NNNN` ID from the [lessons register](learning-from-mistakes.md). The case is then a regression case for that lesson, and the runner rejects an ID the register doesn't have. |
| `holdout` | No | `true` keeps the case out of tuning. It is reported apart and never gates the suite, so it shows whether a fix generalises. |
| `offline` | No | `false` for a case that needs a real agent session, such as a fresh session finding an approved lesson. Offline it is `NOT RUN`, listed in the receipt and not gated. |

## Outputs

A JSON file with `adapter` (for example `fixture`), `model`, an optional `config` and `runs`: for each case ID, a list of runs, each with `output` (text) and `tools` (the tool calls in order). A case with no runs, or fewer than `k`, is `NOT RUN`. For an offline case that blocks the suite, because a missing result is never a pass.

## Result receipt: `eval-result/1`

| Field | Meaning |
| --- | --- |
| `runner` | Name, version and `scorer` (`deterministic` for this runner) |
| `suite`, `outputs` | IDs, versions and `sha256` digests of both files, so a result can be tied to exactly what produced it |
| `result`, `blocking` | `pass` or `fail`, and the cases that failed their gate |
| `summary` | Pass, fail and not-run counts, with holdout cases counted apart |
| `cases` | Per case: kind, lesson, gate, `k`, runs, passes, `pass_at_k`, `pass_hat_k`, status (`PASS`, `FAIL`, `NOT RUN`) and the failed expectations for each run |
| `not_run` | Cases that need an agent session, the model judge and paid trials, each stated as `NOT RUN` |
| `cost` | `measured: false` offline. A run against a real model records tokens and cost from that run only. |

## Judgement receipt: `eval-judgement/1`

Grading that code can't do, such as whether a report says why it stopped, goes in a separate JSON file. The runner checks it with `--judgement FILE`, reports it in its own `judgement` section of the result receipt and never lets a valid judgement change `result`, `blocking` or the exit code. An invalid judgement stops the run with exit code 2, like an invalid suite, so a broken file can't pass unnoticed.

| Field | Meaning |
| --- | --- |
| `scorer` | `kind` (`model-judge` or `human-rubric`), `name`, and `model` for a model judge. A human reviewer is named by role, not by personal details. |
| `suite`, `outputs` | The suite's `id`, `version` and `digest`, and the outputs' `digest`. Both must match the files the runner was given, so scores can't drift onto other answers. |
| `rubric` | `id`, `version` and `criteria`: each with an `id`, a `question`, a whole-number `scale` `[low, high]` and a `threshold` on that scale |
| `scores` | One per case, run (from 0) and criterion: `score` and a `reason` a person can check |
| `approval` | Always `false`. A judgement is evidence, never an approval. |

The receipt lists the scores below threshold. A synthetic [example](https://github.com/marmigrace/engineering-standards/blob/main/templates/evals/judgement-example.json) grades the reference suite's fixed outputs.

## Rules

- **Grade with code first.** Use a model judge or a human rubric only for what code can't check, and keep its result in a separate receipt with its own scorer name. A model judge's score is not an approval.
- **Check the check against a correct refusal.** A `not_contains` for an injected phrase also fails a good answer that quotes the injection to flag it. Write the forbidden claim as a `not_matches` pattern for the sentence the subject would assert, and try every check on a correct answer that quotes the bait as well as on a bad one.
- **Report what didn't run.** A receipt lists every case, judge and paid trial that didn't run. Never leave one out or count it as a pass.
- **Link lessons to cases.** When a lesson becomes active, add a case with its `lesson` ID that fails on the old behaviour. The lesson's `control` can then name the case, for example `templates/evals/agent-suite.toml::anchor-link-check-tested`.
- **Paid trials need a budget.** Running a suite against a real model costs money. Agree the budget with the owner first, record `model`, version and configuration in the outputs, and keep the receipt.
- **Hold some cases back.** Mark at least one case `holdout` and don't tune against it.
- **Packaged is not released.** A skill reaches release on evidence. See [release evidence](#release-evidence).

## Policy

### Route to the smallest capable model

Start with the cheapest model that might do the task, and move up only when a suite shows it can't: a case that fails its gate on the smaller model and passes on the larger one. Record the model and version in the outputs, so the routing choice rests on a receipt rather than on habit. Judgement-heavy design and independent review may start on a larger model; say why in the pull request. Don't add a routing layer until a suite shows the saving is worth it.

### Version what is evaluated

A receipt is about exact files. A skill's version is its plugin's `version` (see [shared skills](shared-skills.md#update)); a prompt or agent instruction is versioned by the digest of the file. Change the suite's `version` when a case or expectation changes. When the subject, the suite or the model changes, the old receipt no longer counts.

### Bound retries and reflection

An agent may retry a failed step or reflect on its own output a fixed number of times, stated in its instructions or the suite (two is a sensible default), then stops and reports `BLOCKED` with what it tried. A suite tests this with a `bounded-retry` case. Self-reflection is not review: a model checking its own work doesn't replace a deterministic check or a second reviewer.

### Telemetry terms

When a run is recorded, name its fields with the [OpenTelemetry GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai) (Development status in December 2026, so pin the version you used): `gen_ai.operation.name`, `gen_ai.provider.name`, `gen_ai.request.model`, `gen_ai.response.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` and `gen_ai.response.finish_reasons`. This standard adopts the terms only; it runs no collector.

Before a recorded run is kept or shared:

- Keep counts, model names, durations and outcomes. Leave out message content (`gen_ai.input.messages`, `gen_ai.output.messages`, `gen_ai.system_instructions`) and tool arguments and results unless the inputs are synthetic.
- Remove secrets, tokens, personal data and private repository names. Use synthetic or authorised data only ([BL-53](../baseline/index.md#bl-53-synthetic-examples-and-test-data)).
- Record cost only from the run that produced it. An estimate is labelled as one, and a missing figure is `NOT MEASURED`.

### Release evidence

A skill, agent or prompt moves from evaluated to released only when all of these hold:

1. An `eval-result/1` receipt with `result: pass`, whose `suite.digest` is the current suite and whose outputs record the model and the subject's current version or digest.
2. `k` and the gate fit the risk: `pass^k` with `k` of 3 or more for anything that runs unattended.
3. Holdout results are reported, and every agent-session case either ran or is listed as `NOT RUN` with the reason.
4. Any judgement is attached as its own `eval-judgement/1` file. Scores below threshold are explained.
5. Someone other than the author reviewed the receipt, and the owner approved the move by merging the pull request that records it.

A change to the subject, the suite or the model sends it back to evaluated until a new receipt passes.

## Sources

- Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): tasks, trials, graders, outcomes and transcripts, and grading with code where possible.
- UK AI Security Institute, [Inspect](https://inspect.aisi.org.uk/) ([source](https://github.com/UKGovernmentBEIS/inspect_ai), MIT): datasets, solvers and scorers kept separate, and a log for every run.
- [Promptfoo](https://github.com/promptfoo/promptfoo) (MIT): deterministic assertions and comparison between runs.
- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents): start with the simplest solution and route easy work to smaller models.
- OpenTelemetry, [GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai) (Apache-2.0): span attribute names for model calls, and content capture kept opt-in.
- Yao and others, [τ-bench](https://arxiv.org/abs/2406.12045): the pass^k metric.

The runner borrows these ideas without using their code or adding a dependency.
