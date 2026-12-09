---
name: intake
description: Use when someone brings a rough request and wants it on the board, such as "raise an issue for this" or "put this on the board". Questions the request until it is one firm, testable issue, checks for duplicates, size and bundles, shows the draft and raises it only after a yes. Not for working an issue (use work-an-issue).
---

# Intake

Turn one rough request into one issue that someone can pick up without asking a question. Every new issue goes through intake, whoever raises it, the repository owner included. The rule and its reasons are in [linked issues](https://marmigrace.github.io/engineering-standards/delivery/linked-issues/#raising-issues-through-intake).

## Use when

Someone asks for an issue, a ticket or a board item, however rough the request.

## Do not use when

- The issue already exists and the job is to do it. Use `work-an-issue`.
- The person wants a plan or design challenged with no issue at the end.

## Inputs

- The request, in the requester's words.
- The repository: its `AGENTS.md`, README, roadmap or decision records if it has them, the files the request touches, the open issues and the labels.

Look facts up in the repository. Never ask the requester for something the repository already says.

## Procedure

1. Restate the request in one sentence so the requester sees what you heard.
2. Ask numbered questions, a few at a time, each with your recommended answer, until the request has one outcome, a scope (in and out) and a **Done when** that someone can test.
3. Search the open issues for the same outcome. If one covers it, say which and raise nothing.
4. Size it. Keep it to `size:s` or `size:m`. If it is bigger, narrow it to the part wanted first. Never split one request into several issues.
5. Draft the issue with these headings: **Goal**, **Done when** (a checklist), **Depends on**, **Touches** (the files or resources it changes), **Decisions needed** and **Not in scope**. Add **Sources** where the work rests on outside facts.
6. Compare **Touches** with the open issues. If another open issue touches the same files or resource, propose a shared `bundle:<name>` label for both and say so in the draft.
7. End the body with `<!-- raised-by: intake -->` on its own line.
8. Show the draft and the labels. Raise the issue only after the requester says yes, then reply with its link.

## Output

One issue link, or the link of the existing issue that already covers the request.

## Checks and stop conditions

- If you cannot search the open issues in this session, say so and ask the requester to confirm there is no duplicate before you raise it.
- Stop and ask when the request needs a decision only the owner can make. List it under **Decisions needed** rather than guessing.
- Never put secrets, personal data or private names in a public repository's issue.
