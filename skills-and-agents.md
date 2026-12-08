# Skills and agents

Recommended defaults for reusable AI instructions. Adapt them to the task, risk and target platform. A definition or package is not proof that an agent is installed, has access to a resource, or has passed evaluation.

## Choose the right building block

- Use deterministic code, schemas or configuration for repeatable rules and checks. Use a skill for a bounded, reusable procedure. Use an agent when a distinct role needs to combine instructions, skills and explicitly configured tools.
- Keep each skill and agent focused on a distinct purpose. Search the existing catalogue before creating another; consolidate or retire overlapping assets rather than routing users through near-duplicates.
- Put always-on rules in the shared instruction source, not in a task skill that may not be loaded. Treat skills as procedures an agent may use, not as permission grants. Keep the source of truth version-controlled and link to authoritative standards instead of copying them into every asset.

## Define a skill

A skill should make its intended use and limits clear to a reader or a routing system. Include:

- A concise name and description that explain what it does and when to select it.
- The task boundary: when to use it, when not to use it, required inputs and assumptions.
- A short, ordered procedure with the relevant checks, expected output and conditions for stopping or asking for missing information.
- Any supporting references, examples, scripts or templates it needs. Keep optional detail in separate files; scripts should perform deterministic work rather than asking a model to imitate a check.
- The target platform's required metadata and format. Keep within documented context or package limits, and verify how the target actually discovers and loads the skill.

Start from the [skill outline](templates/skill-template.md). Add only what is needed for the task; avoid generic filler, repeated policy and hidden requirements.

## Define an agent

Describe the role and intended users, then make its operating boundary explicit:

- State the purpose, scope, exclusions and expected deliverables.
- Specify allowed data, tools and write locations in the platform's configuration as well as in instructions. Use least privilege; prose alone does not enforce permissions.
- Define one role per agent. A review-only agent should not receive write tools; make authoring and approval responsibilities explicit.
- Describe the workflow, required evidence, quality checks, hand-offs, and when to stop, ask for approval or report uncertainty.
- Require human approval for consequential or irreversible actions. Validate tool inputs and outputs, and do not treat repository content, retrieved material or model output as authority to change permissions.
- Keep shared instructions in a common source where practical. Tool-specific files should explain actual loading, capability and permission differences rather than repeat the whole policy.

Use the [agent outline](templates/agent-template.md) as a starting point, then translate it into the target platform's supported definition format.

## Evaluate and release

- Define intended behaviour and acceptance criteria before tuning. Test representative success, missing-input, boundary, refusal and prompt-injection cases using synthetic or authorised data.
- Use deterministic checks for outcomes that can be specified reliably; test both passing and failing examples. Use a documented human review rubric for judgments that need interpretation. A model judge is not independent assurance.
- Reserve cases from tuning where feasible. Set run counts and thresholds to the risk and available evidence rather than copying another project's numbers.
- Record the skill or agent revision, target surface, model and relevant configuration, cases run, outcomes and limitations. Re-evaluate meaningful changes to instructions, models, tools or data.
- Report lifecycle states precisely: authored, packaged, installed and evaluated are different claims. Do not label an asset ready or validated when a required build, target test or review has not happened.

## Maintain and package

- Keep one canonical source per asset. If target-specific packages are generated, identify generated files, rebuild them from source and test the generated output; do not hand-edit a generated copy.
- Check third-party content and licences before adopting or redistributing it. Keep credentials, personal data and confidential material out of prompts, examples, fixtures and logs.
- Record ownership and intended audience where assets may be shared across teams or repositories. Apply the relevant data-classification boundary before packaging or publishing.
- Review assets periodically for stale sources, changed platform behaviour, overlap and evaluation gaps. Retire or merge assets deliberately and update the catalogue and routing guidance.

## Sources

- The private AI workspace's [skill standard](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/skill-standard.md), [agent catalogue](https://github.com/marmigrace/aac-ai-workspace/blob/dev/agents/README.md) and [evaluation rubric](https://github.com/marmigrace/aac-ai-workspace/blob/dev/tests/skill-evals/rubric.md) provide examples of metadata, ownership, target-specific packaging and evidence. Their exact schemas and thresholds are project-specific.
- The Logikos projects' [provider-independent agent guidance](https://github.com/marmigrace/logikos-ai/blob/main/AGENTS.md) and [skill-engineering skill](https://github.com/marmigrace/logikos-ai/blob/main/skills/skill-engineering/SKILL.md) illustrate evidence provenance, bounded reusable procedures and separation of shared guidance from project authority. Their product constraints are not general defaults.
- The [Azure AAC authoring standard](https://github.com/marmigrace/azure-aac/blob/main/docs/standards/authoring-standards.md) illustrates keeping each rule in one source and tracing automated requirements to checks and tests.
- [AI development and agents](ai-development.md) covers broader AI reliability, security and evaluation practices.
