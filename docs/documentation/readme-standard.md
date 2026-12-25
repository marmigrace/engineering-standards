# README standard

The root `README.md` is the front door to a repository. In under a minute a reader should know what the project is, whether it is ready to use, how to get a first result and where to go next. Every repository uses the same sections in the same order, so readers and agents know where to look.

**Baseline controls:** [BL-01](../baseline/index.md#bl-01-project-readme) (a README exists), [BL-19](../baseline/index.md#bl-19-lifecycle-state) (lifecycle status line), [BL-59](../baseline/index.md#bl-59-readme-structure) (title, required sections and contents, checked automatically) and [BL-18](../baseline/index.md#bl-18-image-alt-text) (alt text).

This standard adopts the section order of [Standard Readme](https://github.com/RichardLitt/standard-readme/blob/main/spec.md), adapted for services, infrastructure, AI and documentation repositories. Use the [README template](https://github.com/marmigrace/engineering-standards/blob/main/templates/readme-template.md) to start one.

## Sections, in this order

| # | Section | Required? | What it holds |
| --- | --- | --- | --- |
| 1 | **Hero** | Optional, recommended for public and portfolio repositories | One banner image, light and dark, with full alt text. See [hero and badges](#hero-and-badges). |
| 2 | **Title** | Required (Auto) | A level-1 heading or `<h1>` with the project's name, matching the repository or product name. |
| 3 | **Badges** | Optional | At most five, on one line. See [hero and badges](#hero-and-badges). |
| 4 | **Short description** | Required | One sentence in bold: what it does and for whom. Keep it the same as the GitHub "About" description. |
| 5 | **Status line** | Required (Auto) | `**Status:** Active`, `Maintained`, `Frozen` or `Archived`, then one sentence on what works today. Within the first 60 lines. See [repository lifecycle](../delivery/repository-lifecycle.md). |
| 6 | **Contents** | Required over 100 lines (Auto) | A `## Contents` list, or a line of at least three in-page links before the first section. |
| 7 | **Why** | Recommended | The problem, the audience and what the project is not. Name it for the reader: "Why this exists", "The problem". Leave it out when [the opening](#the-opening) already covers it. |
| 8 | **How it works** | Recommended for Code, IaC and AI | One diagram (Excalidraw, light and dark, in a `<picture>` element) and a few sentences on the moving parts. Link to `docs/architecture/` and `docs/adr/` for detail. |
| 9 | **Getting started** | Required (Auto) | Prerequisites and the shortest verified path to a first result, as copyable commands, starting with the Setup command of the [entry-point contract](../delivery/repository-structure.md#entry-point-contract). A documentation repository says where to start reading instead. Accepted headings: Getting started, Quick start, Install, Usage, Run it, Start here, Start reading. |
| 10 | **Usage and repository map** | Recommended | What is in the box: key commands, configuration and a table of the main folders, matching the [repository structure](../delivery/repository-structure.md) for its type. |
| 11 | **Under the hood** | Optional | Evidence for portfolio repositories: real counts, checks and decisions, generated or verified, never estimated. |
| 12 | **Checks** | Required for Code, IaC and AI | The exact check command (`python3 scripts/check.py`) and what it runs. CI runs the same command. |
| 13 | **Contributing** | Required (Auto) | How to raise work (intake, then one issue at a time) with a link to [Start here](../start-here.md) and `CONTRIBUTING.md` if there is one. Accepted headings: Contributing, Working here, Support. |
| 14 | **Security** | Required when `SECURITY.md` exists | One line linking `SECURITY.md`. It may sit inside Contributing. |
| 15 | **Licence** | Required (Auto) | The licence by name with a link to `LICENSE`, or "All rights reserved" for a private or unlicensed repository. Never invent one. |
| 16 | **Footer** | Optional | Author, avatar or project family links. |

"Required (Auto)" items are checked by `scripts/check_baseline.py`. The rest are checked in review. Rename a heading to suit the voice of the project, but keep the order, so a reader who knows one README can scan the next.

## The opening

After the status line, and before the contents list, write two to four short paragraphs. They do more for a new reader than anything below them.

1. **Show it working.** Tell the most concrete thing the repository can prove as a small event: what someone did, what happened, what it showed. Link the evidence. If nothing has run yet, walk through an example and say that it is one.
2. **Explain it through that example.** Introduce each part and each term where the example needs it.
3. **Give the one limit** that would change what the reader does next. Other limits go lower down, once each.
4. **Point to one next step.**

Two quick tests. Put another project's name in the bold description: if it still makes sense, the line is too general. Then read only the first screen and say what problem this solves, what shows it works and what to do next.

## By repository type

| Type | Differences from the order above |
| --- | --- |
| **Code** | All sections. Getting started has install and run commands that were tested on a clean machine or dev container. |
| **Infrastructure as code** | Getting started covers prerequisites (CLI versions, sign-in, budget) and `plan`, never `apply` against a shared environment. Add a "Costs" line: the expected monthly cost and the budget alert (BL-32). |
| **AI or agent** | How it works names the model IDs, tools and approvals. Link the system card and the evaluation results. State what data the system may see. |
| **Documentation or notes** | Getting started becomes "Start reading". Checks may be only links and alt text. How it works is usually not needed. |
| **Legacy** | Status first: `**Status:** Frozen (since 2026-12): kept for reference, not maintained.` Say what it was, what replaced it and whether it builds. Keep Getting started only if it still runs. |
| **Profile** (`<user>/<user>`) | GitHub shows it on the profile page. Title, status and licence only. Record a BL-59 exception for the rest. |

## Hero and badges

- A hero is one banner per repository, stored in `assets/readme/`, as SVG where it is generated, with a light and a dark variant through `<picture>`. Alt text describes what the banner says, as a sentence (BL-18). Keep heroes timeless: no status, counts, phases or dates, because those go stale in an image where no check can see them. Put those in the status line and badges instead.
- Essential information is never only in an image. The title, description, status and commands are text, so they can be searched, translated, read by screen readers and checked.
- Use at most five badges, on one line, each with alt text. Prefer badges that are live (CI status, latest release, licence) over static ones. A static badge must not state anything that changes, such as coverage or a version. A status badge must agree with the status line.
- Draw README diagrams in [Excalidraw](../architecture/excalidraw.md) and show them with a `<picture>` element, so GitHub picks the light or dark copy. Commit the `.excalidraw` source beside the exports (see [generated documents](generated-documents.md)).

## Writing and maintenance

Lead with the point, use plain language and keep instructions task-focused. Use descriptive link text ("the baseline", not "here") and relative links for files in the repository, so they work in forks and on the docs site. Keep the README short: if a section grows beyond a screen, move the detail to `docs/` and link to it. When setup or behaviour changes, update the README in the same pull request and test the commands. State any unverified steps or access requirements. Do not claim a maintainer, support channel, security route or licence that has not been established.

## Sources

- [Standard Readme specification](https://github.com/RichardLitt/standard-readme/blob/main/spec.md): section order, required title, short description, table of contents for READMEs over 100 lines, contributing and licence sections.
- GitHub Docs, [About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes): where GitHub looks for a README, relative links and the automatic outline.
- GitHub Docs, [specifying the theme an image is shown to](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#specifying-the-theme-an-image-is-shown-to): `<picture>` with `prefers-color-scheme` for light and dark heroes.
- [repostatus.org](https://www.repostatus.org/): project status badges. The four lifecycle states here are a subset.
- [Beautify GitHub README](https://github.com/oil-oil/beautify-github-readme): project-native visual design.
