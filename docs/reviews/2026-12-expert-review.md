# Expert review of this repository (December 2026)

Each role on the [expert panel](../baseline/expert-panel.md) reviewed `engineering-standards` at commit `307d7b6` (from before the December 2026 history rewrite, so it no longer resolves) against what practitioners in that role set up. Findings cite the file inspected. **Done** means fixed in the pull request that added this review; **Proposed** needs a decision or later work; **Setting** is for the owner to apply, because this repository never changes its own settings.

## Summary

The written guidance is careful and well sourced, especially on AI, Terraform and forward-deployed work. The gaps were in enforcement: the repository described controls it did not itself apply (no dependency updates, no `.env` ignore rule, no single check command), and the guidance was spread over 25 top-level files with no single "what must every repo have" list. This change adds that list ([repository baseline](../baseline/index.md)), a deterministic checker for it, and a copyable kit.

Evidence for the "before" state: running the new `python3 scripts/check_baseline.py` against `307d7b6` reported 8 findings (BL-04, five BL-05 items, BL-10, BL-11). After this change it reports none.

## Forward-deployed engineer

| Finding | Status |
| --- | --- |
| [forward-deployed-engineering.md](../delivery/forward-deployed-engineering.md) is strong on tool selection and lifecycle status, but nothing could be dropped into a customer repository in minutes | Done: [templates/repo](https://github.com/marmigrace/engineering-standards/blob/main/templates/repo/README.md) kit and adoption steps in the [baseline](../baseline/index.md#adopt-the-baseline-in-a-repository) |
| No runbook or handover template, though the guide asks for both | Proposed: add `templates/runbook.md` and `templates/handover-checklist.md` |
| README lists 20+ guides with no "start here" for an existing repository | Done: README now opens with the baseline |

## AI engineer

| Finding | Status |
| --- | --- |
| [ai-development.md](../ai/ai-development.md) already puts deterministic checks before model judgement, matching Anthropic and NIST guidance | No change |
| Hard rules (never read secrets, never force-push) existed only as instructions; Claude Code docs say rules without exceptions belong in deny rules or hooks | Done: [claude-settings.json](https://github.com/marmigrace/engineering-standards/blob/main/templates/repo/claude-settings.json) template; BL-44. Proposed: add it to this repository as `.claude/settings.json` |
| Agent instructions listed two separate check commands; the docs recommend giving the agent one command that checks its work | Done: `AGENTS.md` now names `python3 scripts/check.py` |
| Only OWASP LLM01 was cited; the OWASP Agentic Top 10 (2026) and model-ID pinning were missing | Done: BL-41 and BL-43, sources in [expert panel](../baseline/expert-panel.md#ai-engineer) |
| Many guides cited a private, employer-linked workspace and other personal repositories as sources | Done: every such link removed and replaced with public sources; see [Generic, personal standard](#generic-personal-standard) |

## Cloud engineer

| Finding | Status |
| --- | --- |
| [terraform-azure.md](../cloud/terraform-azure.md) covers state, lock files and plan review well | No change |
| OIDC for GitHub-to-Azure was implied ("short-lived federated credentials") but not a rule | Done: BL-31 with the Microsoft Learn procedure |
| No rule to create a budget before the first deployment, despite a fixed Azure limit | Done: BL-32 |
| No reusable Terraform CI workflow (fmt, validate, tflint, a scanner) | Proposed: add `templates/repo/.github/workflows/terraform.yml` when the first Azure repository needs it |

## Security engineer

| Finding | Status |
| --- | --- |
| [standards.yml](https://github.com/marmigrace/engineering-standards/blob/main/.github/workflows/standards.yml) already pinned `actions/checkout` to a SHA with read-only permissions | No change |
| `actions/checkout` kept the token in `.git/config` (zizmor "artipacked") | Done: `persist-credentials: false` |
| The pinned checkout was v4; v7.0.1 is current | Done: updated to `3d3c42e5…` (v7.0.1), resolved with `git ls-remote` |
| No dependency update tool (Scorecard "Dependency-Update-Tool", High) | Done: [.github/dependabot.yml](https://github.com/marmigrace/engineering-standards/blob/main/.github/dependabot.yml) for GitHub Actions |
| `.gitignore` did not exclude `.env` files | Done: BL-05 |
| No job timeout, so a hung job could use Actions minutes | Done: `timeout-minutes: 10` |
| No secret scanning. GitHub's push protection docs list public repositories and organisation repositories with GitHub Secret Protection; personal private repositories are not listed | Done: high-confidence pattern scan in BL-06; gitleaks in the kit. Proposed: add the gitleaks and zizmor jobs to this repository's CI |
| No `LICENSE`. Correct for a private repository | Proposed: choose a licence only if the repository becomes public |

## Platform and developer-experience engineer

| Finding | Status |
| --- | --- |
| Link checker has real tests with failing cases | No change |
| No single check command; CI and agents ran two | Done: [scripts/check.py](https://github.com/marmigrace/engineering-standards/blob/main/scripts/check.py), used by CI |
| No `.editorconfig` | Done |
| Standards do not propagate to repositories created from the template | Proposed: tag releases of this repository (`v1.0.0`) so each project records the baseline version it adopted |
| 25 guides at the repository root | Proposed: move guides into `docs/` by theme; a large link change best done on its own |

## Site reliability engineer

| Finding | Status |
| --- | --- |
| No operations guidance: service level objectives, alerts, runbooks or post-incident reviews | Done: Operations tier BL-50 to BL-52. Proposed: runbook and post-incident templates |
| CI has no concurrency control | Not needed here (one fast job); included in the kit's workflow |

## Generic, personal standard

Marmi asked for the standard to carry nothing that ties it to a former or current employer. Changes:

- Removed every link to private or personal repositories from 11 guides, the README and `sources.md`, and replaced them with public sources: Anthropic, OWASP, NIST, Microsoft Learn, AWS, the Australian Government Style Manual, Google's developer style guide, Diátaxis, the C4 model, WCAG and Keep a Changelog.
- Removed workspace-specific rules that had been carried over, such as a mandated diagram font and references to a superseded internal Azure standards history and architecture framework.
- Kept the practices themselves, which are general: deterministic checks before model judgement, editable diagram sources, cost and value evidence, decision records.
- Searched the working tree, all commits, commit messages, pull requests #1, #2 and #4, issue #3 and issue comments for the former employer's name: no matches. Older commits still contain the removed links, and the merged PR #1 description names private repositories. History was kept as it is, by the owner's choice.

## Kit tested in a scratch repository

The kit was copied into an empty repository and run on 2026-12-08:

- `python3 scripts/check.py`: passes.
- `pre-commit run --all-files`: all 8 hooks pass (after the fixes below).
- `zizmor --offline` on the kit workflow, auditor persona: no findings.
- `gitleaks git`: no leaks, in the scratch repository and in this repository's full history (18 commits).
- Negative test: an unpinned action, `permissions: write-all` and a committed `.env.prod` were each caught by `check_baseline.py` (5 findings) and the workflow issues by zizmor.

Fixed as a result: the zizmor hook now runs `--offline` (its online mode needs GitHub API access); Dependabot now waits 7 days before adopting a release (zizmor `dependabot-cooldown`, matching the OpenSSF Concise Guide); kit jobs have names; `check.py` skips unit tests when a project has none (Python's unittest otherwise exits with an error); and the kit now ships its own `AGENTS.md`, `CLAUDE.md` and Copilot instructions, because copying this repository's versions left broken links. The kit's GitHub Actions workflow has been checked statically but not run on GitHub.

## Settings for Marmi to apply

These change repository settings, so they were proposals only. Items 1 to 4 were applied by the owner on 8 December 2026; item 5 is proposed.

1. **Ruleset on `main`** (Settings → Rules → Rulesets): require a pull request (0 approvals, since this is a solo repository), require the `documentation` status check, block force pushes and deletion. Covers BL-13 and Scorecard Branch-Protection.
2. **Dependabot alerts and security updates** (Settings → Code security): enable both. Covers BL-14.
3. **Actions workflow permissions** (Settings → Actions → General): set the default `GITHUB_TOKEN` to read-only. If the allowed-actions policy offers "require actions to be pinned to a full-length commit SHA", enable it.
4. **Template repository** (Settings → General): enable it if not already, as [starter setup](../delivery/starter-setup.md) describes.
5. **Automatically delete head branches** (Settings → General → Pull Requests): tick it. Covers BL-61. Proposed on 9 December 2026, after a sweep found it off in 30 of 36 repositories.
