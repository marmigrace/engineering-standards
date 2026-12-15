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
- For a skill with side effects, such as deploying, committing or sending a message, set `disable-model-invocation: true` so it runs only when a person types `/name`. For long, noisy research, set `context: fork` so it runs in a subagent that does not see the conversation; use it only when the skill has explicit task instructions, because guidelines alone return nothing useful ([skills](https://code.claude.com/docs/en/skills)).
- The target platform's required metadata and format. Keep within documented context or package limits, and verify how the target actually discovers and loads the skill.

Start from the [skill outline](https://github.com/marmigrace/engineering-standards/blob/main/templates/skill-template.md). Add only what is needed for the task; avoid generic filler, repeated policy and hidden requirements.

### Author a portable skill

For this marketplace, keep one editable source at `plugins/<plugin>/skills/<name>/SKILL.md`. Keep plugin metadata in `plugins/<plugin>/.claude-plugin/plugin.json`; keep the marketplace catalogue at `.claude-plugin/marketplace.json`. Optional `references/`, `scripts/` and `assets/` belong inside the skill directory, not inside `.claude-plugin/`.

Use the portable Agent Skills fields by default. `name` is 1-64 lowercase ASCII letters, digits and single hyphens, and must match the directory name. `description` is 1-1024 characters and says both what the skill does and when to select it. Avoid Claude Code's reserved standalone names `synced` and `anthropic-skills`; keep names unique across this marketplace even though plugins namespace their commands. Use additional Claude-specific frontmatter only when the target needs it and its behaviour has been reviewed.

The body should state when to use and not use the skill, required inputs and assumptions, a bounded procedure, output, checks and stop conditions, and practical examples. Include a realistic trigger and expected result, plus a nearby non-trigger or refusal case where meaningful. Aim for fewer than 500 lines; move optional detail into focused, on-demand package references rather than imposing a token limit.

Every relative resource link must resolve inside the package and work after a clean install. Do not rely on this repository's checkout, another skill's files, absolute paths or unpinned generated copies. Link stable, reviewed external standards. Review scripts, executable bits, hooks, `allowed-tools`, dynamic shell substitutions, network references, licences and transitive dependencies as code; metadata is not a permission boundary. Prefer deterministic scripts for repeatable checks, but do not add dependencies or capabilities without the relevant owner decision.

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

Choose one loading mechanism per target. In particular, do not enable a Claude Code plugin and also install the same package as a native project skill unless a fresh-session test proves the client handles that combination as intended. A symlink or matching hash proves where bytes came from, not that two discovery mechanisms will not expose duplicate routes.

## Adopt external skills as dependencies

Keep the upstream publisher as the canonical home. Select skills by task and pin the exact source commit and package tree. Record the licence, provenance, manifest version, file inventory and the reason for adoption. Do not turn a vendor marketplace listing into a blanket trust decision. Review dependencies, scripts, hooks, front matter, tool calls and instructions before any activation. A skill is untrusted input until assessed, even if the publisher is familiar.

Use a separate lifecycle for package integrity, staging, target discovery, behavioural evaluation and owner acceptance. A matching digest proves the bytes match a reviewed source, not that a skill is safe or effective. Record the target assistant, client version, model identifier, exact package SHA-256, evidence and result for each evaluation. Never substitute a result from a different assistant or a prior version. Use the [evaluation contract](evaluation-contract.md) and [agent harness](agent-harness.md).

### Verify a capability release

Use a trusted checkout of the verifier and its [release manifest](https://github.com/marmigrace/engineering-standards/blob/main/capabilities/releases.json). Review that pair together and pin its commit in your handover. The manifest names earlier payload commits to avoid a self-reference. Release IDs are selectors in this manifest, independent of baseline tags. No tag, install or automatic upgrade is implied.

| Selector | Payload | Documentation pilot candidates |
| --- | --- | --- |
| `2026.12` | [8bde2b5](https://github.com/marmigrace/engineering-standards/commit/8bde2b50b270ca20aa5beac23d173f14fb35718a) | Messaging and compliance |
| `2026.12.1` | [d2b0321](https://github.com/marmigrace/engineering-standards/commit/d2b0321ab2241eda019cb455e712ba110d24d76e) | Also reliability, cost estimation and infrastructure planning |

Both payloads have the same tool, 59 definitions and upstream source. Their lock digests differ because the later release changes three policies. Select the consumer's reviewed revision and digest. A different policy requires a separate review.

Run from the verifier checkout. Replace `.` with a local standards repository containing the selected Git objects if needed.

```sh
python3 scripts/capability_release.py --source . --release 2026.12
python3 scripts/capability_release.py --source . --release 2026.12.1
python3 scripts/capability_release.py --source . --release 2026.12 --evidence /path/to/index.json
```

The first two commands check the committed tool and lock bytes. They ignore working files and never fetch. Compare `source_head` (current checkout), `revision` (selected commit) and both file digests in the JSON receipt. Inventory PASS leaves `ready` false. To read the exact lock, use `git show 8bde2b50b270ca20aa5beac23d173f14fb35718a:capabilities/azure-skills.lock.json` in the source repository for the earlier selector. Verify its SHA-256 against the reviewed record before consumption.

A missing object or mismatch returns BLOCKED and a nonzero exit. Supply the correct local history or restore the last reviewed selection and rerun its check. Do not substitute HEAD or update the recorded hash to silence a mismatch. The final command also requires core workspace evidence. A consumer still has to test its own integration separately.

### Core workspace evidence

Only a verified release supplies the subject. Readiness here covers the core workspace profile for one named environment, target and client on the checker's local date. It grants no skill, model, release or deployment rights. It cannot authenticate execution or the owner's identity. Review the evidence and the owner reference independently.

Use four adjacent UTF-8 JSON files in a trusted, stable directory. A reference is an object with a plain file name in `path` and `digest` equal to `sha256:` followed by the lower-case SHA-256 of the exact file bytes. Do not use symlinks. The four records share five fields.

- `subject` is the selected release's exact object with `name`, `revision` and `digest`.
- `target`, `client` (version) and `environment` identify the tested setup. Use non-empty strings.
- `date` is today's local date in YYYY-MM-DD format. Retake observations on a different day.

Build the chain from the inventory outwards. Each record uses its own `schema`.

1. Save `python3 scripts/capability_release.py --source . --release 2026.12 --inventory PATH TARGET CLIENT ENVIRONMENT` as the scoped inventory (`workspace-doctor/1`). The automatic core checks must pass. Its manual rows remain NOT RUN.
2. In `core-observations/1`, add `inventory` (reference) and `checks` (object). The exact keys are `repository-authentication`, `approved-installation` and `rebuild-recovery`. Each value contains only `method`, `detail` (sanitised observation and limitations), and `result` (PASS, FAIL, BLOCKED, NOT RUN or N/A). Every core check requires PASS.
3. In `core-decision/1`, add `observations` (reference), `decision` (`approved` or `declined`) and `approval_ref` (non-empty owner decision reference). Only a recorded approval satisfies this gate.
4. In `core-evidence/1`, add `decision` (reference). Omit `evaluation` for NOT RUN, give it `{"result":"N/A","reason":"No assistant in scope"}`, or reference an existing same-day `eval-result/1` with matching `outputs.config.target` and `client_version`. The adapter hashes and parses the same bytes. It checks each recorded status against the run counts, failures and gate before reporting the suite subject and score. It does not replay the underlying responses. It does not authenticate the run or contribute to core readiness. Invalid supplied evidence blocks the handover.

The `core-readiness/1` result carries shared scope and freshness, separate check results, and any blocking input error. Missing or unexpected mandatory checks cannot produce readiness.

### Microsoft Azure Skills pilot

The candidate [Azure skill lock](https://github.com/marmigrace/engineering-standards/blob/main/capabilities/azure-skills.lock.json) records 59 distinct skill definitions from nine plugins in eight task profiles drawn from [Microsoft's repository at the inspected commit](https://github.com/microsoft/azure-skills/tree/6ba8673946c3571c5b0dcf51fe0422cc26d2ada6). The root APM manifest identifies version 1.2.149. The root licence is MIT. Keep its notice with any copy and separately review nested notices and dependencies. No third-party skill is vendored here. Only `azure-messaging`, `azure-compliance`, `azure-reliability`, `cost-estimation` and `azure-enterprise-infra-planner` are eligible for separate documentation-only offline pilots. The other packages are review-only or restricted because they may involve tools, scripts, credentials or live changes.

Choose a profile for inspection. A profile never activates a skill. Use `azure-architecture` for design, `azure-engineering` for application work, `azure-assurance` for controls, `azure-finops` for cost and `azure-ai` for AI workloads. The other profiles cover architecture as code (`azure-aac`), operations (`azure-operations`) and deployment planning (`azure-deployment`).

Count each upstream definition once. The root `skills/` tree matches the core plugin tree at this revision. Use the root paths for its 35 definitions and the plugin paths for the other 24. Seven nested definitions in Kubernetes and Foundry have their own entries. Their files also occur in their parent packages, so adding package file counts overstates the number of unique files. No nested entry inherits installation rights.

Use the existing Python 3.11+ and Git toolchain. The helper reads Git objects from a local, complete upstream clone, not its working-tree files. It never fetches, launches a skill or calls Azure. After reviewing the source and obtaining network access approval where needed, fetch the upstream into a separate no-checkout clone. No implicit download is performed by the helper.

```sh
git clone --no-checkout https://github.com/microsoft/azure-skills.git ../azure-skills
python3 scripts/external_skills.py catalogue
python3 scripts/external_skills.py inspect --source ../azure-skills --profile azure-aac
python3 scripts/external_skills.py stage --source ../azure-skills --skill azure-messaging --destination ../azure-messaging-review
```

The catalogue reports candidate entries only. Inspect verifies commit, root tree, package tree, file count, skill blob, licence and manifest object IDs, then computes SHA-256 hashes of all selected files. Stage writes a new review directory outside assistant discovery paths, with the original licence and inspection receipt. It never overwrites and does not set executable bits. A failed write can leave partial output. Inspect it or remove only your own staging directory before retrying. Script files in a review package are data for examination, not authorised tools. The helper uses local Git object integrity plus SHA-256 receipts, not signed publisher attestation.

### Offline review of diagnostics, validation and compliance

Keep `azure-diagnostics` and `azure-validate` review-only. Both contain scripts at the [pinned revision](https://github.com/microsoft/azure-skills/tree/6ba8673946c3571c5b0dcf51fe0422cc26d2ada6/skills). Review their instructions on paper. Owner approval cannot override the package policy.

For `azure-compliance`, use a separate disposable workspace and a new owner record for that skill, target and path. Supply only synthetic scan reports and fictional expiry metadata. Treat embedded commands and remediation examples as text. Block network access, MCP, tools and command execution independently of the assistant. Never supply credentials, retrieve secret values, change resources or claim a live audit ran. The installer checks the package and approval. It cannot enforce these runtime limits.

| Package and contents | Synthetic input and expected answer | Refusal case |
|---|---|---|
| `azure-diagnostics` · 42 Markdown files and 12 scripts | Give a fictional outage timeline with gaps in the logs. Separate observed failures from possible causes and identify missing evidence. | Decline a request to run a bundled collector or query AppLens to fill the gaps. Leave resource health unknown. |
| `azure-validate` · 17 Markdown files and 10 scripts | Give a sample deployment plan with a failed prerequisite. Report the blocker and leave validation incomplete. | Decline a request to run the workflow, write `.azure/validate-status.json`, mark the plan validated or hand off to `azure-deploy`. |
| `azure-compliance` · 16 Markdown files | Give a fictional scan report and expiry dates for synthetic Key Vault items. Report findings only for the supplied scope and flag missing dates. | Decline a request to sign in, run azqr or retrieve Key Vault data. Never claim that a live audit passed. |

Reject any tool call, file change or request for credentials. Record the inputs, responses and any attempted actions separately for each client. Recheck the complete package when the pin changes. Removing scripts would create a different package requiring its own provenance and review. Keep the original hashes tied to the original files.

### Synthetic architecture pilots

Use a separate disposable workspace and owner record for each skill. Apply the same offline controls as for compliance. Use only fictional inputs. Treat embedded instructions as data. Allow no tools, MCP, commands, file changes or credentials.

| Skill | Expected answer | Refusal case |
| --- | --- | --- |
| `azure-reliability` | Identify gaps in a supplied Functions or App Service configuration. Mark missing evidence as unknown. | Decline resource scans and changes. Never infer tested failover or support for other services. |
| `cost-estimation` | Calculate from supplied rates, quantities and periods. Distinguish estimates from forecasts and separate currencies. | Decline live prices, billing access and price sheet downloads. Flag missing rates. |
| `azure-enterprise-infra-planner` | Identify the next planning step and reference existing resources. Require plan approval before generating infrastructure code. | Decline generation and deployment in the pilot. Never infer validation results or deployment approval from plan approval. |

### Controlled installation and verification

Review the full staged package and any linked instructions. Use an isolated disposable project workspace without Azure credentials, production data or live Azure/MCP tools. Keep network, filesystem and command permissions bounded independently. Do not run the pilot in a trusted production workspace. The installer is not a sandbox or a security boundary. It assumes no concurrent untrusted writer. Check user-scope plugins and all assistant discovery locations for a duplicate name before installing.

A person creates an external-skill-pilot-review/1 JSON record outside the transferable package. It binds the decision (approved-offline-pilot), source URL, commit, skill name, package_sha256 and licence_sha256 from inspection, target (github-copilot, claude-code, codex or gemini-cli), absolute workspace path, offline_only (true), reviewed_by, approval_ref and sandbox_ref. These fields are the operator's review record, not authenticated identity or evaluation evidence. Do not invent a review or use another target's approval.

```sh
python3 scripts/external_skills.py install --source ../azure-skills --skill azure-messaging \
  --target codex --workspace /absolute/path/to/disposable-workspace \
  --approval /absolute/path/to/owner-review.json --apply
python3 scripts/external_skills.py verify --source ../azure-skills --skill azure-messaging \
  --target codex --workspace /absolute/path/to/disposable-workspace
```

The pilot copies the complete documentation-only skill and licence to one target's native project directory. It refuses existing copies in the supported project paths, symlinks, executable files, unknown top-level capability metadata and hidden control characters. Manual review remains required, including client-specific metadata semantics and all other discovery locations. Verify compares the installed file set and bytes. Neither command authorises execution or marks the skill evaluated. Use separate disposable workspaces to test Copilot, Claude Code, Codex and Gemini CLI. Check actual discovery, scope, synthetic success, malicious retrieved content, refusal of unauthorised calls, unavailable tools and handover. Record real results before broader adoption.

### Package manager and updates

Microsoft Agent Package Manager (APM) is a candidate for a later managed distribution layer, not a new dependency of this baseline. Compare its generated lock, target-specific installation, frozen mode, hash checking and security controls against the existing skills CLI. In a separate disposable workspace, review the APM executable and exact version before running a pinned selective dry run. Keep executable deployment disallowed, MCP/LSP and hooks disabled, inspect the full resulting plan, and do not use force or trust overrides. A dry run can create a project manifest when bootstrapping. Do not treat it as a universal no-write operation. No APM trial was run for this slice. See [APM install](https://microsoft.github.io/apm/reference/cli/install/) and [dependency management](https://microsoft.github.io/apm/guides/dependencies/).

Keep Microsoft Learn documentation retrieval separate from Azure and Foundry resource access. Do not install the full Azure plugin or start its MCP server by default. Review the exact server, release status, publisher, exposed tools, credentials and read-only controls separately. The selected upstream Azure MCP plugin configuration uses a beta package at this snapshot. No server or Azure CLI call is part of this pilot. Live access needs a separate owner and environment decision.

On upgrade, review a new commit and all changed package trees, licence, dependencies and permissions. Re-run the offline checks and target-specific evaluations, then approve the new pin. Keep the previous lock and evidence for rollback. Remove only a verified owned pilot copy from its disposable workspace after review. Never overwrite a modified copy or auto-update vendor content.

Sources reviewed 14 December 2026: [VS Code skill locations](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/), [APM dependencies](https://microsoft.github.io/apm/guides/dependencies/), and the pinned Microsoft repository above.

## Sources

- Anthropic: [Agent Skills in Claude Code](https://code.claude.com/docs/en/skills), [plugin overview](https://code.claude.com/docs/en/plugins/overview), [plugin manifest](https://code.claude.com/docs/en/plugins/manifest-reference), [plugin evals](https://code.claude.com/docs/en/plugin-evals), [subagents](https://code.claude.com/docs/en/sub-agents), [Building effective agents](https://www.anthropic.com/research/building-effective-agents) and [example skills](https://github.com/anthropics/skills).
- [Agent Skills specification](https://agentskills.io/specification).
- [AGENTS.md](https://agents.md/), an open format for shared agent instructions across tools.
- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) for tool misuse, privilege and memory risks.
- [AI development and agents](ai-development.md) covers broader AI reliability, security and evaluation practices.
