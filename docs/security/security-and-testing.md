# Security and testing

Recommended defaults. Apply controls in proportion to the project and document who owns them; a checklist alone is not proof of security or readiness.

- Keep credentials and sensitive data out of repositories, examples and logs. Use an appropriate secrets store and least-privilege access. Rotate an exposed credential; deleting it from history is not sufficient.
- Review trust boundaries and material threats for significant changes. Validate inputs and outputs, keep dependencies current through a deliberate process, and record unresolved risks.
- Test changed behaviour and important failure cases with the smallest relevant automated checks. Make tests independent and reproducible where practical; include passing and failing examples for custom validators.
- Run suitable lint, tests and security checks in CI when a project has executable code. Record commands and requirements in the project, and investigate failures rather than silently bypassing them.
- Use a documented private channel for vulnerability reports. Configure branch and deployment safeguards only after confirming the project's access model and available reviewers.
- Report checks actually performed, failures, exclusions and limitations. An AI review or a passing single check is not independent security assurance.

## CI and supply chain

- Give workflows and identities only the permissions they need. Pin third-party actions to reviewed full commit SHAs and maintain an update process. Avoid executing untrusted pull request code with privileged triggers, credentials or write tokens.
- Use short-lived, federated credentials for cloud deployment where supported; scope access to the workload and environment. Protect production environments and approve deployment plans before applying.
- Select secret, dependency and code scanning for the project's stack and GitHub plan. Verify that scans run on the intended changes, review findings and document justified exceptions. Do not treat skipped checks as passed security reviews.
- Treat state, deployment plans and logs as potentially sensitive. Limit access and retention, and avoid publishing them as public build artefacts.

### Free scanner stack

Private repositories on a personal plan do not get GitHub's paid secret and code scanning, so the baseline relies on free tools. Run them from the repository's check command (and so in its existing CI job), not as extra workflows, so Actions minutes stay flat. Add only the rows that match the repository's content.

| Concern | Tool | Baseline control | Notes |
| --- | --- | --- | --- |
| Secrets | [Gitleaks](https://github.com/gitleaks/gitleaks) (MIT), in pre-commit and the check command | [BL-23](../baseline/index.md#bl-23-local-secret-scanning) | Add a custom rule for private IP ranges and hostnames in repositories with legacy configuration ([sensitive data](sensitive-data.md)). |
| Vulnerable dependencies | [OSV-Scanner](https://github.com/google/osv-scanner) (Apache 2.0) | [BL-10](../baseline/index.md#bl-10-automated-dependency-updates), [BL-14](../baseline/index.md#bl-14-security-alerts-and-scanning) | Reads lock files for most ecosystems; see [language profiles](../delivery/language-profiles.md). Dependabot alerts cover the same ground on GitHub. |
| Code (SAST) | CodeQL where it is free (public repositories); otherwise [Semgrep Community Edition](https://semgrep.dev/products/community-edition/) or its fork [Opengrep](https://www.opengrep.dev/) | [BL-22](../baseline/index.md#bl-22-static-analysis) | Both engines are LGPL 2.1. The Semgrep-maintained rules have their own licence that limits use in competing commercial products; internal use is fine, but check it before redistributing rules. |
| Infrastructure and Dockerfiles | [Checkov](https://github.com/bridgecrewio/checkov) or `trivy config` | [BL-30](../baseline/index.md#bl-30-infrastructure-as-code), [BL-27](../baseline/index.md#bl-27-container-images) | Pick one per repository. |
| Workflows | [zizmor](https://github.com/zizmorcore/zizmor) | [BL-22](../baseline/index.md#bl-22-static-analysis) | Already in the repository kit's checks. |

A scanner that cannot run (no network, a missing binary) must fail the check or say it was skipped; a silent skip is not a pass.

For repositories with the necessary GitHub security features and permissions, consider [GitHub Policy as Code](https://github.com/advanced-security/policy-as-code) to evaluate selected security findings against agreed thresholds. Secret-scanning and Dependabot alert access requires a suitably scoped GitHub App or personal access token, not just the Actions token. Review licensing, permissions and token handling first; configure errors or unavailable results as unresolved, not as evidence of a clean scan. This starter does not install or enable it.

## Reporting

Follow [SECURITY.md](https://github.com/marmigrace/engineering-standards/blob/main/SECURITY.md). GitHub private vulnerability reporting must be enabled separately on each public repository; copying the file does not configure it. Private repositories need another documented private route.

See [AI development](../ai/ai-development.md) for agent-specific risks and evaluation, and [Git workflow](../delivery/development-workflow.md) for review and branch safeguards.

Source: [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use).
