# Repository structure

Every repository has the same core layout, plus a small set of folders for its type. A person or an agent opening any repository should find the README, the check command, the decisions and the tests in the same places, without reading a guide first.

**Baseline controls:** [BL-60](../baseline/index.md#bl-60-standard-layout) (layout for the repository's type and one source per document, checked automatically), [BL-15](../baseline/index.md#bl-15-decision-records) (decision records in `docs/adr/`), [BL-17](../baseline/index.md#bl-17-no-captures-dumps-or-build-output) (no committed build output) and [BL-19](../baseline/index.md#bl-19-lifecycle-state) (lifecycle state).

## Pick the repository type

Each repository is one of five types. State the type and [conformance level](#conformance-levels) under Project facts in `AGENTS.md` (`Repository type: Code, level 1`), and use the matching tiers in the [baseline Action](baseline-action.md).

| Type | What it holds | Baseline tiers |
| --- | --- | --- |
| **Code** | A library, service, CLI or web app | Core, Code (and Ops once people depend on it) |
| **Infrastructure as code** | Terraform, Terragrunt or Bicep that deploys cloud resources | Core, Cloud (and Code for its scripts) |
| **AI or agent** | Model-driven features, agents, skills, prompts or evaluations | Core, Code, AI |
| **Documentation or notes** | Guides, notes, study material, a profile or a docs site | Core |
| **Legacy** | Code kept for reference: lifecycle Frozen or Archived | Core |

A repository that is two types, such as an AI service with its own infrastructure, uses both layouts side by side: `src/`, `evals/` and `infra/` can sit together.

## Conformance levels

The layouts below are the target. How far a repository must go depends on its lifecycle state, so a legacy repository gets the same outer shell at once and modernises only when someone works on it.

| Level | Applies to | Must have | Typical effort |
| --- | --- | --- | --- |
| **0: Retired** | Frozen or Archived | The [legacy minimum](#legacy-frozen-or-archived): status line with date, `SECURITY.md`, `AGENTS.md`, `.gitignore`, the check command, and no build output, secrets, real data or scheduled workflows. Archived repositories also use GitHub's archive setting. | Under an hour |
| **1: Standard shell** | Every Active or Maintained repository, old or new | The [common core](#the-common-core-every-repository), the [entry-point contract](#entry-point-contract), `AGENTS.md` with its do-not-touch list, a clean Core baseline report and a README that passes BL-19 and BL-59. | Two to four hours |
| **2: Modernising** | A legacy repository revived for new work | Level 1, plus characterisation tests around the entry points before any change to behaviour, a reproducible build (dev container or container), [diff coverage](testing-strategy.md) of at least 75% on changed lines, upgrades in their own pull requests and new capability built beside the old code ([Strangler Fig](repository-lifecycle.md#modernise-in-small-reversible-steps)). | Ongoing, per issue |
| **3: Golden path** | New repositories | The full layout for the type from the first commit, created from this [template repository](starter-setup.md), with contracts (BL-58), a threat model (BL-26) and, for AI, a system card (BL-49) before anyone else relies on it. | Built in |

A repository records its level beside its type in `AGENTS.md`. Moving up a level is ordinary issue work. Moving down (Active to Frozen) is a lifecycle change and follows [repository lifecycle](repository-lifecycle.md).

## Entry-point contract

Every repository at level 1 or above answers the same three questions, whatever its language or age. `AGENTS.md` lists the commands under **Commands** and the README shows them under Getting started and Checks.

| Command | What it does | Default |
| --- | --- | --- |
| **Setup** | Installs dependencies and local hooks on a clean machine | The stack's own command (`uv sync`, `npm ci`, `mvn -q verify -DskipTests`) or `scripts/setup.sh`. Say "none" for a documentation repository |
| **Check** | Everything CI runs: format, lint, type check, tests, scanners and the baseline | `python3 scripts/check.py` ([BL-04](../baseline/index.md#bl-04-one-check-command)) |
| **Test** | The fast test suite alone, for the edit-test loop | `pytest -q`, `npm test`, `mvn -q test`. The check command runs it too |

A `Makefile` with `setup`, `check` and `test` targets is a fine wrapper where `make` is available, but it is not required. `scripts/check.py` already runs the same way on Linux, macOS and Windows. A stack that already has its own entry point can use it instead, as long as it is named `check`: a Makefile or justfile target, a Taskfile task or a `package.json` script. CI calls the same command. Agents run the check command before they push and say what it showed.

## The common core: every repository

```text
.
├── README.md                 # front door: see the README standard
├── LICENSE                   # public repositories (BL-54)
├── SECURITY.md               # private reporting route (BL-02)
├── AGENTS.md                 # shared agent instructions, Start here block (BL-03)
├── CLAUDE.md                 # points to AGENTS.md
├── CONTRIBUTING.md           # when outsiders can contribute; otherwise README links Start here
├── CHANGELOG.md              # once the project publishes releases (BL-29)
├── .editorconfig             # BL-11
├── .gitattributes            # line endings, generated and binary files
├── .gitignore                # local secrets and build output (BL-05, BL-17)
├── .github/
│   ├── workflows/            # CI runs the check command
│   ├── ISSUE_TEMPLATE/
│   ├── PULL_REQUEST_TEMPLATE.md
│   ├── copilot-instructions.md   # points to AGENTS.md
│   ├── dependabot.yml        # BL-10
│   ├── CODEOWNERS            # when there is more than one owner or a sensitive path
│   └── baseline-exceptions.toml  # only when there are exceptions
├── docs/
│   ├── index.md              # what is in docs/ and where to start
│   └── adr/                  # decision records: 0001-short-title.md (BL-15)
├── scripts/
│   └── check.py              # the one check command (BL-04)
└── assets/
    └── readme/               # hero images and diagrams used by the README
```

Rules for the core:

- Community health files live at the root. GitHub looks for `SECURITY.md`, `CONTRIBUTING.md` and the code of conduct in `.github/`, the root and `docs/`, in that order. Keeping them at the root makes them visible in the file list for people as well as GitHub. Issue and pull request templates go in `.github/`.
- Decision records live in `docs/adr/`, numbered `0001-short-title.md` from the [ADR template](https://github.com/marmigrace/engineering-standards/blob/main/templates/architecture-decision-record.md), with a `README.md` index once there are more than a few. One folder, not `docs/decisions/` in one repository and `architecture/decisions/` in another. A repository whose product is a decision catalogue, such as an architecture-as-code library, keeps that content where its product needs it and still records its own repository decisions in `docs/adr/`.
- `docs/` is organised by what the reader is doing, following [Diátaxis](https://diataxis.fr/): tutorials and how-to guides, reference and explanation. In practice most repositories need `docs/index.md`, `docs/adr/`, `docs/architecture/` and, for services, `docs/runbooks/`. Add a folder once it would hold three or more documents. Until then a single file is easier to find.
- One source per document. Keep each document in one format. `docs/status.md` beside `docs/status.rst` or `docs/status.txt` drifts within weeks. Keep the Markdown and generate other formats in CI or at release. Checked automatically by BL-60.
- Names are lowercase kebab-case for folders and documents (`docs/runbooks/restore-database.md`), except the conventional upper-case root files above. See [naming and versioning](naming-and-versioning.md).
- The root stays short. Root holds the files above, the package manifest and lock file and tool configuration that must live there. Scripts go in `scripts/`, images in `assets/`, notes in `docs/`. If the root lists more than about 25 entries, something belongs in a folder.
- Agent instructions stay short. `AGENTS.md` is under 150 lines (BL-03 checks this) and holds the Start here block, the commands, the do-not-touch list and project facts. Rules for one part of the code go next to it: a nested `AGENTS.md` in that folder, or `.github/instructions/<name>.instructions.md` with an `applyTo` pattern for Copilot. `CLAUDE.md` and `.github/copilot-instructions.md` only point to `AGENTS.md`.
- Do not touch without approval. `AGENTS.md` lists the paths an agent must not change without a person's explicit approval: authentication and authorisation, cryptography, database migrations, billing, identity and network policy, generated or vendored code. Where the tool supports it, also apply the list with deny rules or hooks ([BL-44](../baseline/index.md#bl-44-agent-rules-in-configuration)). They are guardrails, not a security boundary. Agents add no new third-party dependency without approval.
- Nothing generated or private is committed: no `node_modules/`, `target/`, `dist/`, `.next/`, `__pycache__/`, IDE folders such as `.idea/`, logs, captures or `.env` files (BL-05, BL-17).

## Code: library, service or app

```text
├── src/
│   └── <package>/            # importable code
├── tests/                    # mirrors src/: tests/<package>/test_<module>.py
│   ├── unit/                 # optional split once there are integration tests
│   └── integration/
├── examples/                 # runnable examples, when the project is a library
├── pyproject.toml | package.json | pom.xml   # one manifest, plus its lock file
├── Dockerfile                # at the root when there is one image; docker/ for several
├── compose.yaml              # local dependencies, when needed
└── .env.example              # every environment variable, with fake values
```

- **Must have:** `src/` (or the stack's convention below), `tests/` run by `scripts/check.py`, a committed lock file, `.env.example` when the code reads environment variables, `CHANGELOG.md` once it releases.
- Use the stack's own convention where it has one:
  - Python uses the `src` layout, which the [Python Packaging User Guide](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) recommends because it stops tests from importing the working copy instead of the installed package.
  - Java and other Maven or Gradle builds use the [Maven standard directory layout](https://maven.apache.org/guides/introduction/introduction-to-the-standard-directory-layout.html): `src/main/java`, `src/main/resources`, `src/test/java`. Build output in `target/` is never committed.
  - TypeScript and JavaScript keep source in `src/` and tests in `tests/` or beside the code as `*.test.ts`. Pick one per repository. Frameworks with fixed folders, such as Next.js `app/` and `public/`, keep them.
- **Must not have:** source files loose at the root, several near-identical copies of a script (`checker.py`, `checker1.py`, `checker_x.py`: use arguments or configuration instead), or committed build output.

## Infrastructure as code

```text
├── infra/
│   ├── modules/<name>/       # reusable modules: main.tf, variables.tf, outputs.tf, terraform.tf, README.md
│   ├── live/                 # Terragrunt: <subscription>/<region>/<env>/<unit>/ (TG-03)
│   │   └── root.hcl
│   └── examples/             # one runnable example per module
├── policy/                   # policy as code (Checkov, OPA), when used
└── docs/runbooks/            # deploy, rollback and recovery steps
```

- Follow HashiCorp's [standard module structure](https://developer.hashicorp.com/terraform/language/modules/develop/structure) and this standard's [Terraform file layout](../cloud/terraform-terragrunt-standard.md#file-layout) (TF-10, TF-14): every module has a README, `main.tf`, `variables.tf` and `outputs.tf`. Nested modules go in `modules/`, examples in `examples/`.
- **Must have:** `.terraform.lock.hcl` committed for root modules, `.tflint.hcl`, a README per module and a runbook for anything that deploys.
- **Must not have:** state or plan files (BL-35), real subscription IDs or tenant names in examples, or a module that configures its own provider or backend (TF-12).
- `infra/` is the default name. A repository that is only infrastructure may put `modules/` and `live/` at the root instead. Do not mix both.

## AI or agent

Everything in the Code layout, plus:

```text
├── prompts/                  # versioned prompt files, one per task, reviewed like code
├── evals/
│   ├── datasets/             # synthetic or approved cases, including held-out cases (BL-40, BL-53)
│   └── graders/              # deterministic checks first, model graders second (BL-42)
├── agents/                   # agent definitions, when the project has more than one
├── skills/<name>/SKILL.md    # or .claude/skills/: one source, never two copies (BL-48)
├── .mcp.json                 # pinned MCP servers only (BL-46)
└── docs/
    ├── system-card.md        # what the system does, its limits and its evaluation results (BL-49)
    └── threat-model.md       # AI threat review (BL-43)
```

- **Must have:** `evals/` run by the check command or a documented evaluation command, `docs/system-card.md` before anyone else uses the system and pinned model IDs in configuration rather than scattered through code (BL-41).
- **Must not have:** real customer data or production prompts and completions in `evals/` (BL-53), or the same skill kept in two folders.
- Prompts that are code constants are fine for a prototype. Move them to `prompts/` when a second person or agent needs to change them.

## Documentation or notes

```text
├── README.md                 # what is here and where to start reading
├── <topic>/                  # one folder per collection: kebab-case, an index.md or README.md in each
├── assets/                   # images, shared by topic folders
├── docs/                     # only when the content is a docs site: then mkdocs.yml at the root
└── scripts/check.py          # link, alt text and spelling checks
```

- **Must have:** a README that says where to start reading, an index in each topic folder, alt text on every image (BL-18) and the licence for the prose and media (BL-54).
- **Must not have:** application code mixed in with the notes (move it to its own repository), or large media that belongs in a release or Git LFS.
- A GitHub profile repository (`<user>/<user>`) is a documentation repository whose README is the profile. GitHub renders it on the profile page, so it may skip the getting-started and contributing sections. Record that as a BL-59 exception.

## Legacy: Frozen or Archived

Do not restructure a legacy repository for the sake of the layout: moving files destroys `git blame` and adds risk for no reader benefit. Bring it up to the minimum, and move to the full layout for its type only when it is revived to Active through the [15-minute triage](repository-lifecycle.md#before-reviving-a-legacy-repository-15-minute-triage).

- **Must have:** the README `**Status:** Frozen` or `Archived` line with the date and the reason (BL-19), `SECURITY.md`, `AGENTS.md`, a `.gitignore` that excludes build output and IDE folders and the check command, even if it only runs the baseline.
- **Must not have:** committed build output, captures, logs or real data (BL-17, BL-53), credentials or internal addresses in configuration, or scheduled workflows.
- Remove sensitive material before anything else, following [sensitive data](../security/sensitive-data.md). That may mean a history rewrite, which needs the owner's approval.

## On a personal GitHub account

Some advice for organisations does not apply to a personal account, and some has a direct equivalent.

| Organisation feature | Personal-account equivalent here |
| --- | --- |
| Organisation rulesets | A "Protect main" ruleset per repository ([BL-13](../baseline/index.md#bl-13-protected-default-branch)), applied when the repository is created or revived. |
| Reusable workflows in `<org>/.github` | The [baseline GitHub Action](baseline-action.md), pinned by SHA in each repository's existing CI job and the check command. One change here reaches every repository at its next repin. |
| Organisation template repositories | This repository is a template repository. Per-stack templates can be added when there are enough new repositories of one stack to justify them. |
| Default community health files | A public `<user>/.github` repository can supply them, but agents, forks and the baseline check read files in the repository itself, so each repository keeps its own `SECURITY.md` and pull request template. |
| Required approving review and `CODEOWNERS` review | Not used while one person owns the repository: GitHub does not let an author approve their own pull request, so the rule would block all work. Use a deliberate self-review and required checks instead ([development workflow](development-workflow.md#pull-requests-make-review-and-validation-easy)). Add `CODEOWNERS` and a required review when a second maintainer joins. |

## Checking the layout

`scripts/check_baseline.py` checks the parts of this standard that a script can check reliably: the files in the common core (BL-01 to BL-05, BL-10 to BL-12), no build output (BL-17), no document in two formats (BL-60), and the README (BL-19, BL-59). The rest is checked in review against the tree for the repository's type. Record a deliberate difference as a `BL-60` exception in `.github/baseline-exceptions.toml` ([exceptions](baseline-action.md#exceptions)).

## Sources

- Python Packaging Authority, [src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/).
- Apache Maven, [introduction to the standard directory layout](https://maven.apache.org/guides/introduction/introduction-to-the-standard-directory-layout.html).
- HashiCorp, [standard module structure](https://developer.hashicorp.com/terraform/language/modules/develop/structure).
- GitHub Docs, [creating a default community health file](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file) (where GitHub looks for `SECURITY.md`, `CONTRIBUTING.md` and templates).
- Daniele Procida, [Diátaxis](https://diataxis.fr/) (four kinds of documentation).
- GitHub Docs, [adding repository custom instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) (`AGENTS.md`, `.github/copilot-instructions.md` and path-specific `.github/instructions/*.instructions.md`).
- Martin Fowler, [Strangler Fig application](https://martinfowler.com/bliki/StranglerFigApplication.html), and Michael Feathers, *Working Effectively with Legacy Code* (characterisation tests), for levels 1 and 2.
- The conformance levels and entry-point contract adapt a December 2026 operating-model research brief. Its organisation-plan advice was not adopted (see [on a personal GitHub account](#on-a-personal-github-account)).
- Michael Nygard, [Documenting architecture decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions), and [adr-tools](https://github.com/npryce/adr-tools), which keep numbered decision records in a `doc/adr` folder. [MADR](https://adr.github.io/madr/) uses `docs/decisions`. This standard keeps one name, `docs/adr/`, because most repositories that follow it already use it.
