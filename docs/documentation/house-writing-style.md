# House writing style

Plain rules for clear, professional documentation. This page is for writers who use English as a second language, and for anyone who wants short, direct text. After reading it, you can write and review a page that readers understand the first time. It adds to [writing and documentation](writing-and-documentation.md); it does not replace it. Use Australian English.

Good style is clear text, not clever text. Short sentences are easy to read, easy to translate and easy to review.

## Rules

**Sentences**

1. Keep one idea in each sentence. A cause and its effect are one idea, so keep them together with "because", "so" or "but". Split a sentence that holds two unrelated ideas. In steps, aim for 20 words or fewer.
2. Put the actor first: "The job writes the log", not "The log is written by the job".
3. Use the active voice and the present tense. Use the passive only when the actor does not matter or is unknown.
4. Use common words: "use", not "utilise". Avoid idioms and jokes in rules, steps and reference pages, because readers who translate the page will not get them. A README opening or a post can follow the project's own voice.
5. Cut words that add no meaning: very, quite, really, basically, just.
6. Use one hedge at most in a sentence. "May" or "might", not "may possibly perhaps".
7. Put the condition before the instruction: "If the build fails, check the log."

**Words and names**

8. Define each term once, where you first use it. Then use that term every time.
9. Do not swap names for the same thing. If it is a "workspace" in line 1, it is not a "project" in line 9.
10. Spell out an acronym on first use, unless every reader already knows it.
11. Write numbers and units exactly: "30 seconds", "2 GB", "version 3.2". Avoid "a few", "soon" and "large".
12. Say who does the action when it matters. Do not invent a person or role.

**Order and structure**

13. Say what to do first, then why. Put the answer in the first two lines.
14. Open with the outcome: what the reader will have done or decided. Do not open with a greeting, a promise of what is coming or a restatement of the title.
15. Do not close with a summary of what you just said or an offer of more help.
16. Write headings that say what the section does: "Restore a backup", not "Overview of backups".
17. Use a numbered list for steps in order. Use a bullet list for items with no order.
18. Give each step one action, and the result the reader should see below it.
19. Put a command, path or value in code font and copy it exactly.
20. Show the example before the rule. Put the command or snippet first, then explain it.
21. Record a decision and its reason in the same place. List the option you rejected and why.
22. Link to reference material instead of pasting it into a task. Say what you left out on purpose.
23. Add a diagram only where words are clumsy, such as a flow or a boundary. Label every arrow with a verb.

**Paragraphs**

- Open each paragraph with its claim. Each sentence after it proves, explains or limits that claim.
- Test it: swap two sentences. If nothing breaks, the logic is missing, or it should be a list.
- Say a limit once, beside the claim it limits.

**One page, one job**

24. Give each page one job, using the four [Diátaxis](https://diataxis.fr/) types: tutorial (learn by doing), how-to guide (finish a task), reference (look up facts) or explanation (understand why).
25. Do not mix types. If a page teaches and also gives steps, split it, and link between the two.
26. Say in the opening lines who the page helps and what they can do after reading it.

## Phrases to avoid

These phrases are common in machine-written text. Readers notice them and trust the page less. Replace them with the plain version.

| Avoid | Write |
| --- | --- |
| "It is important to note that" | Delete it. State the point. |
| "In today's fast-paced world" | Delete it. |
| "Let's dive in" or "delve into" | Delete it. Start with the point. |
| "Leverage", "utilise", "harness" | "use" |
| "Seamless", "robust", "powerful", "cutting-edge" | Say what it does, with a number if you have one. |
| "Not just X, but Y" | State Y. |
| "In conclusion" or "To summarise" | Delete the last paragraph if it repeats. |
| "I hope this helps" | Delete it. |
| Three adjectives or three examples in a row, every time | Use the number that is true. |
| Long dashes used for every aside | Use a full stop or a comma. |

## Before and after

Each pair keeps the meaning and the certainty, and drops the filler. The After examples also add specifics that the Before text does not have.

Before: "It is important to note that the deployment process may potentially fail if the configuration has not been properly validated. In order to leverage the full power of the pipeline, it is recommended that you perform a robust validation step."

After: "The deployment may fail if the configuration is invalid. Run `python3 scripts/check.py` before you deploy." (15 words, not 40.)

Runbook step. Before: "It is recommended that prior to the execution of the test suite the operator should ensure the backend state is in a proper condition."
After: "Step 3. Run `terraform state list`. Expect the resource list, not a lock error. If you see a lock error, go to step 3a."

Pull request. Before: "This PR refactors some things in the test kit and also fixes issues that were found."
After: "Why: module tests failed when two runs shared one state file. What: each run now gets its own workspace. Check: run `make test` twice in parallel; both pass. Not in scope: CI changes."

Decision record. Before: "It was decided that a decision would be made to adopt the use of Terraform tests going forward where feasible."
After: "Decision: we use native `terraform test` for module checks. Reason: no extra tool to maintain. Rejected: Terratest, because it needs Go and a separate toolchain."

## Reviewer checklist

1. Can you state the page's one job in one sentence, and is it one Diátaxis type?
2. Does each sentence hold one idea, does each paragraph argue one claim, and does each step hold one action?
3. Is every term defined once and used the same way after that?
4. Are numbers, units, versions and commands exact?
5. Is there any filler opener, closer or phrase from the table above?

## Disclosure

Writing help from tools is fine. This page is about clarity, not about hiding how a page was made. Follow any disclosure rule that applies, such as the AI assistance section of the [pull request template](https://github.com/marmigrace/engineering-standards/blob/main/.github/PULL_REQUEST_TEMPLATE.md). A person must read the text, check the facts and own the result.

## Sources

Paraphrased, not copied: [Google developer documentation style guide](https://developers.google.com/style), [Microsoft Writing Style Guide](https://learn.microsoft.com/en-us/style-guide/welcome/), [GOV.UK writing guidelines](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/) and [Diátaxis](https://diataxis.fr/).
