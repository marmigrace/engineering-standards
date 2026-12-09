# Releases and changelogs

How to version, record and publish a release so consumers can trust what they install. This extends the release rules in [naming and versioning](naming-and-versioning.md#software-and-releases).

**Baseline controls:** [BL-29](../baseline/index.md#bl-29-releases-and-changelogs) (this page: review, plus immutable releases as a setting) and [BL-25](../baseline/index.md#bl-25-build-provenance) (build provenance).

## Pick the version scheme by what consumers depend on

- **Semantic Versioning** (`MAJOR.MINOR.PATCH`) for anything a caller pins and relies on: packages, Terraform modules, reusable GitHub Actions and APIs.
- **Calendar Versioning** (`YYYY.MM`; the first release of a month has no suffix and later ones in the same month add `.1`, `.2` and so on) for living standards, reference bundles and note collections, where "breaking change" is fuzzy and currency matters. This repository's [baseline releases](../baseline/releases.md) use it.

## Keep a changelog people can read

- Active and Maintained repositories that publish releases keep `CHANGELOG.md` in the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format: an `Unreleased` section at the top and, per release, `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed` and `Security`.
- Documentation-only repositories may rely on GitHub's generated release notes instead.

## Automate only when the history supports it

- For active code repositories, write pull request titles as [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) (`feat:`, `fix:`, `feat!:`) and squash-merge, so each change on `main` has a meaningful message. A tool such as [release-please](https://github.com/googleapis/release-please-action), pinned to a commit SHA, can then open release pull requests that bump the version and write the changelog.
- Enforce the convention on the pull request title, not every commit; commits inside a pull request can stay informal. This applies only to repositories that squash-merge.
- Where pull requests are merged with merge commits, as in this repository, keep the changelog by hand.

## Make published releases immutable

- Enable **immutable releases** in each public repository's settings. Once a release is published its assets cannot be changed or deleted and its tag cannot be moved. In the March 2026 Trivy compromise, attackers force-pushed almost every tag of a popular Action; the two releases protected by immutable releases (Trivy v0.69.3 and trivy-action 0.35.0) were not altered (see [containers](../cloud/containers.md#pin-everything-by-digest-or-sha)).
- Never move or delete a published tag, with or without the setting. Publish a new version instead.
- Release from the commit that was built and checked, and attach a build provenance attestation for binaries, wheels and images with GitHub's [`actions/attest`](https://github.com/actions/attest) action pinned to a commit SHA ([BL-25](../baseline/index.md#bl-25-build-provenance)); `actions/attest-build-provenance` is now a wrapper over it, and its README recommends `actions/attest` for new use. Consumers verify with `gh attestation verify`. Attestations work for public repositories on any plan; private repositories need GitHub Enterprise Cloud ([attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)), so on a personal private repository record a BL-25 exception.

## Sign commits and tags

Sign with an SSH key rather than managing GPG subkeys:

```sh
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
git config --global tag.gpgsign true
```

Add the same public key to GitHub as a **signing** key, and consider vigilant mode so unsigned commits attributed to you are flagged.

## Sources

Read on 2026-12-09.

- [Semantic Versioning 2.0.0](https://semver.org/), [CalVer](https://calver.org/), [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) and [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/).
- GitHub: [immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases), [signing commits](https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-commits) and [artifact attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations).
- Trivy advisory [GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23): the releases protected by immutable releases (Trivy v0.69.3 and trivy-action 0.35.0) were not altered.
