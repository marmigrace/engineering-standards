# AI content, licensing and governance

Licence what you publish, label what AI made, stay inside Australian copyright law when summarising other people's material, and keep a one-page record of each AI system.

**Baseline controls:** [BL-54](../baseline/index.md#bl-54-licence-and-ai-disclosure) (licence and disclosure) and [BL-49](../baseline/index.md#bl-49-system-card) (system card), both checked in review. **Template:** [`templates/system-card.md`](https://github.com/marmigrace/engineering-standards/blob/main/templates/system-card.md).

## Licence every public repository

Without a licence, others may view and fork a public repository on GitHub under [GitHub's Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service), but have no right to copy, change or reuse it elsewhere beyond what the law allows.

- **Code:** MIT, or Apache 2.0 when an explicit patent grant matters.
- **Prose, diagrams, images, audio and notes:** CC BY 4.0. Creative Commons advises against its licences for software, and software licences do not fit media well.
- **Mixed repositories:** state both licences in `LICENSE` (or `LICENSE` plus `LICENSE-docs`) and say in the README which applies to what.
- **Deliberately not open:** say "All rights reserved" in the README so nobody has to guess. Private repositories need no licence file.
- **Who owns AI-assisted work:** Australian copyright protects work with a human author who contributed independent intellectual effort ([Arts Law Centre](https://www.artslaw.com.au/information-sheet/artificial-intelligence-ai-and-copyright/)), and the Attorney-General's Department is still seeking [certainty on how copyright applies to AI-generated material](https://www.ag.gov.au/rights-and-protections/copyright/copyright-and-artificial-intelligence-reference-group-cairg). Output you directed, selected and edited is more likely to be protected than raw generated output, so a licence over purely AI-generated material may add nothing. Record the human contribution, do not claim exclusivity over generated material, and check generated code for copied licensed code, because a model can reproduce code from its training data under a licence you have not accepted.

## Label AI-generated content

- Say plainly when published images, audio, video or text were generated with AI, for example "Generated with AI and reviewed by the author", in the caption, show notes or README.
- Keep any Content Credentials (C2PA) or watermarks the generating tool embeds, but do not rely on them: many platforms strip metadata on upload, so the visible label is what counts.
- Follow each platform's own disclosure rules for realistic synthetic media.

## Australian copyright: fair dealing, not fair use

Australia has no general fair use defence. The *Copyright Act 1968* (Cth) allows fair dealing only for specific purposes: research or study, criticism or review, parody or satire, reporting news, and a few others. Publishing notes, diagrams or AI-generated podcasts derived from a paid course or textbook usually falls outside "research or study", which covers your own study, not distribution.

- Explain concepts in your own words and structure, and cite public primary sources such as standards and official documentation.
- Do not republish course slides, figures, exam questions or substantial passages, and do not feed them into a generator whose output you publish.
- When unsure whether material may be used, leave it out. In October 2025 the Attorney-General announced that the government is not considering a text and data mining exception in Australian copyright law ([Attorney-General's Department](https://www.ag.gov.au/rights-and-protections/copyright/copyright-and-artificial-intelligence-reference-group-cairg), [media release](https://ministers.ag.gov.au/media-centre/albanese-government-ensure-australia-prepared-future-copyright-challenges-emerging-ai-26-10-2025)); licensing options are still being explored, so assume no exception covers your use and take the conservative line.

## Governance in proportion

The Australian Government's [Guidance for AI Adoption](https://www.ai.gov.au/staying-safe-and-responsible/essential-ai-practices/guidance-ai-adoption-implementation-guidance) (21 October 2025) condenses the earlier Voluntary AI Safety Standard's ten guardrails into six essential practices: decide who is accountable, understand impacts and plan accordingly, measure and manage risks, share essential information, test and monitor, and maintain human control. It is voluntary. For an individual or small team, this page's own reading of them is:

1. **Accountability:** name the owner of each AI system.
2. **Risk:** do a short impact check before launch: who could be affected, how badly, and what limits that.
3. **Data:** know where training, tuning and retrieval data came from and whether it includes personal information.
4. **Testing and monitoring:** evaluate before release and after changes ([BL-40](../baseline/index.md#bl-40-evaluate-before-changing)).
5. **Human oversight:** a person reviews consequential outputs and irreversible actions ([BL-57](../baseline/index.md#bl-57-agent-limits-and-approvals)).
6. **Transparency:** tell people when they are dealing with AI and label AI-generated content.

Record these in `docs/system-card.md` for every repository with a model-driven feature. ISO/IEC 42001 is a useful checklist of questions for the impact section; certification is for organisations with a management system and is not expected here. If the system makes or substantially assists decisions about people using personal information, see the [APP 1.7 note](../security/sensitive-data.md#australian-privacy-note).

## Sources

Read on 2026-12-09.

- Australian Government, [Guidance for AI Adoption](https://www.ai.gov.au/staying-safe-and-responsible/essential-ai-practices/guidance-ai-adoption-implementation-guidance) and [introduction to the Voluntary AI Safety Standard](https://www.industry.gov.au/publications/voluntary-ai-safety-standard/introduction-standard) (which records the 21 October 2025 publication).
- *Copyright Act 1968* (Cth) fair dealing provisions (ss 40 to 42 and 103A to 103C); Australian Copyright Council [fact sheets](https://www.copyright.org.au/).
- [Choose a License](https://choosealicense.com/) and Creative Commons [licence list](https://creativecommons.org/share-your-work/cclicenses/) and [FAQ on software](https://creativecommons.org/faq/).
- [C2PA specifications](https://spec.c2pa.org/) (Content Credentials); [ISO/IEC 42001:2023](https://www.iso.org/standard/42001) (title and scope only; the standard is paid).
