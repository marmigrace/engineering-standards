<!--
Paste the block below into the repository's AGENTS.md, under the title.
Replace <LANGUAGES> with the repository's languages, <REPOSITORY TYPE> with Code, Infrastructure as code,
AI or agent, Documentation or notes, or Legacy (see docs/delivery/repository-structure.md), and <CHECK COMMAND>
with its one check command.
In a repository that layers a private guide on top of this standard, add one line under item 5 that links to it and says to read
this standard first, then the guide. A public repository links this standard only.
The page it links to is docs/start-here.md in engineering-standards.
-->
## Start here

Read [Start here](https://marmigrace.github.io/engineering-standards/start-here/) before you change anything. In short:

1. **Intake first.** No work starts without an open issue raised through intake (the [intake steps](https://marmigrace.github.io/engineering-standards/delivery/linked-issues/#raising-issues-through-intake), or the `intake` skill where it is available). Related issues share a `bundle:<name>` label.
2. **One ready issue at a time.** Take a `status:ready` issue and claim it by hand, or with the `work-an-issue` skill where it is available, and branch from the default branch.
3. **Names, code and folders.** Follow [naming](https://marmigrace.github.io/engineering-standards/delivery/naming-and-versioning/), the [language profiles](https://marmigrace.github.io/engineering-standards/delivery/language-profiles/) for <LANGUAGES>, and the [repository structure](https://marmigrace.github.io/engineering-standards/delivery/repository-structure/) for a <REPOSITORY TYPE> repository.
4. **Check before you push.** Run `<CHECK COMMAND>`. CI runs the same command and the baseline check.
5. **Pull request.** Draft PR into the default branch, fill in the template, one `Closes #n` line per issue. Never merge your own PR.
6. **Reviews.** Review with the [review personas](https://marmigrace.github.io/engineering-standards/baseline/personas/), one independent reviewer per persona.
7. **Skills.** The shared [skill groups](https://marmigrace.github.io/engineering-standards/ai/shared-skills/) for this repository's type are turned on in `.claude/settings.json`. Install them once per clone.
