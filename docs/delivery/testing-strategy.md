# Testing strategy

How much testing a repository needs depends on what it is. This page sets a proportionate minimum per repository type and says where the effort goes.

**Baseline controls:** [BL-20](../baseline/index.md#bl-20-format-lint-and-test) (format, lint and test in the check command) and [BL-21](../baseline/index.md#bl-21-tests-for-changed-behaviour) (tests for changed behaviour), both checked in review. For AI behaviour, see [BL-40](../baseline/index.md#bl-40-evaluate-before-changing) and the AI evaluation skill.

## Minimum by repository type

| Repository type | Minimum | Shape |
| --- | --- | --- |
| Documentation or reference | Link check; validate embedded JSON, YAML and code snippets; Markdown lint if the project uses it | No unit suite needed |
| Library or CLI | Unit tests for logic, a few integration tests against temporary directories or fakes, one smoke test of the CLI entry point | Test pyramid: many fast unit tests, few slow ones |
| Web app or API | Types and lint, unit tests for pure logic, integration tests for API routes and components, three to five end-to-end happy paths | Test trophy: most effort in integration tests |
| Infrastructure as code | `fmt`, `validate`, TFLint and an IaC scanner on every change; `terraform test` with mock providers for module logic; live apply tests only for major module changes | See [Terraform and Terragrunt](../cloud/terraform-terragrunt-standard.md) |

The pyramid and the trophy agree on what matters: few slow end-to-end tests and fast, isolated feedback.

## Coverage: measure the change, not the repository

- Gate on **diff coverage**: 70 to 80 per cent of new and changed lines, for example `diff-cover coverage.xml --compare-branch=origin/main --fail-under=75`. Do not chase a repository-wide percentage on legacy code.
- A test without a meaningful assertion is worse than no test. Coverage shows what ran, not what was checked.
- Use mutation testing (`mutmut` for Python, Stryker for JavaScript and TypeScript) selectively, on parsers, validators, policy engines and money calculations, where a surviving mutant is a real gap.

## Behaviour-driven development

Use Gherkin (Cucumber, behave, pytest-bdd) only where people who do not write code read or write the scenarios. In a one- or two-person repository it adds a layer to maintain without a reader. Keep existing feature suites passing, write new tests directly in the test runner, and refactor step definitions towards business actions ("place an order") rather than UI steps ("click the button").

## End-to-end tests without flakes or runaway cost

- Run Playwright on one browser (Chromium) in pull requests and only when UI or API paths change, using the workflow's `paths:` filter; keep the full browser matrix for releases.
- Use web-first assertions (`await expect(locator).toBeVisible()`) and user-facing locators (`getByRole`, `getByLabel`), never fixed sleeps (`waitForTimeout`) or brittle CSS and XPath selectors.
- Set retries to 1 in CI and capture traces `on-first-retry`, so a flaky test is visible rather than hidden.

## Test data

- Build data with factory functions or small dataclasses, not large static JSON fixtures. Use [synthetic data](../security/sensitive-data.md#generate-test-data-do-not-mask-production-data) only.
- Use golden files or snapshots (syrupy, Vitest snapshots) for complex generated output such as Markdown, JSON or templates, and read every snapshot diff before accepting it with `-u`.

## Infrastructure tests without cloud spend

`terraform test` (Terraform 1.6 and later) with `mock_provider` blocks (1.7 and later) tests module logic without creating resources. Reserve Terratest or live `apply` tests for major module changes and run them by hand or on release, never on every pull request: they cost money, take minutes and can leave resources behind.

## Sources

Read on 2026-12-09.

- Ham Vocke, [The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html) (martinfowler.com, 2018); Google Testing Blog, [Code Coverage Best Practices](https://testing.googleblog.com/2020/08/code-coverage-best-practices.html) (2020).
- Playwright [best practices](https://playwright.dev/docs/best-practices); Cucumber [anti-patterns](https://cucumber.io/docs/guides/anti-patterns/).
- HashiCorp [Terraform tests](https://developer.hashicorp.com/terraform/language/tests) and [mocks](https://developer.hashicorp.com/terraform/language/tests/mocking).
- [diff-cover](https://github.com/Bachmann1234/diff_cover) (Apache 2.0).
