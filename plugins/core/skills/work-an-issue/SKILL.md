---
name: work-an-issue
description: Use when asked to take, work or deliver one ready issue, such as "work issue 12" or "pick up the next ready ticket". Claims it, branches, makes the smallest complete change with tests, runs the check command and opens a draft pull request that closes it. Never merges. Not for raising a new issue (use intake).
---

# Work an issue

Deliver one ready issue as one draft pull request, following [Start here](https://marmigrace.github.io/engineering-standards/start-here/).

## Use when

There is an open issue to deliver: one you were given, or the next one labelled `status:ready`.

## Do not use when

- There is no issue yet. Use `intake` first.
- The job is reviewing someone else's change. Use `review-panel`.

## Inputs

- The issue. It needs a Goal, Done when, Touches and Not in scope. If any is missing, send it back through `intake` instead of guessing.
- The repository's `AGENTS.md`: its check command, its do-not-touch list and any project facts.

## Procedure

1. Read the issue, its links and the files under **Touches**. Where the repository has `docs/lessons.toml`, run `python3 scripts/check_lessons.py --find <each file or topic>` and apply the active lessons it prints.
2. Claim it. Comment that you are taking it and on which branch, and swap `status:ready` for `status:claimed` where the repository uses those labels.
3. Branch from the latest default branch. Apply the [engineering discipline](https://marmigrace.github.io/engineering-standards/delivery/development-workflow/#engineering-discipline): resolve material assumptions, prefer reuse, define acceptance checks and give any delegated agents the same approved scope and write boundaries.
4. Write or update the tests first, then make the smallest complete change that meets **Done when**.
5. Stay inside **Touches** and **Not in scope**. Note anything else you find as a new intake request, not as an extra change.
6. Follow the [naming](https://marmigrace.github.io/engineering-standards/delivery/naming-and-versioning/) and [language profiles](https://marmigrace.github.io/engineering-standards/delivery/language-profiles/), and put files where the [repository structure](https://marmigrace.github.io/engineering-standards/delivery/repository-structure/) says.
7. Run the check command named in `AGENTS.md`, usually `python3 scripts/check.py`. Fix what fails and run it again.
8. Open a draft pull request into the default branch. Fill in the template and put one `Closes #n` line per issue. Record the assumptions, reuse rationale, issue-to-diff mapping and actual acceptance evidence for the independent reviewer. Say what you ran and what it showed: pass, fail, blocked, not run or not applicable. If you fixed a mistake that could recur, add it to `docs/lessons.toml` as `proposed` in the same pull request ([learning from mistakes](https://marmigrace.github.io/engineering-standards/ai/learning-from-mistakes/)).
9. Mark it ready when the checks pass. A person reviews and merges.

## Output

A draft pull request link, the commands you ran with their results and any intake requests you noted.

## Checks and stop conditions

- Never merge your own pull request, force-push a shared branch or skip a failing check to get green.
- Ask before changing anything on the repository's do-not-touch list or adding a dependency.
- Never describe a check you did not run as passing.
- Never set a lesson to `active` or fill in `approved_by`. A person approves lessons.
