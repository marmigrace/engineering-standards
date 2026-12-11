# Learning from agent mistakes

How agents and people turn a verified mistake into a lesson that the next session finds and a check enforces, so the same mistake does not need correcting twice. The aim is fewer repeat mistakes, not more records or longer instructions.

**Related:** [agent harness](agent-harness.md) (verify before a pull request), [AI development](ai-development.md#evaluate-before-relying-on-a-change) (evaluation), the [`ai-evaluation`](shared-skills.md) skill, [BL-42](../baseline/index.md#bl-42-deterministic-gates) (deterministic gates) and [BL-63](../baseline/index.md#bl-63-lessons-register) (lessons register, report only).

## When to record a lesson

Record one when a mistake is **verified** and **likely to happen again**:

- a person corrects an agent's output, or has to repeat an instruction;
- a check, test or reviewer finds a defect that an earlier check should have caught;
- an agent claims work is done, verified or sourced when it was not;
- a mistake that already has a lesson happens again.

First decide what kind of event it is. Only the first kind is a lesson. A **changed requirement** updates the issue or the standard. A **new preference** goes in the instruction file or memory it belongs to. An **external failure** (an outage, a blocked host) goes in the pull request or issue. An **ambiguous instruction** goes back to the person as a question. Do not turn every correction into a permanent rule.

## Fix the cause, with the strongest control that fits

Fix the output first. Then choose the first prevention on this list that works, and record why when you stop lower down:

1. A deterministic check or executable constraint, run by the check command.
2. An automated regression test that fails on the old behaviour and passes on the fixed one.
3. A schema or structured-output check.
4. A fix to the tool, script or workflow that caused it.
5. Better retrieval: the right file or source found at the right time.
6. A change to an existing skill.
7. A change to agent instructions (`AGENTS.md`).
8. A lesson in the register with a `review:` control, where a person checks it.

A prompt instruction is the weakest control. Instructions and memory are context that a model may not follow, not enforced configuration ([Claude Code memory](https://code.claude.com/docs/en/memory)). Every line added to an always-loaded file costs context in every session and dilutes the rest ([context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)), so prefer a check and keep instruction files short ([BL-03](../baseline/index.md#bl-03-shared-agent-instructions)).

For behaviour only a model shows, write evaluation cases that cover the original failure and a few variations, and run them more than once ([pass^k](agent-harness.md#measure-reliability-not-one-lucky-run)). One good run is not evidence.

## The lessons register

Each repository that has lessons keeps them in `docs/lessons.toml`, copied from [`templates/lessons.toml`](https://github.com/marmigrace/engineering-standards/blob/main/templates/lessons.toml). A lesson that applies to every repository goes in this repository's [register](https://github.com/marmigrace/engineering-standards/blob/main/docs/lessons.toml). A lesson that names private projects, people or employers goes in the private guide, never here.

| Field | What it holds |
| --- | --- |
| `id`, `title` | `LL-0001`, never reused; what to get right, under 80 characters |
| `status` | `proposed`, `active` or `retired` |
| `scope` | `global`, `repo`, or `skill:`, `tool:` or `agent:` with a name |
| `cause` | `instructions`, `knowledge`, `context`, `judgement`, `tool`, `validation`, `verification` or `external` |
| `recorded`, `what_happened` | the date; expected behaviour, actual behaviour and impact |
| `rule` | one line an agent can follow, at most 200 characters |
| `evidence` | links to the issue, pull request, review or file that shows it |
| `control` | the test or check that enforces it (`path::test_name`), or `review: <why no automated check>` |
| `applies_to` | path globs and keywords used to find it |
| `approved_by` | the person who approved it; active lessons only |
| `recurrences`, `superseded_by`, `retired_reason` | history: each recurrence, and why it was retired |

### Lifecycle

- **Proposed.** Any agent or person may add a lesson as `proposed`, in the pull request that fixes the mistake or through intake. A proposed lesson is an observation, not a rule: `--find` does not return it as guidance.
- **Active.** A person approves it in a reviewed pull request by setting `status = "active"` and `approved_by`. Its control must exist. An agent never sets either field itself.
- **Recurred.** When the mistake happens again, add the date and link to `recurrences` of the same lesson, find out why the control missed it and strengthen the control. Do not open a second lesson for the same mistake.
- **Retired.** When a lesson no longer applies, set `status = "retired"` with `superseded_by` or `retired_reason`. Keep the entry: history is not deleted.

Self-written memory is an attack surface: content an agent reads can plant false "lessons" that steer later sessions ([OWASP ASI06 memory and context poisoning](https://genai.owasp.org/agentic-applications-2026/asi06-memory-context-poisoning/)). The register lives in Git, a person approves each active lesson and the check rejects hidden characters, so a lesson cannot become guidance without review.

## Before and after a task

- **Before.** Look up the lessons for the files or topic you will touch: `python3 scripts/check_lessons.py --find <path or word>`. It prints only active lessons, with the rule and its control. Read the full entry only when one applies.
- **After.** Report each verification step as **pass**, **fail**, **blocked**, **not run** or **not applicable** ([agent harness](agent-harness.md#verify-before-a-pull-request)). Only pass is pass. If the work uncovered a repeatable mistake, propose a lesson in the same pull request.

## What is enforced and what is advisory

| Control | Enforcement point | Type |
| --- | --- | --- |
| Register is well formed: fields, IDs, causes, scope, lengths, no hidden characters | `scripts/check_lessons.py`, run by `scripts/check.py` locally and in CI; in other repositories the [baseline Action](../delivery/baseline-action.md) reports it as BL-63 | Enforced here; report only elsewhere until BL-63 is blocking |
| An active lesson records who approved it, and a proposed one cannot claim approval | `scripts/check_lessons.py` | Enforced (the field) |
| A person, not the agent, approves an active lesson | Pull request required to change `main`, and only the owner merges | Enforced by repository rules; `approved_by` records it |
| An active lesson's test or check exists | `scripts/check_lessons.py` resolves `path::test_name` | Enforced |
| The control still passes | The check command runs the tests | Enforced |
| Agents look up lessons before a task | [Start here](../start-here.md) and the `work-an-issue` skill | Advisory |
| A mistake is recorded when it happens | The agent's judgement and the reviewer | Advisory |
| A recurrence updates the existing lesson | Review of the pull request | Advisory |

Measure with what the register already holds: the number of active lessons, how many have an automated control, and how many recurred. `check_lessons.py` prints all three. Rates such as first-pass acceptance or corrections per task need data that is not collected today; do not report them as measured.

## Keep it small

- Retire lessons that a check now enforces so well that the rule adds nothing, and merge near-duplicates. Fewer, sharper lessons beat a long list.
- Do not add a lesson, a skill or an instruction for a one-off.
- Stop improving when the check passes and the cost of more work outweighs the likely benefit.

## Sources

- Google SRE book, [Postmortem culture: learning from failure](https://sre.google/sre-book/postmortem-culture/): blameless review, preventive actions, a shared repository of past incidents and "no postmortem left unreviewed".
- Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents): context as a finite resource, structured note-taking and just-in-time retrieval.
- Claude Code, [How Claude remembers your project](https://code.claude.com/docs/en/memory): instruction files and memory are context, not enforced configuration; use hooks or checks to enforce.
- OWASP, [ASI06 memory and context poisoning](https://genai.owasp.org/agentic-applications-2026/asi06-memory-context-poisoning/) in the Top 10 for Agentic Applications 2026.
- NIST, [AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework): measure and manage risks continually, with human oversight.
