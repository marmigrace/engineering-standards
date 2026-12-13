# Containers and dev containers

How to build, pin and scan container images, and how to keep dev containers and Codespaces reproducible and inside the plan's free quota.

**Baseline control:** [BL-27](../baseline/index.md#bl-27-container-images): every base image names a version tag (never `latest`) and the final stage runs as a non-root user, checked automatically; digests and scanning are checked in review.

## Build small, non-root images

- Use multi-stage builds so compilers and build tools never reach the runtime stage.
- Start from a minimal base: a `-slim` official image, distroless or another maintained minimal image. For Python with C extensions, prefer Debian `-slim` over Alpine, whose musl libc often forces source builds.
- Create a user and switch to it with `USER` in the final stage. Distroless `:nonroot` images ship one (UID 65532).
- Add a `HEALTHCHECK` (or the platform's probe) for long-running services, and a strict `.dockerignore` that excludes `.git`, `.env*`, tests and caches.
- Never put secrets in `ENV` or `ARG`: build arguments remain in the image history. Use BuildKit secret mounts (`RUN --mount=type=secret,id=token ...`) at build time and environment variables or a secrets store at run time.

```dockerfile
FROM python:3.13-slim@sha256:<digest> AS build
WORKDIR /src
COPY pyproject.toml uv.lock ./
RUN pip install --no-cache-dir uv && uv export --frozen -o requirements.txt \
    && pip wheel --no-cache-dir -r requirements.txt -w /wheels

FROM python:3.13-slim@sha256:<digest>
RUN useradd --create-home --uid 10001 app
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels
USER app
```

## Pin everything by digest or SHA

On 19 March 2026 an attacker with stolen credentials force-pushed 76 of the 77 version tags of `aquasecurity/trivy-action` and all tags of `aquasecurity/setup-trivy` to credential-stealing code, and published a malicious Trivy release (GHSA-69fq-xp46-6x23). Workflows pinned to a full commit SHA were not affected; the releases protected by GitHub's immutable releases (Trivy v0.69.3 and trivy-action 0.35.0) were not altered. The advisory also warns that a SHA is safe only if the commit is a known-good one: a `trivy-action` commit from before 9 April 2025 could pull a malicious `setup-trivy` during the exposure window, so pin to a commit you have checked, not merely any SHA.

- Pin third-party Actions to full 40-character commit SHAs with the version in a comment ([BL-08](../baseline/index.md#bl-08-actions-pinned-to-shas)), and check workflows with [zizmor](https://github.com/zizmorcore/zizmor).
- Pin base images by tag **and** digest for anything you release (`python:3.13-slim@sha256:...`); let Dependabot or Renovate update the digest. The BL-27 check requires at least a tag; review requires the digest for released images.
- Do not use moving tags such as `latest` or `lts`; they change under you.

## Scan and describe what you ship

- Lint Dockerfiles with [hadolint](https://github.com/hadolint/hadolint).
- Generate an SBOM (SPDX or CycloneDX) with [Syft](https://github.com/anchore/syft) and scan it with [Grype](https://github.com/anchore/grype) or Trivy; fail on fixable Critical findings. All are free and run locally, so this fits the existing check command without new workflows.

```sh
syft dir:. -o cyclonedx-json=sbom.json
grype sbom:sbom.json --only-fixed --fail-on critical
```

- Attach the SBOM and a build provenance attestation to released images ([BL-25](../baseline/index.md#bl-25-build-provenance)).

## Dev containers and Codespaces

- Keep `.devcontainer/devcontainer.json` in the repository with a pinned image or feature versions, only the extensions the project needs, and a `postCreateCommand` that installs dependencies and pre-commit hooks.
- Use Docker Compose (`compose.yaml`) for local multi-service stacks, such as an app with PostgreSQL, and keep `.env` files out of Git ([BL-05](../baseline/index.md#bl-05-ignore-local-secrets)).
- Codespaces on a personal plan include a monthly allowance of core hours and storage; check the current figures on GitHub's billing page. Set the Codespaces spending limit to zero, an idle timeout of 30 minutes or less, delete stopped codespaces you no longer need (they still use storage), and do not enable prebuilds on personal repositories (they consume storage and compute).

For the full discovery, installation and evidence process, see [Engineering workspace readiness](../delivery/starter-setup.md#engineering-workspace-readiness). The plan owner sets compute and storage limits. Do not change organisation policies or billing settings from an installer.

## Sources

Read on 2026-12-09.

- GitHub advisory [GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) (CVE-2026-33634), Trivy supply-chain compromise, March 2026.
- Docker [building best practices](https://docs.docker.com/build/building/best-practices/) and [build secrets](https://docs.docker.com/build/building/secrets/); [Development Containers specification](https://containers.dev/).
- GitHub [Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces).
- NIST [SP 800-190](https://csrc.nist.gov/pubs/sp/800/190/final), application container security guide.
