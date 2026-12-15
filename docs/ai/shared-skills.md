# Shared skills

Each skill has one editable home. Repositories should load that home as a Claude Code plugin rather than editing copies. This page inventories the public packages, says which groups a repository turns on, and defines pinning, drift checks and migration. The authoring rules are in [skills and agents](skills-and-agents.md#author-a-portable-skill).

## Where the skills live

This repository is a public plugin marketplace called `engineering-standards`, defined in [`.claude-plugin/marketplace.json`](https://github.com/marmigrace/engineering-standards/blob/main/.claude-plugin/marketplace.json). It ships two plugins:

| Plugin and version | Canonical package | Package files | Trigger and purpose | Boundary from nearby skills |
| --- | --- | --- | --- | --- |
| `core` 1.3.1 (draft candidate) | `plugins/core/skills/intake/` | `SKILL.md` | Turn a rough request into one testable board issue. | Raises an issue; does not implement an existing one. |
| `core` 1.3.1 (draft candidate) | `plugins/core/skills/work-an-issue/` | `SKILL.md` | Deliver one ready issue as a scoped draft PR. | Implements an existing issue; does not intake or review it. |
| `core` 1.3.1 (draft candidate) | `plugins/core/skills/review-panel/` | `SKILL.md` | Review a change, document, design or repository with selected personas. | Read-only review; fixes are separate work. |
| `core` 1.3.1 (draft candidate) | `plugins/core/skills/repo-sweep/` | `SKILL.md` | Audit a whole repository and report findings without changing it. | Whole-repository audit; not delivery of one ticket. |
| `core` 1.3.1 (draft candidate) | `plugins/core/skills/draw-diagram/` | `SKILL.md` | Draw, redraw or fix a diagram using the repository's named tools. | Not editing existing draw.io content beyond the request. |
| `ai` 1.1.1 | `plugins/ai/skills/ai-evaluation/` | `SKILL.md` | Plan or review evaluations of prompts, agents and model-driven features. | Defines evaluation work; does not conduct source research. |
| `ai` 1.1.1 | `plugins/ai/skills/research-and-sourcing/` | `SKILL.md` | Research a technical claim or decision and report evidence and uncertainty. | Source-backed research; not a model evaluation. |

The package snapshot and complete file digests are recorded in [`capabilities/shared-skills.lock.json`](https://github.com/marmigrace/engineering-standards/blob/main/capabilities/shared-skills.lock.json). Both plugins declare MIT and the repository's root `LICENSE` applies. The packages contain only `SKILL.md` files at the recorded snapshot, with no bundled scripts, assets, hooks or skill-local references. `draw-diagram` does name a local, pinned CLI for explicit user-directed work; it does not use a hook or frontmatter capability.

A private layer can be a second marketplace with plugins that cannot be public. It adds to these groups and never replaces them. Repositories read this standard first, then the private layer.

## Skill groups by repository type

Every repository that is still worked on turns on the core group. Optional groups depend on the [repository type](../delivery/repository-structure.md).

| Repository type | Groups | Public plugins to turn on |
| --- | --- | --- |
| Every type, level 1 or higher | Core | `core@engineering-standards` |
| AI or agent | Core, AI | `core@engineering-standards`, `ai@engineering-standards` |
| Infrastructure as code | Core, IaC | `core@engineering-standards`. IaC skills come from the private layer |
| Documentation or notes | Core, Docs | `core@engineering-standards`. Writing skills come from the private layer |
| Code | Core | `core@engineering-standards` |
| Legacy, Frozen or Archived (level 0) | None | Nothing. Add the core group when the repository is revived |

The core group also covers writing. Where a private layer exists, its core group adds the writing skills. Every repository with prose turns them on.

A public repository names only this marketplace in its settings. People who also use a private layer turn its plugins on for themselves at user scope.

## Turn the groups on

Add the marketplace and plugins to the repository's `.claude/settings.json`, beside its permission rules and hooks. For an AI or agent repository:

```json
{
  "extraKnownMarketplaces": {
    "engineering-standards": {
      "source": {
        "source": "github",
        "repo": "marmigrace/engineering-standards",
        "ref": "main",
        "sha": "<reviewed-full-40-character-commit-sha>"
      }
    }
  },
  "enabledPlugins": {
    "core@engineering-standards": true,
    "ai@engineering-standards": true
  }
}
```

Replace the `sha` placeholder with the full lowercase SHA of the reviewed marketplace commit before enabling it; do not treat a branch, tag or plugin version alone as an immutable source pin. Leave out `ai@engineering-standards` for other types. The [settings template](https://github.com/marmigrace/engineering-standards/blob/main/templates/repo/claude-settings.json) is a starting point, not a reviewed release pin.

Then, once per clone, install what the file turns on:

```sh
claude plugin install core@engineering-standards --scope project
```

Use project scope for a project-wide setting. A user-scope install is a separate choice and must use the same reviewed marketplace commit. Enabling a plugin in the committed file does not download it. Claude Code also ignores `extraKnownMarketplaces` until you trust the folder ([settings reference](https://code.claude.com/docs/en/settings-reference#extraknownmarketplaces), [plugin loading](https://code.claude.com/docs/en/plugins/loading#enabled-in-project-settings-but-not-installed)). Pick one loading mechanism per target: do not also copy the same skill into `.claude/skills/` when its plugin is enabled.

### Cloud sessions

Cloud sessions on claude.ai do not add the marketplaces a repository declares, and plugins you installed on your own computer do not carry over. To use the groups there, add the marketplace to your claude.ai account under [Customize, Plugins](https://claude.ai/customize/plugins) and start a new session ([install a plugin](https://code.claude.com/docs/en/plugins/install#install-a-plugin), [what carries over](https://code.claude.com/docs/en/cloud-environments#what-carries-over-from-your-setup)).

## Update

Each plugin's `plugin.json` has a `version`. Users stay on a version until it changes, so every change to a skill bumps its plugin's version in the same pull request: patch for wording, minor for a new skill or step, major for a removed or renamed skill. A version is not a source pin: retain the reviewed marketplace commit SHA as well.

To adopt a newer package, review its exact source commit, full package manifest and digest, plugin version, licence, dependencies and behavioural evidence first. Then update the consumer's reviewed `sha` and selected plugin version together. Do not enable `"autoUpdate": true` for a pinned shared marketplace. For an approved update, run `/plugin`, open **Marketplaces**, choose the marketplace and **Update marketplace**, or run `claude plugin update core@engineering-standards` ([keep plugins updated](https://code.claude.com/docs/en/plugins/install#keep-plugins-updated)).

## Add or change a skill

1. Raise the change through intake, like any other work.
2. Decide its home. If it can be shared without names, employers or private details, it goes here. Otherwise it goes in the private layer.
3. Follow the [authoring standard](skills-and-agents.md#author-a-portable-skill) and [skill template](https://github.com/marmigrace/engineering-standards/blob/main/templates/skill-template.md); keep `SKILL.md` and any required resources in `plugins/<plugin>/skills/<name>/`. Use relative links only for resources in that package, so it remains usable outside this checkout.
4. Bump the plugin's `version`. Add a new plugin to `.claude-plugin/marketplace.json` and to the group table above.
5. Inspect the complete package without running it: `python3 scripts/external_skills.py inspect --lock capabilities/shared-skills.lock.json --source . --profile public-core` (or `public-ai`). Run `python3 scripts/check.py` and, with the reviewed Claude Code CLI available, `claude plugin validate .`.
6. A packaged skill is not a released one. To call a skill released, meet the [release evidence](evaluation-contract.md#release-evidence) in the evaluation contract.

## Distribution and migration contract

The source is this public marketplace at the exact reviewed Git commit. Record the marketplace repository and commit, canonical source path, plugin manifest and version, complete file manifest and SHA-256 package digest, target client and version, target path, lifecycle (`candidate`, `active`, `archived` or `retired`) and intended scope (`project` or `user`). Retain the previous reviewed commit and receipt for rollback. A package hash proves byte identity, not safe behaviour or successful routing.

Claude Code consumers use the approved marketplace plugin at project or user scope. Other assistants may use a documented native discovery alias or a generated copy with a source lock and complete directory hash. Never edit a distributed copy; fix the canonical package and regenerate it only after review. Keep upstream vendor packages at their upstream home rather than forking them here. The checked-in `.claude/skills/` symlinks are compatibility aliases for supported Copilot surfaces; they are not an invitation to load both an alias and a Claude plugin in the same target.

Migrate shared skills in this order:

1. **Census:** find active definitions in every supported discovery directory and plugin scope, including user-level installs. Record source, owner, purpose, triggers, licence, version, file manifest, hash and consumers. Distinguish active content from templates, fixtures, archives and generated copies.
2. **Map:** propose keep, move, merge, retire or upstream-reference for each exact path. Compare purpose and behaviour, not filenames alone. Obtain owner/provenance approval before changing public content or paths.
3. **Package and test:** update only the canonical source, pin its plugin version, validate the full package, then install the exact revision in a clean disposable environment. Test discovery, representative trigger and non-trigger cases, coexistence, and refusal behaviour; keep offline checks separate from live-client evidence.
4. **Migrate consumers:** change one consumer at a time. Generate copies only from an approved lock. Verify the complete file set and digest, and ensure the same package is not active through a second loading mechanism.
5. **Retire with evidence:** prove the old copy is no longer active before archiving or retiring the exact reviewed path. Preserve history, licence notices and previous receipts. Never use wildcard cleanup, overwrite a modified copy or infer approval from a move.
6. **Rollback:** restore the previous reviewed lock and consumer selection; verify the old package from its immutable source commit. Do not remove the failed version or claim success until the clean install and target checks pass.

## Check for drift

| Drift | How it is caught |
| --- | --- |
| A plugin in the marketplace has no manifest, a different name or no version | `check.py` (BL-48) in the marketplace repository |
| A package has an escaping or missing relative reference, or contains a symlink | `check.py` (BL-48); the package lock inspector hashes the full directory |
| A skill is copied into another discovery directory or edited after installation | BL-48 checks native skill roots, including `.gemini/skills` where supported. The existing lock-based installer refuses an existing copy; `external_skills.py verify` compares every installed file with the reviewed package and fails on edited or untracked files |
| A skill is active through both a local Claude marketplace plugin and `.claude/skills` | BL-48 compares the project's `enabledPlugins` with local marketplace packages, including directory aliases; user-level and remote marketplace settings still need a target-level check |
| A repository is missing a group for its type, or turns on a plugin from an undeclared marketplace | The `repo-sweep` skill checks `.claude/settings.json` against the table above. The private layer can script the same check |
| A plugin is installed at an old version | `/plugin`, **Installed** tab, or `claude plugin list` |
| The same package is loaded from both a plugin and a native path | Check effective target settings and discovery paths before install, then prove single routing in a fresh target session; offline metadata alone cannot prove client behavior |

## Sources

- Claude Code: [skills](https://code.claude.com/docs/en/skills), [plugin overview](https://code.claude.com/docs/en/plugins/overview), [plugin manifest](https://code.claude.com/docs/en/plugins/manifest-reference), [marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference), [plugin evals](https://code.claude.com/docs/en/plugin-evals), [settings reference](https://code.claude.com/docs/en/settings-reference), [plugin loading](https://code.claude.com/docs/en/plugins/loading) and [install plugins](https://code.claude.com/docs/en/plugins/install).
- [Agent Skills specification](https://agentskills.io/specification) and Anthropic's [skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).
