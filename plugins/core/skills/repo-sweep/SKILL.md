---
name: repo-sweep
description: Use when asked to sweep, audit or tidy a repository, such as "sweep the repo" or "is this repo up to standard". Runs the check command and the baseline check, looks for duplicate, stale and broken files, and returns one report. Fixes follow only as intake issues. Not for working one issue (use work-an-issue).
---

# Repository sweep

Check a whole repository against its own check command and the [repository baseline](https://marmigrace.github.io/engineering-standards/baseline/), then look for the mess that checks miss. The result is one report the owner marks up.

## Use when

Someone asks for a sweep, an audit, a tidy or a "how far off the standard are we".

## Do not use when

- The job is one issue. Use `work-an-issue`.
- The job is reviewing one change or document. Use `review-panel`.

## Inputs

- The repository, its `AGENTS.md` (type, level, check command, do-not-touch list) and its README.
- The scope. The default is every folder.

## Procedure

1. Run the check command named in `AGENTS.md` and record what fails.
2. Run the baseline check: `python3 scripts/check_baseline.py` where the repository has it, or the baseline Action's last result. Note each control that fails and any exception in `.github/baseline-exceptions.txt` that no longer applies.
3. Compare the layout with the [repository structure](https://marmigrace.github.io/engineering-standards/delivery/repository-structure/) for the repository's type and level.
4. Sweep each folder for: the same document in two places or formats, superseded copies, version numbers in file names, broken links, files nothing uses, and READMEs a newcomer could not follow.
5. Check the shared skills: `.claude/settings.json` turns on the groups the [shared skills](https://marmigrace.github.io/engineering-standards/ai/shared-skills/) page lists for the repository's type, and no copied skill differs from its home.
6. Give each finding a verdict: keep, fix, merge or delete, with the evidence.

## Output

One report: what ran and what it showed, the findings by folder with a verdict each, and the intake requests you propose. Nothing is changed.

## Checks and stop conditions

- Change nothing during the sweep. Each fix becomes its own intake issue.
- Never delete or move a file to tidy up without the owner's yes.
- Say which checks you could not run and why.
