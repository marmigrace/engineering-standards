# Git tools and practices

A small, practical selection inspired by [awesome-git-addons](https://github.com/stevemao/awesome-git-addons). These tools are optional recommendations, not assumptions about personal preferences or requirements for every project. Check each tool's installation instructions, platform support, license, and maintenance status before adopting it.

## Recommended tools to consider

| Tool | Useful for | Adoption notes |
| --- | --- | --- |
| [git-secrets](https://github.com/awslabs/git-secrets) | Catching matching credentials before they enter commits. | Install hooks in each repository and configure patterns appropriate to the project. Its AWS patterns are not comprehensive, and local hooks can be bypassed; use server-side or CI scanning too. |
| [Git LFS](https://github.com/git-lfs/git-lfs) | Versioning large binary assets without storing their full contents in normal Git history. | Agree on file patterns and check hosting storage and bandwidth costs first. Commit `.gitattributes`; tracking a pattern does not migrate existing history. |
| [diff-so-fancy](https://github.com/so-fancy/diff-so-fancy) | Making diffs easier to read during local review. | A personal display preference; it does not change repository content or replace reviewing the actual changes. |
| [git-extras](https://github.com/tj/git-extras) | Exploring repository history and accessing convenient Git utilities. | Start with read-only commands such as `git summary` and `git effort`; inspect the documentation before using commands that change history or delete data. |
| [git-open](https://github.com/paulirish/git-open) | Opening the current repository in a browser. | A convenience for individual developers; not needed in automation. |
| [git-when-merged](https://github.com/mhagger/git-when-merged) | Finding when a commit reached a branch. | Useful when investigating releases or regressions; results depend on the available Git history. |
| [Git Town](https://github.com/git-town/git-town) | Managing and synchronizing feature branches, including dependent branches. | Opt in only when the team agrees on its workflow. Understand how commands affect branches and remotes before using them. |
| [git-filter-repo](https://github.com/newren/git-filter-repo) | Removing or restructuring files in repository history. | History rewriting is disruptive: coordinate with collaborators, preserve a backup, and follow the tool's documentation. Do not rewrite shared history without approval. |

## Recovering from Git mistakes

Before trying to repair a repository, inspect its state and confirm the branch, commits and files affected. Prefer the least destructive remedy; preserve a backup before discarding work or rewriting history. For a published shared branch, prefer a new corrective commit over rewriting history unless the owner and collaborators approve a coordinated rewrite. If a secret was exposed, revoke or rotate it first; rewriting Git history does not undo exposure.

For scenario-specific recovery procedures, see [Git Flight Rules](https://github.com/k88hudson/git-flight-rules), licensed under [CC BY-SA 4.0](https://github.com/k88hudson/git-flight-rules/blob/master/LICENSE). Review each recipe against the current repository state and Git version before using it; do not run destructive commands just because a recipe lists them.

## Safe practices

- **Secrets:** Never commit credentials. If one is exposed, revoke or rotate it promptly; removing it from Git history alone does not make it safe. Check logs, forks, and other copies as appropriate.
- **Large files:** Decide deliberately whether an asset belongs in Git, Git LFS, or external storage. Coordinate any migration because rewriting existing history affects collaborators.
- **History and branches:** Prefer read-only inspection when exploring unfamiliar tools. Review the effects of commands that rewrite commits, force-push, or delete branches before running them.
- **Team adoption:** Document any required tool and its setup in the project that needs it. Keep optional personal tools out of mandatory workflows unless the team explicitly adopts them.

For the broader collection and original project links, see [awesome-git-addons](https://github.com/stevemao/awesome-git-addons). Inclusion there does not guarantee a project is actively maintained or suitable for every workflow.
