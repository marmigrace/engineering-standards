# Repository doctor

The doctor looks at one repository on your machine and tells you what to fix next. It only reads. It never writes to the repository, changes a setting or calls the network.

```sh
python3 scripts/doctor.py ../my-repo --tiers core,code
```

Run it from a clone of this standard, and give it any folder inside the repository to inspect. Use the same tiers the repository's baseline step uses. `--json report.json` also writes the result as `doctor-report/1`.

## What it checks

The doctor adds no policy of its own. It reuses the checks the [baseline Action](baseline-action.md) and the [GitHub Actions standard](github-actions.md) already run, and adds the things that keep a repository easy to keep current.

| Area | What it looks at | Status when wrong |
| --- | --- | --- |
| Check command | One check command: `scripts/check.py` or a `check` target ([BL-04](../baseline/index.md)) | FAIL |
| Baseline pin | Workflows pin the baseline Action at a full commit SHA (BL-08), all at the same commit, and at the latest `baseline-*` release | FAIL for a branch or tag pin or for two pins. WARN when the pin is older or missing |
| Baseline | The automated baseline checks for the chosen tiers, with each finding's control | FAIL. WARN for report-only controls |
| Exceptions | Exceptions that expire within 30 days | WARN |
| Workflows | Rules GA-01 to GA-09 (BL-62, report only) | WARN |
| Configuration | `skills-lock.json`, `.claude/settings.json`, `.mcp.json`, marketplace, exceptions, lessons and manifests parse | FAIL |
| Locks | A `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod` or `Gemfile` has its lock file (BL-20) | WARN |
| Toolchain | A manifest has a runtime version file such as `.python-version` or `.nvmrc` (BL-28) | WARN |
| Evidence | Review and Setting items a person still has to confirm, listed by control | NOT RUN |
| Settings | Rulesets, required checks, secret scanning and Dependabot | NOT RUN: needs the GitHub API |
| Dependencies | Known vulnerabilities | NOT RUN: needs the network. Use Dependabot or OSV in CI |

Each line has a status. **PASS** means it was checked and is fine. **FAIL** means fix it; the doctor exits 1. **WARN** means it is worth a look, but the standard does not require it. **NOT RUN** means it was not checked, and the line says why. A WARN or NOT RUN is never counted as a pass.

To work out the latest release, the doctor reads the `baseline-*` tags in its own clone. Run `git fetch --tags` first. If there are no tags, the pin line is NOT RUN. `--release-ref <commit or tag>` sets the release by hand.

## Use the result

Fix FAIL lines first, each in a pull request that closes an issue. Raise WARN lines as intake issues if you agree with them. The NOT RUN lines are the evidence a person still needs to provide. The [baseline Action](baseline-action.md) job summary lists the same Review and Setting items as a checklist.

The doctor does not bootstrap or update a repository. Copy from the [repository template](https://github.com/marmigrace/engineering-standards/tree/main/templates/repo) by hand, as [starter setup](starter-setup.md#keeping-projects-current) describes.
