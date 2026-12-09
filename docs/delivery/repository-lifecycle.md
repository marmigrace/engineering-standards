# Repository lifecycle and legacy code

Every repository is in one of four states, and each state has a small set of obligations. This page also covers reviving old code safely and retiring a repository.

**Baseline controls:** [BL-19](../baseline/index.md#bl-19-lifecycle-state) (lifecycle state, checked in review) and [BL-17](../baseline/index.md#bl-17-no-captures-dumps-or-build-output) (no committed build output, checked automatically).

## Four states

| State | Meaning | Must have | Must not have |
| --- | --- | --- | --- |
| **Active** | Under development | The Core baseline, passing checks, dependency updates, supported runtimes | |
| **Maintained** | Feature-complete; security fixes only | Core baseline, dependency updates, a "Maintained" line in the README | Feature work without moving back to Active |
| **Frozen** | Kept for reference; no changes planned | A README banner saying so, with the date | Scheduled workflows; open dependency pull requests left to rot |
| **Archived** | Read-only on GitHub | GitHub's archive setting and a README notice pointing to any successor | Anything that runs |

State the lifecycle near the top of the README, for example `**Status:** Maintained (security fixes only)`. Frozen and Archived repositories run no scheduled workflows: they fail silently, spend Actions minutes and often run old, unpinned actions. Disable the workflows or delete the schedules before freezing.

The four states are a pragmatic subset; [repostatus.org](https://www.repostatus.org/) defines more, and a project may use its badges if it prefers.

## Before reviving a legacy repository: 15-minute triage

1. **Runtimes:** look up each runtime and framework on [endoflife.date](https://endoflife.date/) (it has a free JSON API, for example `https://endoflife.date/api/v1/products/python/`). Note anything past end of life.
2. **Vulnerabilities:** run `osv-scanner scan -r .` across the lockfiles.
3. **Secrets and data:** run the baseline check and a secret scanner over the full history (`gitleaks git`), and read [sensitive data](../security/sensitive-data.md) before touching anything found.
4. **Binaries:** list large or compiled blobs in history: `git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | awk '$1=="blob" && $3 > 1048576'`.
5. **Build from clean:** try the documented build in a fresh container or dev container. If it does not build, that is the first issue to raise.

Record the result in an issue before changing code.

## Modernise in small, reversible steps

- **Characterise first.** Before changing behaviour, write tests that pin down what the code does now at its entry points (Michael Feathers' characterisation tests), even where the current behaviour looks wrong.
- **Separate upgrades from behaviour changes.** A runtime or dependency upgrade goes in its own pull request, so a regression can be bisected.
- **Replace a slice at a time** (Martin Fowler's Strangler Fig): put a thin interface in front of one capability, move it, and repeat. Avoid big-bang rewrites of anything that still has users.
- **Remove committed build output** (`dist/`, `build/`, `target/`, `*.class`, `*.pyc`, `node_modules/`) and add it to `.gitignore`. Publish builds as release assets instead.

## Large files and Git LFS

Use Git LFS only for genuinely versioned non-text assets. GitHub's LFS storage and bandwidth allowances are small and metered beyond the included amount; check the current figures on GitHub's billing page and set the LFS budget to zero so overage stops usage instead of billing. To move existing binaries, `git lfs migrate import --include="*.psd" --everything` rewrites history, so treat it like any other [history rewrite](../security/sensitive-data.md#when-real-data-has-been-committed).

## Archive, or delete?

- **Archive** when anyone might link to or learn from the repository. It stays readable and keeps its history.
- **Delete** only empty experiments or repositories with sensitive data that cannot be cleaned safely. First keep a private backup: `git clone --mirror <url> && git -C <name>.git bundle create ../<name>.bundle --all`, stored as Confidential.

## Sources

Read on 2026-12-09.

- [endoflife.date](https://endoflife.date/) and its [API](https://endoflife.date/docs/api/v1/).
- GitHub: [archiving repositories](https://docs.github.com/en/repositories/archiving-a-github-repository/archiving-repositories) and [Git LFS billing](https://docs.github.com/en/billing/concepts/product-billing/git-lfs).
- [OSV-Scanner](https://github.com/google/osv-scanner) and [OpenSSF Scorecard](https://github.com/ossf/scorecard) (Apache 2.0).
- Martin Fowler, [Strangler Fig Application](https://martinfowler.com/bliki/StranglerFigApplication.html); Michael Feathers, *Working Effectively with Legacy Code* (Prentice Hall, 2004).
