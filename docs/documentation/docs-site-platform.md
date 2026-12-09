# Docs site platform and exit plan

This site is built with Material for MkDocs 9.8.2 (`requirements-docs.in`) and deployed to GitHub Pages by `.github/workflows/docs.yml`. Material is in maintenance mode, so this page says what that means for the site and how it moves to Zensical before support ends.

## Where things stand

- Material for MkDocs has stopped feature development. Its maintainers fix critical bugs and security issues through 5 May 2027, and published sites keep working after that ([Zensical announcement, October 2026 update](https://squidfunk.github.io/mkdocs-material/blog/2025/11/05/zensical/)).
- MkDocs itself has been unmaintained since August 2024, and MkDocs 2.0 is incompatible with Material ([MkDocs 2.0 article](https://squidfunk.github.io/mkdocs-material/blog/2026/02/18/mkdocs-2.0/)).
- Zensical is the successor from the same team, MIT licensed. It reads an existing `mkdocs.yml` and builds supported Material projects with their current content ([migration guide](https://zensical.org/docs/compatibility/mkdocs/migration/)).
- This site uses only the built-in `search` plugin and standard Markdown extensions, with no template overrides. That is the easiest case to migrate.

## Rules until the move

- Keep `mkdocs` below 2.0. The pinned lock file `requirements-docs.txt` already does this, so don't loosen it.
- Add no new MkDocs plugins. Each plugin is one more thing Zensical has to replace.
- Keep content in plain Markdown with the extensions already listed in `mkdocs.yml`.

## Exit plan

| Step | When | What happens |
|---|---|---|
| 1. Trial build | Before February 2027 | Install Zensical in a branch, build the site from the current `mkdocs.yml` and compare every page with the live site. Record any gaps in an issue. |
| 2. Switch the build | Once the trial shows no gaps, and before April 2027 | Change `requirements-docs.in` and `docs.yml` to build with Zensical, in one pull request that closes its intake issue. `python3 scripts/check.py` must still pass. |
| 3. Remove Material | After the first Zensical deploy | Drop `mkdocs-material` from the requirements and update the build line at the top of `mkdocs.yml`. |
| Fallback | If Zensical can't build the site by April 2027 | Stay on the last Material release. The site keeps working, and the risk is no further security fixes. Record that as an accepted risk in an issue. |

The owner decides when to start step 1. Nothing here changes the published content or its URLs.
