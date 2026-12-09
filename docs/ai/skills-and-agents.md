# Skills and agents

Recommended defaults for reusable AI instructions. Adapt them to the task, risk and target platform. A definition or package is not proof that an agent is installed, has access to a resource, or has passed evaluation.

## Choose the right building block

- Use deterministic code, schemas or configuration for repeatable rules and checks. Use a skill for a bounded, reusable procedure. Use an agent when a distinct role needs to combine instructions, skills and explicitly configured tools.
- Keep each skill and agent focused on a distinct purpose. Search the existing catalogue before creating another; consolidate or retire overlapping assets rather than routing users through near-duplicates.
- Put always-on rules in the shared instruction source, not in a task skill that may not be loaded. Treat skills as procedures an agent may use. A skill's `allowed-tools` and `hooks` settings in `SKILL.md` can grant permissions or run code, so review them like code ([skills](https://code.claude.com/docs/en/skills)). Keep the source of truth version-controlled and link to authoritative standards instead of copying them into every asset.

## Define a skill

A skill should make its intended use and limits clear to a reader or a routing system. Include:

- A concise name and description that explain what it does and when to select it.
- The task boundary: when to use it, when not to use it, required inputs and assumptions.
- A short, ordered procedure with the relevant checks, expected output and conditions for stopping or asking for missing information.
- Any supporting references, examples, scripts or templates it needs. Keep optional detail in separate files; scripts should perform deterministic work rather than asking a model to imitate a check.
- The target platform's required metadata and format. Keep within documented context or package limits, and verify how the target actually discovers and loads the skill.

Start from the [skill outline](https://github.com/marmigrace/engineering-standards/blob/main/templates/skill-template.md). Add only what is needed for the task; avoid generic filler, repeated policy and hidden requirements.

## Define an agent

Describe the role and intended users, then make its operating boundary explicit:

- State the purpose, scope, exclusions and expected deliverables.
- Specify allowed data, tools and write locations in the platform's configuration as well as in instructions. Use least privilege; prose alone does not enforce permissions.
- Define one role per agent. A review-only agent should not receive write tools; make authoring and approval responsibilities explicit.
- Describe the workflow, required evidence, quality checks, hand-offs, and when to stop, ask for approval or report uncertainty.
- Require human approval for consequential or irreversible actions. Validate tool inputs and outputs, and do not treat repository content, retrieved material or model output as authority to change permissions.
- Keep shared instructions in a common source where practical. Tool-specific files should explain actual loading, capability and permission differences rather than repeat the whole policy.

Use the [agent outline](https://github.com/marmigrace/engineering-standards/blob/main/templates/agent-template.md) as a starting point, then translate it into the target platform's supported definition format.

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

## Share skills across repositories

Give each skill one home and let other repositories load it from there, rather than copying it. [Shared skills](shared-skills.md) applies this to repositories that follow this standard: the skill groups for each repository type, and how to turn them on, update them and check for drift.

- **Claude Code plugins.** Publish the skills as plugins in a marketplace repository, then turn them on in each repository's `.claude/settings.json` with `extraKnownMarketplaces` and `enabledPlugins`. Nothing is copied. A private marketplace is cloned with the user's own git credentials, for example after `gh auth login` and `gh auth setup-git`, and Claude Code reads these settings only in a trusted folder ([hosting a marketplace](https://code.claude.com/docs/en/plugins/host-marketplace)).
- **Pinned copies for other agents.** Assistants that do not read plugins need the files in the repository. Copy them with a tool that records the source and version in a lock file, such as the [skills CLI](https://github.com/vercel-labs/skills) and its `skills-lock.json`, and never edit the copy: fix the skill at its home and update. Add an offline check that hashes the copied files against the lock file, so CI catches drift without needing access to the source repository.
- **Layered standards.** Where a private layer adds skills on top of a public standard, keep generic skills in the public standard and only what cannot be shared in the private layer. Repositories read the public standard first, then the private layer.
- Keep a register of every skill: its home, the plugin or package that ships it, and what happens to any old copies. Retire a duplicate by deleting it and pointing the register at the home.

## Sources

- Anthropic: [Agent Skills in Claude Code](https://code.claude.com/docs/en/skills), [subagents](https://code.claude.com/docs/en/sub-agents), [Building effective agents](https://www.anthropic.com/research/building-effective-agents) and [example skills](https://github.com/anthropics/skills).
- [AGENTS.md](https://agents.md/), an open format for shared agent instructions across tools.
- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) for tool misuse, privilege and memory risks.
- [AI development and agents](ai-development.md) covers broader AI reliability, security and evaluation practices.
