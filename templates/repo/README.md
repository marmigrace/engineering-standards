# Repository baseline kit

Copy these files into a repository to meet the automated items of the [repository baseline](../../docs/baseline/index.md). Lay the repository out by the [repository structure](../../docs/delivery/repository-structure.md) for its type, and start the README from the [README template](../readme-template.md). Copy only what fits and record any exception in `.github/baseline-exceptions.toml` ([exceptions](../../docs/delivery/baseline-action.md#exceptions)).

| File | Copy to | Baseline items |
| --- | --- | --- |
| `scripts/check.py`, `scripts/check_baseline.py`, `scripts/check_diagrams.py`, `scripts/check_lessons.py`, `scripts/check_local_links.py`, `scripts/check_workflows.py` (from this repository's [scripts](../../scripts/check.py)) | `scripts/` | BL-04 to BL-12 checked automatically |
| [.editorconfig](.editorconfig) | repository root | BL-11 |
| [.env.example](.env.example) | repository root, with the project's variable names | BL-05 |
| [.github/dependabot.yml](.github/dependabot.yml) | `.github/` | BL-10 |
| [.github/CODEOWNERS](.github/CODEOWNERS) | `.github/`, when there is more than one owner or a sensitive path | BL-13 |
| [.github/workflows/checks.yml](.github/workflows/checks.yml) | `.github/workflows/` | BL-04, BL-07 to BL-09, BL-22, BL-23 |
| [.pre-commit-config.yaml](.pre-commit-config.yaml) | repository root (optional local hooks) | BL-06, BL-22, BL-23 |
| [claude-settings.json](claude-settings.json) | `.claude/settings.json` | BL-44 |
| [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), [.github/copilot-instructions.md](.github/copilot-instructions.md) | same paths. Fill in the project facts | BL-03 |

Also copy `SECURITY.md`, `.github/PULL_REQUEST_TEMPLATE.md` and the `.gitignore` entries for `.env` and local agent files from the repository root.

## Tested

The kit was run in a scratch repository on 2026-12-08. `check.py`, all pre-commit hooks, zizmor and gitleaks passed, and deliberate mistakes were caught. See the [expert review](../../docs/reviews/2026-12-expert-review.md#kit-tested-in-a-scratch-repository). The workflow has not been run on GitHub itself.

## Before you rely on them

- The workflow's action SHAs were resolved from their release tags on 2026-12-08 with `git ls-remote`. Dependabot proposes updates after that.
- The `secrets` job uses gitleaks-action. Its v3.0.0 README says repositories in a personal account need no licence key and organisation repositories need a free `GITLEAKS_LICENSE` secret. The action itself has not been MIT-licensed since v2. Review its licence before use. In an organisation-owned repository, such as a customer's, either add the key or replace the job with the gitleaks command-line release binary, pinned by version and checked against its published checksum, which needs no key ([gitleaks-action README](https://github.com/gitleaks/gitleaks-action#readme)).
- The `workflow-lint` job runs zizmor without uploading results, because code scanning upload needs GitHub Code Security on private repositories.
- The Claude settings turn on the core [shared skills](../../docs/ai/shared-skills.md) group. Add the groups for the repository's type. The settings also deny reading `.env` and secret files, block force pushes and Terraform apply or destroy, and make Claude Code run `scripts/check.py` before it finishes a turn. Remove the `Stop` hook if the checks are slow. Rule syntax follows [Claude Code permissions](https://code.claude.com/docs/en/permissions).
- Each job costs GitHub Actions minutes on private repositories. Three short jobs per push is usually a few minutes. Drop jobs you do not need.
