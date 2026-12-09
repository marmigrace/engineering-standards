# Language and runtime profiles

One formatter, one linter, one type checker where the language has one, one test runner and one dependency scanner per language, all called from the repository's single check command ([BL-04](../baseline/index.md#bl-04-one-check-command)). Python is covered by the [starter setup](starter-setup.md); this page adds the other languages in common use.

**Baseline controls:** [BL-20](../baseline/index.md#bl-20-format-lint-and-test) (format, lint and test with a committed lockfile) and [BL-28](../baseline/index.md#bl-28-supported-runtimes) (supported runtimes), both checked in review.

## Runtimes: supported and pinned

- Use a supported release, and a long-term-support line where the language has one. Check it on [endoflife.date](https://endoflife.date/) when you start and when you revive a repository.
- Pin the version in the repository: `.nvmrc` and `engines` for Node.js, `maven.compiler.release` for Java, `CMAKE_CXX_STANDARD` for C++, `.python-version` or `requires-python` for Python, `#Requires -Version` for PowerShell. A `.tool-versions` or `mise.toml` file can pin several at once.
- Do not use moving aliases such as `lts/*`, `node:lts` or `latest` in CI or container images; they change major version without a commit.

## Lockfiles and clean installs

Commit the lockfile for applications and install from it in CI: `npm ci` (never `npm install`, which can rewrite the lockfile), `pnpm install --frozen-lockfile`, `uv sync --frozen`. For Maven, pin plugin versions in `pom.xml` and enforce them with `maven-enforcer-plugin`.

## Profiles

| Language | Format | Lint and types | Test | One check command |
| --- | --- | --- | --- | --- |
| TypeScript and JavaScript | [Biome](https://biomejs.dev/) | Biome lint; `tsc --noEmit` | [Vitest](https://vitest.dev/) (Jest for existing suites) | `npx biome ci . && npx tsc --noEmit && npm test` |
| Java (Maven) | [Spotless](https://github.com/diffplug/spotless) with google-java-format | Checkstyle or SpotBugs; the compiler with `-Werror` | JUnit Jupiter via Surefire | `mvn -B spotless:check verify` |
| C++ (CMake) | clang-format | clang-tidy | GoogleTest or Catch2 via CTest | `cmake --build build && ctest --test-dir build --output-on-failure` plus `clang-format --dry-run --Werror` |
| Bash | [shfmt](https://github.com/mvdan/sh) | [ShellCheck](https://www.shellcheck.net/) | [bats-core](https://github.com/bats-core/bats-core) for non-trivial scripts | `shfmt -d . && shellcheck $(git ls-files '*.sh')` |
| PowerShell | PSScriptAnalyzer formatting rules | [PSScriptAnalyzer](https://learn.microsoft.com/en-us/powershell/utility-modules/psscriptanalyzer/overview) | Pester 5 | `pwsh -NoProfile -Command "Invoke-ScriptAnalyzer -Path . -Recurse -EnableExit; Invoke-Pester -CI"` |
| KQL | Editor formatting | Review rules below; validate deployed queries with Bicep or Terraform | Saved test queries against sample data | A small check in `scripts/check.py` for the rules below |

Keep ESLint alongside Biome only for a plugin Biome does not cover, such as some framework-specific rules. Start shell scripts with `set -euo pipefail` and target Bash 5; target the current PowerShell 7 long-term-support release, not Windows PowerShell 5.1, unless the script must run on stock Windows.

### KQL

No widely used standalone open-source KQL linter exists; Microsoft's [Kusto.Language](https://github.com/microsoft/Kusto-Query-Language) parser can validate syntax from .NET. Keep queries in `.kql` files under version control and follow Microsoft's query best practices:

- filter on `TimeGenerated` (or the table's time column) first, with a bounded range;
- prefer `has` and `==` over `contains`, and never use `search *` in saved queries or alerts;
- `project` only the columns you need, early.

A few lines of Python in the check command can flag `.kql` files that use `search *` or never mention the time column.

## Dependency scanning

Run [OSV-Scanner](https://github.com/google/osv-scanner) (`osv-scanner scan -r .`) for every ecosystem; it reads npm, Maven, Gradle, Python, Go, Cargo and C/C++ (vcpkg and Conan) lockfiles and needs no API key. It is simpler to run than OWASP Dependency-Check, which needs an NVD API key and a large local database. Dependabot alerts ([BL-14](../baseline/index.md#bl-14-security-alerts-and-scanning)) cover the same ground on GitHub.

## Sources

Read on 2026-12-09.

- [endoflife.date](https://endoflife.date/); Node.js [release schedule](https://nodejs.org/en/about/previous-releases).
- Tool documentation linked in the table; [Google style guides](https://google.github.io/styleguide/) for Java, C++ and shell.
- Microsoft [KQL best practices](https://learn.microsoft.com/en-us/kusto/query/best-practices).
- OpenSSF [Concise Guide for Developing More Secure Software](https://best.openssf.org/Concise-Guide-for-Developing-More-Secure-Software).
