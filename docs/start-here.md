# Start here

The one page to read before you change a repository that follows this standard, whether you are a person or an agent. Each repository's `AGENTS.md` has a short "Start here" block that points to this page, so the route lives in one place and does not go stale in each repository.

Follow the steps in order. Apply the [engineering discipline](delivery/development-workflow.md#engineering-discipline) to every task and delegated subtask, including work delivered without a skill.

## 1. Raise the work through intake

**No work starts without an open issue raised through intake.** That holds for a one-line fix, for the repository owner and for an agent.

- Where the repository or your assistant has an `intake` skill, use it. Otherwise follow the [intake steps](delivery/linked-issues.md#raising-issues-through-intake) by hand.
- Intake questions the request until it has one outcome, a scope and a **Done when** someone can test. It also checks for a duplicate and keeps the issue to `size:s` or `size:m`.
- The issue body ends with the marker `<!-- raised-by: intake -->`.
- When another open issue touches the same files or resource, intake gives both the same `bundle:<name>` label so one pull request can close them together ([bundles](delivery/linked-issues.md#bundles-fewer-smaller-pull-requests)).

## 2. Take one ready issue

Work from the board, one issue at a time.

- Where the repository or your assistant has a `work-an-issue` skill, use it. Otherwise follow the loop below by hand.
- Take an open issue labelled `status:ready` (or the one you were given). Check it has a Goal, Done when, Touches and Not in scope. If it does not, send it back through intake instead of guessing.
- Claim it: comment that you are taking it and with which branch, and swap `status:ready` for `status:claimed`.
- Look up the lessons for the files you will touch: `python3 scripts/check_lessons.py --find <path or word>`, where the repository has a `docs/lessons.toml` ([learning from mistakes](ai/learning-from-mistakes.md)). Apply the active ones.
- Branch from the latest default branch. Write or update the tests first, then make the smallest complete change.
- Stay inside the issue's Touches and Not in scope. Note anything else you find as a new intake request, not as an extra change.
- Never merge your own pull request. A person merges.

## 3. Follow the naming and coding profile

- For optional external skills, [verify the selected capability release](ai/skills-and-agents.md#verify-a-capability-release) separately from your baseline.
- Names: [naming and versioning](delivery/naming-and-versioning.md) covers files, documents, code identifiers per language, branches, commits and releases. Azure resources follow [Azure naming and tagging](cloud/azure-naming-and-tagging.md).
- Code: use the profile for each language in the repository: Python in [starter setup](delivery/starter-setup.md), and TypeScript, JavaScript, Java, C++, Bash, PowerShell and KQL in [language and runtime profiles](delivery/language-profiles.md).
- Infrastructure: Terraform and Terragrunt follow the [Terraform and Terragrunt code standard](cloud/terraform-terragrunt-standard.md).
- AI, agents and skills: [AI development](ai/ai-development.md), the [skill authoring standard](ai/skills-and-agents.md#author-a-portable-skill), [shared-skill distribution](ai/shared-skills.md), [agent harness](ai/agent-harness.md) and [learning from mistakes](ai/learning-from-mistakes.md).
- Shared skills: turn on the [skill groups](ai/shared-skills.md) for the repository's type in `.claude/settings.json`. The `intake`, `work-an-issue`, `review-panel` and `repo-sweep` skills named on this page come from the core group.
- Folders and README: put files where the [repository structure](delivery/repository-structure.md) for the repository's type says, and keep the README to the [README standard](documentation/readme-standard.md).
- Writing: [writing and documentation](documentation/writing-and-documentation.md). Australian English unless the project chooses otherwise.

## 4. Run the check command before you push

Every repository has one check command ([BL-04](baseline/index.md#bl-04-one-check-command)), usually `python3 scripts/check.py`. The repository's `AGENTS.md` names it. CI runs the same command, so a local pass should mean a CI pass. Never describe a check you did not run as passing.

The [baseline GitHub Action](delivery/baseline-action.md) also reports the repository against the [baseline](baseline/index.md) on each pull request.

## 5. Open the pull request

- Open it as a draft into the default branch and fill in the repository's pull request template.
- Close the issue with one keyword per issue on its own line: `Closes #12`. A bundle lists each issue: `Closes #12` and `Closes #13`. The `linked-issue` check fails a pull request that closes no open issue in its own repository ([rule](delivery/linked-issues.md)).
- Say what you ran and what it showed. Mark it ready when the checks pass. A person reviews and merges.

## 6. Know where the full standard lives

- [Repository baseline](baseline/index.md): every control, with an ID, tier and check method.
- [Development workflow](delivery/development-workflow.md), [GitHub templates](delivery/github-templates.md) and [testing strategy](delivery/testing-strategy.md).
- [Security](security/index.md), [Cloud](cloud/index.md), [Architecture](architecture/index.md) and [AI](ai/index.md) guides.
- [Review personas](baseline/personas.md): the standard expert panel for reviewing a repository, a standard or a design, with the [brief](https://github.com/marmigrace/engineering-standards/blob/main/templates/review-panel-brief.md) each persona receives.
- A repository may layer a private guide on top of this public one. Read them in that order: this standard first, then the private guide. The private guide can add or tighten rules but never loosen them. It holds only what cannot be shared. Anything shareable belongs here. Where a private guide exists, the repository's `AGENTS.md` links to it. A public repository links this standard only.

## The block for each repository

Copy this into the repository's `AGENTS.md`, near the top, and fill in the three placeholders. The same text is in [`templates/agents-start-here.md`](https://github.com/marmigrace/engineering-standards/blob/main/templates/agents-start-here.md).

```markdown
## Start here

Read [Start here](https://marmigrace.github.io/engineering-standards/start-here/) before you change anything. In short:

1. **Intake first.** No work starts without an open issue raised through intake (the [intake steps](https://marmigrace.github.io/engineering-standards/delivery/linked-issues/#raising-issues-through-intake), or the `intake` skill where it is available). Related issues share a `bundle:<name>` label.
2. **One ready issue at a time.** Take a `status:ready` issue and claim it by hand, or with the `work-an-issue` skill where it is available, and branch from the default branch.
3. **Names, code and folders.** Follow [naming](https://marmigrace.github.io/engineering-standards/delivery/naming-and-versioning/), the [language profiles](https://marmigrace.github.io/engineering-standards/delivery/language-profiles/) for <LANGUAGES>, and the [repository structure](https://marmigrace.github.io/engineering-standards/delivery/repository-structure/) for a <REPOSITORY TYPE> repository.
4. **Check before you push.** Run `<CHECK COMMAND>`. CI runs the same command and the baseline check.
5. **Pull request.** Draft PR into the default branch, fill in the template, one `Closes #n` line per issue. Never merge your own PR.
6. **Reviews.** Review with the [review personas](https://marmigrace.github.io/engineering-standards/baseline/personas/), one independent reviewer per persona.
7. **Skills.** The shared [skill groups](https://marmigrace.github.io/engineering-standards/ai/shared-skills/) for this repository's type are turned on in `.claude/settings.json`. Install them once per clone.
```
