<!--
README template. Follow docs/documentation/readme-standard.md: keep the section order,
rename headings to suit the project, delete optional sections that do not apply, and
resolve every placeholder before you publish. Sections marked (Auto) are checked by
scripts/check_baseline.py (BL-19, BL-59).
-->

<!-- 1. Hero (optional): light and dark banners in assets/readme/, with alt text that says what the banner says. -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img src="assets/readme/hero-light.svg" width="100%" alt="<Project name>: <one sentence describing the banner>">
</picture>

<!-- 2. Title (Auto) -->
# <Project name>

<!-- 3. Badges (optional): at most five, live where possible, each with alt text. -->

<!-- 4. Short description: one bold sentence, the same as the GitHub About text. -->
**<What it does, for whom.>**

<!-- 5. Status line (Auto): Active, Maintained, Frozen or Archived, then what works today. -->
**Status:** Active. <What works today, and what is planned.>

<!-- The opening: two to four short paragraphs. Show the most concrete thing this repository can prove (what someone did,
     what happened, what it showed), explain how it works through that example, give the one limit that matters most,
     then link one next step. -->

<!-- 6. Contents (Auto when the README is over 100 lines): a Contents list or a line of in-page links. -->
[Why](#why-this-exists) · [How it works](#how-it-works) · [Getting started](#getting-started) · [Checks](#checks) · [Contributing](#contributing) · [Licence](#licence)

## Why this exists

<!-- The problem, who it is for, and what it is not. -->

## How it works

<!-- One diagram and a few sentences. Link docs/architecture/ and docs/adr/ for detail. -->

## Getting started

<!-- Prerequisites, then the shortest verified path to a first result as copyable commands.
     A documentation repository says where to start reading instead. -->

```sh
<install command>
<run command>
```

## Repository map

<!-- The main folders, matching docs/delivery/repository-structure.md for this repository's type. -->

| Path | What it holds |
| --- | --- |
| `src/` | <...> |
| `tests/` | <...> |
| `docs/` | Guides, architecture and decision records (`docs/adr/`) |

## Checks

```sh
python3 scripts/check.py
```

<!-- What it runs. CI runs the same command. -->

## Contributing

Work starts from an issue raised through intake. See [Start here](https://marmigrace.github.io/engineering-standards/start-here/). <Link CONTRIBUTING.md if there is one.> Report security issues privately as described in `SECURITY.md`.

## Licence

<Released under the MIT Licence: see `LICENSE`.> <!-- Or: "All rights reserved." Never invent a licence. -->
