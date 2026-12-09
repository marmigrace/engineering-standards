# Sensitive and real-world data in repositories

How to classify data, what never goes into Git, what to use instead, and what to do when real data has already been committed. Private repositories are not a safe place for real data: visibility changes, leaked tokens, forks, clones and AI assistants that index a workspace all expose them.

**Baseline controls:** [BL-06](../baseline/index.md#bl-06-no-committed-secrets) (secret patterns), [BL-17](../baseline/index.md#bl-17-no-captures-dumps-or-build-output) (captures, dumps and build output, checked automatically) and [BL-53](../baseline/index.md#bl-53-synthetic-examples-and-test-data) (synthetic examples, checked in review).

## Classify before you commit

Use four levels. The level decides where data may live, not how careful you feel.

| Level | Examples | Where it may live |
| --- | --- | --- |
| Public | Documentation, synthetic examples, published diagrams | Any repository, including public ones |
| Internal | Working notes with no personal or system details | Private repositories |
| Confidential | Credentials, personal information, internal addresses and hostnames, logs or captures from real systems, client or employer material | A secrets store or access-controlled storage, never Git |
| Restricted | Health or biometric data, video of people, production secrets, regulated records | Purpose-built storage with an owner and retention rule, never Git or a personal cloud drive |

The levels follow ISO/IEC 27001:2022 Annex A 5.12 (classification of information) and 8.33 (test information). When you are unsure, treat the data as the higher level.

## Use placeholders that cannot collide with real systems

- **Addresses:** use the documentation ranges `192.0.2.0/24`, `198.51.100.0/24` and `203.0.113.0/24` (RFC 5737) and `2001:db8::/32` for IPv6 (RFC 3849). Private ranges such as `10.0.0.0/8` are fine for *designed* address plans, for example a Terraform virtual network, but not when copied from a live network.
- **Names:** use `example.com`, `example.org`, `.test`, `.example` or `.invalid` (RFC 2606). Do not commit real internal hostnames, MAC addresses, serial numbers or device IDs.
- **People:** invent them. Never copy a person's name, email, phone number or identifier from a real system into a fixture.

## Generate test data; do not mask production data

- Generate fixtures from scratch with a fixed seed so tests are repeatable, for example `Faker` with `Faker.seed(1234)` in Python or a small factory function.
- Use a statistical generator (for example SDV) only when distributions matter, and record that data synthesised *from* real records can still leak them; it is not automatically de-identified.
- Masking names while keeping timestamps, addresses and device IDs is not de-identification. NIST SP 800-188 and the OAIC's [De-identification and the Privacy Act](https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/handling-personal-information/de-identification-and-the-privacy-act) guide treat information that can still be linked back to a person as personal information.
- APP 11 requires an APP entity to take reasonable steps to protect the personal information it holds, and copies of real personal information in test environments widen the exposure. This standard's rule is to generate test data instead; that is engineering judgement, not an OAIC requirement.

## Keep captures, dumps and build output out of Git

The BL-17 check fails on packet captures (`.pcap`, `.pcapng`, `.har`), recordings (`.mp4`, `.mov`, `.avi`, `.mkv`), database files and dumps (`.sqlite`, `.db`, `.bak`, `.dump`), compiled output (`.pyc`, `.class`, `.o`, `.exe`, `.dll`, `.so`) and any file over 10 MB. Add the same patterns to `.gitignore` and, if the project uses pre-commit, the `check-added-large-files` hook:

```yaml
- repo: https://github.com/pre-commit/pre-commit-hooks
  rev: <full commit SHA>  # v6.0.0
  hooks:
    - id: check-added-large-files
      args: ["--maxkb=10240"]  # 10 MB, the same limit as BL-17
```

The shipped pre-commit template names hook versions by tag for readability; run `pre-commit autoupdate --freeze` to pin them to commit SHAs, because a hook repository runs as code on every developer machine. If a file is genuinely needed, for example a small sanitised sample, record it as a BL-17 exception with the reason.

## When real data has been committed

1. **Rotate first.** Revoke and replace any credential, token or session cookie straight away. Treat anything pushed to a remote as compromised, whatever you do to history.
2. **Decide whether history matters.** For a repository nobody else has cloned, deleting and recreating it from a clean copy can be simpler than rewriting.
3. **Rewrite with `git filter-repo`**, not `git filter-branch` (which Git's own documentation discourages). For example `git filter-repo --invert-paths --path-glob '*.pcap'` or `--replace-text replacements.txt` for strings. Keep an offline `git bundle` of the original first, stored as Confidential.
4. **Force-push every branch and tag**, then ask GitHub Support to remove cached views and pull request references (`refs/pull/*`), which a force-push does not touch. Forks and existing clones keep the old commits.
5. **Record what happened** in the repository's issue tracker without repeating the sensitive values.
6. **Check the Notifiable Data Breaches scheme.** If the data is personal information held by an APP entity, and you suspect an eligible data breach, assess it within 30 days; if it is eligible, notify the OAIC and the affected individuals (*Privacy Act 1988* (Cth) Part IIIC; [OAIC guidance](https://www.oaic.gov.au/privacy/notifiable-data-breaches)). Individuals acting in a personal capacity and small businesses under the A$3 million threshold are generally outside the scheme, but check the exceptions, and tell affected people where harm is plausible.

## Australian privacy note

From 10 December 2026, APPs 1.7 to 1.9 (added by the *Privacy and Other Legislation Amendment Act 2024*) require an APP entity's privacy policy to include additional information if it has arranged for a computer program to make, or do a thing that is substantially and directly related to making, a decision that could reasonably be expected to significantly affect the rights or interests of an individual, using personal information about that individual ([APP 1 guidelines, paragraph 1.35](https://www.oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines/chapter-1-app-1-open-and-transparent-management-of-personal-information)). Two other principles matter when real data meets an assistant or a cloud service: APP 11 (reasonable steps to keep personal information secure) and APP 8 (before disclosing personal information to an overseas recipient, such as a model provider processing outside Australia, take reasonable steps to ensure it handles the information in line with the APPs). Small businesses under the A$3 million turnover threshold are generally exempt, with exceptions such as health services and trading in personal information. A project that never handles real personal information does not need to decide; one that does should design its notices to meet this bar.

## Sources

Read on 2026-12-09.

- IETF [RFC 5737](https://datatracker.ietf.org/doc/html/rfc5737), [RFC 3849](https://datatracker.ietf.org/doc/html/rfc3849) and [RFC 2606](https://datatracker.ietf.org/doc/html/rfc2606): documentation addresses and reserved names.
- OAIC [guide to securing personal information](https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/handling-personal-information/guide-to-securing-personal-information) and [APP 1 guidance](https://www.oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines/chapter-1-app-1-open-and-transparent-management-of-personal-information); [Privacy and Other Legislation Amendment Act 2024](https://www.legislation.gov.au/C2024A00128/asmade) (APPs 1.7 to 1.9 commence 10 December 2026).
- NIST [SP 800-122](https://csrc.nist.gov/pubs/sp/800/122/final) (protecting PII) and [SP 800-188](https://csrc.nist.gov/pubs/sp/800/188/final) (de-identifying datasets).
- GitHub: [removing sensitive data from a repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository); [git-filter-repo](https://github.com/newren/git-filter-repo).
- [ISO/IEC 27001:2022](https://www.iso.org/standard/27001) Annex A 5.12 and 8.33 (titles only; the standard is paid).
