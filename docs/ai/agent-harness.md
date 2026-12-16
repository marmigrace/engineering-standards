# Agent harness: verify, measure and lock down

How to check an AI agent's work before it lands, measure whether the agent is reliable, and keep its configuration safe. It adapts ideas from the [ECC agent harness](https://github.com/affaan-m/ECC/tree/4adeee6732a12d1540f49a4d50a38ce8c97f9a53) (MIT) without installing it. Use the parts that fit the repository and its risk.

**Baseline controls:** [BL-40](../baseline/index.md#bl-40-evaluate-before-changing), [BL-42](../baseline/index.md#bl-42-deterministic-gates), [BL-44](../baseline/index.md#bl-44-agent-rules-in-configuration) and BL-46 to BL-48 in the [AI tier](../baseline/index.md#ai-repositories-with-model-driven-features-or-agent-tooling).

## Verify before a pull request

An agent says a change is done only after the repository's own checks say so. Run them in this order and stop at the first failure:

1. **Build.** The project builds from a clean checkout.
2. **Types and lint.** The project's type checker and linter pass.
3. **Tests.** The full suite passes. New behaviour has a test that failed before the change.
4. **Security.** `python3 scripts/check.py` passes, including the [baseline](../baseline/index.md) secret and supply-chain checks.
5. **Diff review.** Read the whole diff. Remove debug output, unrelated edits and anything the task did not ask for. Running `/code-review` in a terminal session adds a review by a fresh subagent that has not seen your conversation. Run it on the final commit. It uses your plan's usage and is a self-check: it does not replace the independent reviewer or the owner's approval ([local review](https://code.claude.com/docs/en/code-review-local)).

Put steps 1 to 4 in `scripts/check.py` so one command runs them all, locally and in CI. End the pull request with a short report: each step, its command, and pass, fail, blocked, not run or not applicable. Only pass is pass: a step that was blocked or not run is reported as such, never as passed, and the change is not described as verified while any required step is not a pass. When a step catches a mistake that could recur, record it as a [lesson](learning-from-mistakes.md).

## Measure reliability, not one lucky run

A model can pass a case once and fail it the next time. Run each evaluation case several times (k) and record both numbers:

- **pass@k:** the chance that at least one of k runs passes. Use it when a person picks the best of several drafts.
- **pass^k:** the chance that all k runs pass ([τ-bench](https://arxiv.org/abs/2406.12045)). Use it for anything an agent does unattended, such as a review gate or a scheduled job.

pass^k falls quickly as k grows, so a skill with 80% pass@1 may pass all of 5 runs much less often. Choose k and the threshold by risk and cost, record them with the results, and compare like with like when a prompt, model or skill changes. Grade with code wherever the outcome can be checked by code; keep model graders for judgement and say which grader produced each score. Write cases and results in the [evaluation contract](evaluation-contract.md) format so runs compare like with like.

## Check agent configuration

Agent configuration is code that runs with the agent's permissions, so it gets the same checks as code. [`check_baseline.py`](https://github.com/marmigrace/engineering-standards/blob/main/scripts/check_baseline.py) checks three things deterministically:

| Control | Finds | Fix |
| --- | --- | --- |
| BL-46 Pinned MCP servers | `npx`, `bunx`, `pnpx`, `uvx` or `pipx` servers without an exact version, and container servers without a digest, in `.mcp.json`, `mcp.json`, `.vscode/mcp.json` or `.cursor/mcp.json` | Pin `name@1.2.3`, `name==1.2.3` or `image@sha256:…`. Remote (`url`) servers, other launchers such as `deno run` or `go run`, and servers declared in other files (such as `.claude/settings.json`, `.codex/config.toml` or `.gemini/settings.json`) are not checked, so review those by hand |
| BL-47 No hidden characters | Zero-width, bidirectional and Unicode tag characters in `AGENTS.md`, `CLAUDE.md`, skills, agents, prompts and `.claude/` settings | Delete them. A reviewer cannot see them, but a model reads them |
| BL-48 Valid, single-source skills | `SKILL.md` without front matter, a `name` that breaks the [Agent Skills rules](https://agentskills.io/specification) or does not match its folder, a missing or over-long description, and the same skill copied into two skill folders with different content | Fix the metadata. Keep one copy and link the other, for example `.claude/skills/x -> ../../skills/x` |

A dedicated agent-configuration scanner, such as ECC's AgentShield, can add checks for risky hooks and permissions. Treat it as a new dependency: pin an exact version, run it in CI with a read-only token and no secrets, and record a decision before you add it to a shared baseline.

## Shared MCP catalogue

This catalogue is an inventory to review, not a list of approved or enabled servers. A repository owner decides which entries are needed and records the reviewed version or endpoint, tools, identity, data destination and permissions. A private layer may add restrictions; a project may be stricter. Neither the catalogue nor a configuration file grants access or overrides an existing deny rule.

| Capability | Source or provider | Review before use |
| --- | --- | --- |
| Microsoft Learn | [Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) | Review the endpoint, named tools and what data queries may send to Microsoft. |
| GitHub | [GitHub MCP server](https://github.com/github/github-mcp-server); also built into Copilot cloud agent | Verify the actual tool set, repository scope and token permissions. Do not assume every client or installation is read-only. |
| Azure | [Microsoft MCP servers](https://github.com/microsoft/mcp) | Review the server version, Azure identity, resource scope and enabled tools; read and write capabilities differ. |
| GitKraken | [GitLens extension](https://marketplace.visualstudio.com/items?itemName=eamodio.gitlens) or a separately reviewed provider | Identify the installed provider, version, tools and repository access. Do not assume all tools are read-only. |
| Pylance | [Pylance extension](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance) | Verify the extension version, supported client and workspace access. |
| Computer use | Host-provided; identify the actual provider | Review screen, input, application and network access. Availability and controls depend on the host. |

Listing a server here does not install it or approve its use. For each selected server, follow the [workspace readiness review](../delivery/starter-setup.md#assistants-skills-and-mcp), including a harmless read and an unauthorised-operation denial in a synthetic environment. Keep unknown or unreviewed servers disabled. An extension-provided server is not necessarily available to another client.

### Inherit and verify

1. Review this catalogue and record the full commit SHA of this standard in the consuming repository. A private layer can pin the same public commit and add its own restrictions at a separate pinned commit.
2. Select only servers and tools permitted by both the inherited policy and the project's own policy. Record the decision, endpoint or pinned implementation, identity scope and permitted data. More restrictive project rules win; an exception needs the relevant owner's approval.
3. Configure each supported client using its own documented format. Keep credentials in the appropriate secret store, not in this catalogue, a repository file or a copied configuration. Do not automatically start servers or widen access when updating a pin.
4. Check the effective configuration in each target environment and record the observed server, tool names, identity scope, harmless read and denied action. A pin or a passing configuration check alone does not prove a running connection or authorisation.

For example, from a consuming repository beside a reviewed clone of this standard, inspect the catalogue at an exact commit. Replace `REVIEWED_COMMIT` with the recorded full SHA; the command fails if the commit or file is unavailable.

```sh
git -C ../engineering-standards cat-file -e REVIEWED_COMMIT:docs/ai/agent-harness.md
git -C ../engineering-standards show REVIEWED_COMMIT:docs/ai/agent-harness.md | grep -Fx '## Shared MCP catalogue'
git -C ../engineering-standards show REVIEWED_COMMIT:docs/ai/agent-harness.md
```

Compare the selected server and tools with that reviewed catalogue and the project's stricter policy before configuring a client. This is a manual adoption example: Git does not apply the catalogue, and these commands do not configure or test an MCP server. Review pin updates and repeat the checks. If the commit, approval or effective permissions cannot be verified, do not enable the server.

### Client destinations

| Client | Configuration and verification |
| --- | --- |
| VS Code with the Copilot harness | Use the supported [Copilot MCP configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration): user scope for personal use or workspace-root `.mcp.json` for a shared workspace. Existing editor-managed configurations have different formats; verify the active harness and whether they are forwarded. |
| Claude Code | Use [Claude Code MCP configuration](https://code.claude.com/docs/en/mcp): `.mcp.json` for a project or user scope for personal use. Project trust and approval still apply. |
| GitHub Copilot cloud agent | A repository administrator uses [GitHub repository MCP settings](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers), with named tools. These settings are separate from local files, and configured tools can run autonomously. Check the current built-in tools and effective token scope. |

The client-specific settings are reviewed adapters, not automatic inheritance. A supported format in one client is not proof another client reads it, and local editor extensions are not automatically available in cloud sessions. No setup here changes live settings.

## Minimum safety bar for an agent

Use this list when you design or review an agent that reads untrusted content or can write. It extends [AI development and agents](ai-development.md#agent-instructions-and-security).

- [ ] **Separate identity.** The agent uses its own account or token, not a person's, with only the scopes the task needs.
- [ ] **Isolation.** Untrusted work runs in a container, sandbox or disposable environment with no production credentials.
- [ ] **Least agency.** Allowed tools and write paths are set in configuration ([BL-44](../baseline/index.md#bl-44-agent-rules-in-configuration)). Merges, deletes, payments, messages and spending need a person's approval. Deny rules and hooks are guardrails that Claude Code applies, not a security boundary: they match command text and built-in tools, so another route to the same file or command can bypass them. For unattended runs or untrusted input, add the [sandbox](https://code.claude.com/docs/en/sandboxing) for operating-system-level limits, and rely on server-side rules such as branch protection for merges ([permissions](https://code.claude.com/docs/en/permissions)).
- [ ] **Egress.** An agent session must not combine private data, untrusted content and a way to communicate outwards (the "lethal trifecta"). If an agent reads untrusted content and can see private data, give it no unrestricted network access, URL fetching or message-sending tool; allow-list destinations instead. Filtering inputs does not make the combination safe ([Simon Willison, June 2025](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)).
- [ ] **Clean inputs.** Hidden characters and HTML comments are removed or flagged in files, pages and attachments the agent reads.
- [ ] **Logs.** Tool calls and their results are recorded where a person can review them, without secrets.
- [ ] **Kill switch.** A person can stop the agent and revoke its token in one step, and knows how.
- [ ] **Memory hygiene.** Anything the agent saves for later sessions is reviewable, scoped to one project and free of secrets.

### Sandbox and permission modes

- Turn on Bash sandboxing with `/sandbox` for work on a developer machine. It is off until enabled, and it limits where shell commands can write and which hosts they reach ([sandboxing](https://code.claude.com/docs/en/sandboxing)).
- The sandbox is not a security boundary. A malicious repository can get a command rerun outside it. It also does not cover the built-in Read, Edit and Write tools, command hooks or local MCP servers. For untrusted input, use a container or virtual machine.
- Do not use `--dangerously-skip-permissions` or `bypassPermissions` mode. The official page limits it to isolated containers and VMs, and this standard does not adopt it as a workflow ([permission modes](https://code.claude.com/docs/en/permission-modes)). Deny rules still apply in every mode, so keep them.

### Optional formatter hook

A `PostToolUse` hook can run a deterministic formatter after each edit, so formatting never depends on the model remembering. It is optional: add it only if the project already uses the formatter. The example is the official one, with Prettier; swap in the project's own formatter ([hooks guide](https://code.claude.com/docs/en/hooks-guide)).

```json
"hooks": {
  "PostToolUse": [
    {
      "matcher": "Edit|Write",
      "hooks": [
        { "type": "command", "command": "f=$(jq -r '.tool_input.file_path') && npx prettier --write --ignore-unknown \"$f\"" }
      ]
    }
  ]
}
```

It needs `jq` and the formatter on the machine. Hooks run outside the sandbox with your access, so review one like code. Merge it into the existing `hooks` object of `.claude/settings.json`, next to the `Stop` hook in the [settings template](https://github.com/marmigrace/engineering-standards/blob/main/templates/repo/claude-settings.json).

## Decide go or no-go with structured disagreement

For a gate decision, such as a release, a design approval or adopting a tool, ask for the case from several fixed viewpoints before choosing, rather than one balanced answer. A useful set is four voices:

- **Advocate:** the strongest case for going ahead, with evidence.
- **Sceptic:** what fails, what it costs and what is irreversible.
- **Operator:** who runs it, how it breaks at 2 am and how it is rolled back.
- **User:** what the person affected gains or loses.

Each voice must cite evidence or say it has none. A person decides and records the reason, and the dissent that lost. The voices are prompts, not independent reviewers: a model arguing with itself is not an independent check, so keep deterministic gates and human approval for the decision itself.

## Keep sessions focused

- Load only the skills a repository needs. Dozens of overlapping skills and agents compete for the same context and make routing less predictable. Remove or merge near-duplicates rather than adding another.
- Start a new session for each unrelated task (`/clear`). The next task then does not carry the last one's history ([best practices](https://code.claude.com/docs/en/best-practices)).
- If a correction has failed twice, do not try a third in the same conversation. Clear it and write one better prompt that includes what you learned ([best practices](https://code.claude.com/docs/en/best-practices)). To undo a wrong turn, use `/rewind` to roll the code, the conversation or both back to an earlier prompt, and summarise part of the conversation when it has gone stale. `/rewind` does not restore a file that only Bash commands changed; use version control for that ([checkpointing](https://code.claude.com/docs/en/checkpointing)).
- Compact with a stated focus (`/compact keep the API changes and the test commands`) at the end of a phase (research, plan, build, verify), not mid-task. Write the state to the repository's handover file first, so the next session starts from the record rather than a summary.
- Send noisy work, such as reading many files or long logs, to a subagent so only its summary returns. Each subagent costs extra tokens, so use one when the output would otherwise crowd the session.

### Keep instruction files short

Aim for under 200 lines per `CLAUDE.md` or `AGENTS.md`; longer files use more context and reduce adherence. This repository's baseline check (BL-03) already caps `AGENTS.md` at 150 lines. Move rules that matter for only part of the codebase into `.claude/rules/*.md` files, one topic each. Add `paths:` frontmatter with glob patterns so a rule loads only when Claude works on matching files. Imports do not reduce the cost, because imported files load with the file that imports them. Run `/context` in a session to confirm what loaded ([memory](https://code.claude.com/docs/en/memory)).

For testing assistant and MCP discovery, permissions and local development recovery in a real workspace, see [Engineering workspace readiness](../delivery/starter-setup.md#engineering-workspace-readiness). A configuration check does not establish operational readiness.

## Sources

- [affaan-m/ECC](https://github.com/affaan-m/ECC/tree/4adeee6732a12d1540f49a4d50a38ce8c97f9a53) at commit `4adeee6` (MIT): the verification-loop, eval-harness, mcp-dependency-review, security-scan and council skills and the agentic security guide. Ideas adapted; no code or text copied.
- Yao and others, [τ-bench: a benchmark for tool-agent-user interaction in real-world domains](https://arxiv.org/abs/2406.12045) (2024): the pass^k metric.
- Claude Code documentation, read 2026-12-16: [memory](https://code.claude.com/docs/en/memory), [best practices](https://code.claude.com/docs/en/best-practices), [sandboxing](https://code.claude.com/docs/en/sandboxing), [permission modes](https://code.claude.com/docs/en/permission-modes), [hooks guide](https://code.claude.com/docs/en/hooks-guide), [local code review](https://code.claude.com/docs/en/code-review-local), [checkpointing](https://code.claude.com/docs/en/checkpointing) and [skills](https://code.claude.com/docs/en/skills).
- [Agent Skills specification](https://agentskills.io/specification): `SKILL.md` name and description rules, read 2026-12-09.
- [OWASP Top 10 for LLM applications](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications): prompt injection and excessive agency.
