# Security and testing

Recommended defaults. Apply controls in proportion to the project and document who owns them; a checklist alone is not proof of security or readiness.

- Keep credentials and sensitive data out of repositories, examples and logs. Use an appropriate secrets store and least-privilege access. Rotate an exposed credential; deleting it from history is not sufficient.
- Review trust boundaries and material threats for significant changes. Validate inputs and outputs, keep dependencies current through a deliberate process, and record unresolved risks.
- Test changed behaviour and important failure cases with the smallest relevant automated checks. Make tests independent and reproducible where practical; include passing and failing examples for custom validators.
- Run suitable lint, tests and security checks in CI when a project has executable code. Record commands and requirements in the project, and investigate failures rather than silently bypassing them.
- Use a documented private channel for vulnerability reports. Configure branch and deployment safeguards only after confirming the project's access model and available reviewers.
- Report checks actually performed, failures, exclusions and limitations. An AI review or a passing single check is not independent security assurance.

See [AI development](ai-development.md) for agent-specific risks and evaluation, and [Git workflow](development-workflow.md) for review and branch safeguards.
