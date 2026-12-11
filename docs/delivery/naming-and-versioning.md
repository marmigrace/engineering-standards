# Naming and versioning

Recommended defaults; each project should document its public interface and any required exceptions.

## Files and documents

- Use clear, stable names. Prefer lowercase kebab-case for new general documentation and folders; preserve names required by tools, languages or an established project convention.
- Keep one identified master for each deliverable. Use version control for its history, and avoid `final`, `new` or version numbers in ordinary working file names. Dated snapshots and externally required release artefacts are legitimate exceptions.
- Treat generated outputs as views when a project has an agreed source and reproducible build. Do not overwrite another person's changes in a generated or externally edited copy without reconciling them.
- Record document status, owner and version where the project needs them. A draft, review score or generated file is not an approval.

- GitHub Actions workflow files, workflow names, job ids and the check names they produce follow the [GitHub Actions workflow standard](github-actions.md#naming), including how to rename a required check safely.

## Code identifiers

Follow the language's own convention, and an existing codebase's convention where it differs and is applied consistently. The linters in the [language profiles](language-profiles.md) enforce most of these.

| Language | Types and classes | Functions and methods | Variables and parameters | Constants | Files and modules |
| --- | --- | --- | --- | --- | --- |
| Python ([PEP 8](https://peps.python.org/pep-0008/#naming-conventions)) | `CapWords` | `snake_case` | `snake_case` | `UPPER_CASE` | short `snake_case` modules, lowercase packages |
| TypeScript and JavaScript ([Google TypeScript style](https://google.github.io/styleguide/tsguide.html#identifiers)) | `UpperCamelCase`, no `I` prefix on interfaces | `lowerCamelCase` | `lowerCamelCase` | `CONSTANT_CASE` for module-level constants | `kebab-case`, or the framework's convention |
| Java ([Google Java style](https://google.github.io/styleguide/javaguide.html#s5-naming)) | `UpperCamelCase`; test classes end in `Test` | `lowerCamelCase` | `lowerCamelCase` | `CONSTANT_CASE` | packages all lowercase, no underscores |
| C++ ([Google C++ style](https://google.github.io/styleguide/cppguide.html#Naming)) | `PascalCase` | `PascalCase` | `snake_case`; class data members end in `_` | `kConstantName` | `snake_case.cc` and `.h` |
| Bash ([Google shell style](https://google.github.io/styleguide/shellguide.html#naming-conventions)) | none | `snake_case` | `snake_case` | `UPPER_CASE` for constants and exported variables | lowercase, words joined with `-` or `_` |
| PowerShell ([approved verbs](https://learn.microsoft.com/en-us/powershell/scripting/developer/cmdlet/approved-verbs-for-windows-powershell-commands)) | `PascalCase` | `Verb-Noun`, an approved verb and a singular noun | `PascalCase` parameters | `PascalCase` | `Verb-Noun.ps1`; modules `PascalCase` |
| Terraform ([code standard](../cloud/terraform-terragrunt-standard.md)) | none | none | `snake_case` | none | `main.tf`, `variables.tf`, `outputs.tf` |

In every language, name things for what they mean in the domain rather than their type, spell words out unless the abbreviation is better known than the word, and phrase booleans as questions (`is_ready`, `hasAccess`). Azure resource names follow [Azure naming and tagging](../cloud/azure-naming-and-tagging.md).

## Branches, commits and pull requests

- **Branches:** `<type>/<issue>-<short-slug>` in lowercase kebab-case, for example `fix/42-login-timeout`, using the commit types below. A repository whose tooling names branches, such as an agent platform or a release tool, keeps that scheme and says so in its `AGENTS.md`.
- **Commits:** [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/): `type(scope): summary` in the imperative, for example `feat(baseline): add the drift report`. Common types are `feat`, `fix`, `docs`, `test`, `refactor`, `ci` and `chore`. Mark a breaking change with `!` or a `BREAKING CHANGE:` footer.
- **Pull requests:** a title that states the outcome, and one `Closes #n` line per issue ([linked issues](linked-issues.md)).

## Software and releases

- Choose and document a versioning scheme that suits the project. For a versioned public API, [Semantic Versioning](https://semver.org/) is an option: incompatible API changes increment the major version, backwards-compatible additions the minor, and backwards-compatible fixes the patch.
- Define the public API and compatibility policy before claiming semantic versioning. Document breaking changes, migration steps and release notes; do not assume every documentation or internal change requires a release.
- Tag and release the version actually built and validated. Preserve traceability to the source commit and record known limitations. Do not change published release history without an agreed process.

Sources: [Semantic Versioning](https://semver.org/), [Keep a Changelog](https://keepachangelog.com/), [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), [PEP 8](https://peps.python.org/pep-0008/), the [Google style guides](https://google.github.io/styleguide/) and Microsoft's [approved PowerShell verbs](https://learn.microsoft.com/en-us/powershell/scripting/developer/cmdlet/approved-verbs-for-windows-powershell-commands).
