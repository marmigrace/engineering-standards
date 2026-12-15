# House writing style

Plain rules for clear, professional documentation. This page is for writers who use English as a second language, and for anyone who wants short, direct text. It adds to [writing and documentation](writing-and-documentation.md); it does not replace it. Use Australian English.

Good style is clear text, not clever text. Short sentences are easy to read, easy to translate and easy to review.

## Rules

**Sentences**

1. Keep one idea in each sentence. Aim for 20 words or fewer.
2. Put the actor first: "The job writes the log", not "The log is written by the job".
3. Use the active voice. Use the passive only when the actor does not matter or is unknown.
4. Use common words. Write "use", not "utilise"; "start", not "commence".
5. Cut words that add no meaning: very, quite, really, basically, just.
6. Use one hedge at most in a sentence. "May" or "might", not "may possibly perhaps".
7. Put the condition before the instruction: "If the build fails, check the log."
8. Avoid idioms and jokes. Readers who translate the page will not get them.

**Words and names**

9. Define each term once, where you first use it. Then use that term every time.
10. Do not swap names for the same thing. If it is a "workspace" in line 1, it is not a "project" in line 9.
11. Spell out an acronym on first use, unless every reader already knows it.
12. Write numbers and units exactly: "30 seconds", "2 GB", "version 3.2". Avoid "a few", "soon" and "large".
13. Write dates in full, such as 16 December 2026.
14. Use the product name as its owner writes it.
15. Say who does the action when it matters. Do not invent a person or role.

**Order and structure**

16. Say what to do first, then why. Put the answer in the first two lines.
17. Start with the point. Do not open with a greeting, a promise of what is coming or a restatement of the title.
18. Do not close with a summary of what you just said or an offer of more help.
19. Write headings that say what the section does: "Restore a backup", not "Overview of backups".
20. Use a numbered list for steps in order. Use a bullet list for items with no order.
21. Give each step one action and, where it helps, the result the reader should see.
22. Put a command, path or value in code font and copy it exactly.
23. Use sentence case for headings.

**One page, one job**

24. Give each page one job, using the four [Diátaxis](https://diataxis.fr/) types: tutorial (learn by doing), how-to guide (finish a task), reference (look up facts) or explanation (understand why).
25. Do not mix types. Link to the other page instead of explaining it again.
26. Say in the opening lines who the page helps and what they can do after reading it.
27. Link to the source for any claim that can change, and say when you checked it.
28. State what you do not know. Do not turn a guess into a fact.
29. Make link text say where the link goes, not "click here".
30. Keep tables for facts that compare. Do not use them for sentences.

## Phrases to avoid

These phrases are common in machine-written text. Readers notice them and trust the page less. Replace them with the plain version.

| Avoid | Write |
| --- | --- |
| "It is important to note that" | Delete it. State the point. |
| "In today's fast-paced world" | Delete it. |
| "Let's dive in" or "delve into" | "This page shows" |
| "Leverage", "utilise", "harness" | "use" |
| "Seamless", "robust", "powerful", "cutting-edge" | Say what it does, with a number if you have one. |
| "Not just X, but Y" | State Y. |
| "In conclusion" or "To summarise" | Delete the last paragraph if it repeats. |
| "I hope this helps" | Delete it. |
| Three adjectives or three examples in a row, every time | Use the number that is true. |
| Long dashes used for every aside | Use a full stop or a comma. |

## Before and after

Before:

> It is important to note that the deployment process may potentially fail if the configuration has not been properly validated. In order to leverage the full power of the pipeline, it is recommended that you perform a robust validation step.

After:

> The deployment fails if the configuration is invalid. Run `python3 scripts/check.py` before you deploy.

The after text is 14 words, not 40. It says what happens, then what to do.

## Reviewer checklist

1. Can you state the page's one job in one sentence, and is it one Diátaxis type?
2. Does each sentence hold one idea, and does each step hold one action?
3. Is every term defined once and used the same way after that?
4. Are numbers, units, versions and commands exact?
5. Is there any filler opener, closer or phrase from the table above?

## Disclosure

Writing help from tools is fine. This page is about clarity, not about hiding how a page was made. Follow any disclosure rule that applies, such as the AI assistance section of the [pull request template](../delivery/github-templates.md). A person must read the text, check the facts and own the result.

## Sources

Paraphrased, not copied: [Google developer documentation style guide](https://developers.google.com/style), [Microsoft Writing Style Guide](https://learn.microsoft.com/en-us/style-guide/welcome/), [GOV.UK writing guidelines](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/) and [Diátaxis](https://diataxis.fr/).
