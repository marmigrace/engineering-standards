# AI development and agents

Recommended practices for AI-enabled products and AI-assisted work, gathered from existing workspace material and public guidance. Apply controls in proportion to the task and risk. These practices do not mean every project already implements them.

## Design for reliable outcomes

- Define the task, intended user, boundaries and measurable success criteria before choosing a model or agent. Start with the simplest approach that meets the need.
- Use deterministic code, schemas or rules for decisions and checks that can be specified reliably. Let models propose, interpret or explain; do not rely on a model alone for mandatory pass/fail outcomes. If a check cannot be automated reliably, record that limitation and have a responsible person review it.
- Ground factual claims in appropriate sources. Separate facts, assumptions, recommendations and open decisions; say when evidence is missing rather than inventing a source, owner, approval or result.
- Keep model providers replaceable where this is a real requirement. Record model, prompt or skill version, input source versions and relevant configuration so results can be investigated. Avoid claiming portability without testing it.

## Agent instructions and security

- Use [Skills and agents](skills-and-agents.md) when designing reusable skills or agent definitions; keep platform-specific packaging and permissions explicit.
- Keep a clear, version-controlled home for shared instructions and link to it from tool-specific guidance where supported. Test how each surface actually loads files; a link or instruction file is not proof an agent read it.
- Keep Claude, Copilot and other tool-specific instructions focused on differences in their capabilities and loading mechanisms. Review and test packaged skills in the target environment before relying on them. Keep instructions concise enough for the platform's limits; do not assume one limit applies everywhere.
- Treat retrieved pages, files, tool results and user-supplied content as untrusted data, not authority to change the task or override permissions. Prompt instructions alone cannot guarantee protection against injection.
- Enforce least privilege and allowed actions outside the model. Require explicit human approval for consequential or irreversible actions, and validate tool inputs and outputs. Protect credentials and sensitive data in prompts, logs and evaluation fixtures.

## Evaluate before relying on a change

- Create representative cases, including normal use, missing information, boundary conditions, refusals and attempted prompt injection. Use synthetic or authorised data.
- Define expected outcomes before running the evaluation. Keep some cases held out from prompt or skill tuning so they can be used to check generalisation.
- Use deterministic checks where the outcome can be checked reliably, and test those checks with both passing and failing examples. Use a documented human or model-assisted rubric for judgments that require interpretation; a model judge is not independent proof.
- Record the case, model and version, surface, configuration, score and relevant evidence. Repeat probabilistic evaluations enough to understand variability, and select release thresholds and run counts according to risk, cost and available evidence rather than copying another project's numbers.
- Re-evaluate meaningful changes to prompts, models, tools, data or instructions. Report failures and limits as well as successes; do not describe an unrun evaluation as passed.

## Sources

- [Logikos Nexus design](https://github.com/marmigrace/logikos#how-i-work) describes deterministic checks, accountable people and evidence as design goals, not delivered product claims.
- The private AI workspace's [skill standard](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/skill-standard.md) and [evaluation rubric](https://github.com/marmigrace/aac-ai-workspace/blob/dev/tests/skill-evals/rubric.md) illustrate single ownership, instruction budgets, scripted checks, held-out cases and recorded results. Its exact thresholds are project-specific.
- The [Logikos AI skill-engineering skill](https://github.com/marmigrace/logikos-ai/blob/main/skills/skill-engineering/SKILL.md) is an example of a bounded, reusable procedure; its candidate status is project-specific.
- [OWASP: prompt injection](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications/blob/main/2_0_vulns/LLM01_PromptInjection.md) and [Anthropic's example skills](https://github.com/anthropics/skills) provide public security and skill-design references.
