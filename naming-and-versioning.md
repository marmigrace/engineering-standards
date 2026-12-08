# Naming and versioning

Recommended defaults; each project should document its public interface and any required exceptions.

## Files and documents

- Use clear, stable names. Prefer lowercase kebab-case for new general documentation and folders; preserve names required by tools, languages or an established project convention.
- Keep one identified master for each deliverable. Use version control for its history, and avoid `final`, `new` or version numbers in ordinary working file names. Dated snapshots and externally required release artefacts are legitimate exceptions.
- Treat generated outputs as views when a project has an agreed source and reproducible build. Do not overwrite another person's changes in a generated or externally edited copy without reconciling them.
- Record document status, owner and version where the project needs them. A draft, review score or generated file is not an approval.

## Software and releases

- Choose and document a versioning scheme that suits the project. For a versioned public API, [Semantic Versioning](https://semver.org/) is an option: incompatible API changes increment the major version, backwards-compatible additions the minor, and backwards-compatible fixes the patch.
- Define the public API and compatibility policy before claiming semantic versioning. Document breaking changes, migration steps and release notes; do not assume every documentation or internal change requires a release.
- Tag and release the version actually built and validated. Preserve traceability to the source commit and record known limitations. Do not change published release history without an agreed process.

The private AI workspace's [file naming and format standard](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/file-naming-and-format-standard.md) is the source for its own specific document rules and exceptions; those are not automatically universal.
