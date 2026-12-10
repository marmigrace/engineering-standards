# Threat modelling

A short, living threat model for ordinary systems: web apps, APIs, pipelines and cloud workloads. For model-driven features, add the AI-specific review in [BL-43](../baseline/index.md#bl-43-ai-threat-review).

**Baseline control:** [BL-26](../baseline/index.md#bl-26-threat-model-when-the-design-changes) (checked in review). **Template:** [`templates/threat-model.md`](https://github.com/marmigrace/engineering-standards/blob/main/templates/threat-model.md).

## When to write or update one

Write or update `docs/threat-model.md` in the same pull request when a change:

- adds a trust boundary, for example a new service, network zone or tenant;
- adds an internet-facing endpoint;
- stores or processes a higher [data classification](sensitive-data.md#classify-before-you-commit);
- changes authentication or authorisation;
- adds a third-party integration, webhook or tool an agent can call.

A change that fires none of these needs no threat-model edit. Say so in the pull request if a reviewer might wonder.

## The method

1. **Answer the four questions** of the Threat Modeling Manifesto: what are we working on, what can go wrong, what are we going to do about it, and did we do a good enough job.
2. **Draw the data flow** with its trust boundaries in [draw.io](../architecture/drawio.md), saved as an editable `.drawio.svg` next to the code so it changes with it.
3. **Walk STRIDE per element**: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service and Elevation of privilege, for each process, store and flow that crosses a boundary. A small system takes one to two hours.
4. **Add LINDDUN GO** when the system handles personal information (Confidential or Restricted data about people). It covers privacy threats STRIDE misses, such as linkability and identifiability.
5. **Link each mitigation to evidence.** A threat is Mitigated only when its row links to a test, a policy, an IaC resource or a CI check. Otherwise it stays Open.
6. **Record accepted risks** with the reason and a review date.

Skip PASTA and other heavy, multi-stage methods for one-person or small-team work. A specific row ("an attacker replays the webhook to `POST /orders` because it has no signature check") beats a generic list ("SQL injection").

## Tools

Markdown tables and an uncompressed draw.io diagram are the default: they diff cleanly and open in the browser or VS Code. [OWASP Threat Dragon](https://owasp.org/www-project-threat-dragon/) is a free, maintained option when a visual editor helps; its JSON model can live in the repository. Threat-modelling-as-code tools such as pytm and Threagile earn their keep only across many services. Avoid formats that diff poorly, such as the Windows-only Microsoft Threat Modeling Tool's `.tm7` files, for repository-based work.

## Review

Treat the threat model as code. The pull request template's validation section is where the author says which trigger fired and what changed in the model. Reviewers check that new threats link to evidence and that nothing marked Mitigated lost its link.

## Sources

Read on 2026-12-09.

- [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/) (2020): the four questions and values.
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) and [OWASP Threat Dragon](https://owasp.org/www-project-threat-dragon/).
- [LINDDUN](https://linddun.org/) privacy threat modelling, including LINDDUN GO.
- Adam Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014): STRIDE per element.
- NIST SP 800-154 (data-centric threat modelling) is still an initial public draft from 2016; it is not cited as a standard here.
