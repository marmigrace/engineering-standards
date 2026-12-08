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

For repositories with the necessary GitHub security features and permissions, consider [GitHub Policy as Code](https://github.com/advanced-security/policy-as-code) to evaluate selected security findings against agreed thresholds. Secret-scanning and Dependabot alert access requires a suitably scoped GitHub App or personal access token, not just the Actions token. Review licensing, permissions and token handling first; configure errors or unavailable results as unresolved, not as evidence of a clean scan. This starter does not install or enable it.

## Reporting

Follow [SECURITY.md](https://github.com/marmigrace/engineering-standards/blob/main/SECURITY.md). GitHub private vulnerability reporting must be enabled separately on each public repository; copying the file does not configure it. Private repositories need another documented private route.

See [AI development](../ai/ai-development.md) for agent-specific risks and evaluation, and [Git workflow](../delivery/development-workflow.md) for review and branch safeguards.

Source: [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use).
