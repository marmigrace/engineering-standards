# Shared skills

Each skill has one home. Repositories load skills from that home as Claude Code plugins rather than keeping copies. This page says which skill groups a repository turns on for its type, how to turn them on and how to keep them current. The reasoning is in [skills and agents](skills-and-agents.md#share-skills-across-repositories).

## Where the skills live

This repository is a public plugin marketplace called `engineering-standards`, defined in [`.claude-plugin/marketplace.json`](https://github.com/marmigrace/engineering-standards/blob/main/.claude-plugin/marketplace.json). It ships two plugins:

| Plugin | Skills | Purpose |
| --- | --- | --- |
| `core` | `intake`, `work-an-issue`, `review-panel`, `repo-sweep`, `draw-diagram` | The workflow on [Start here](../start-here.md): raise an issue, deliver it, review it, sweep the repository, and draw diagrams in the right tool |
| `ai` | `ai-evaluation`, `research-and-sourcing` | Evaluating model-driven features, and research backed by sources |

A private layer can be a second marketplace with plugins that cannot be public. It adds to these groups and never replaces them. Repositories read this standard first, then the private layer.

## Skill groups by repository type

Every repository that is still worked on turns on the core group. Optional groups depend on the [repository type](../delivery/repository-structure.md).

| Repository type | Groups | Public plugins to turn on |
| --- | --- | --- |
| Every type, level 1 or higher | Core | `core@engineering-standards` |
| AI or agent | Core, AI | `core@engineering-standards`, `ai@engineering-standards` |
| Infrastructure as code | Core, IaC | `core@engineering-standards`. IaC skills come from the private layer |
| Documentation or notes | Core, Docs | `core@engineering-standards`. Writing skills come from the private layer |
| Code | Core | `core@engineering-standards` |
| Legacy, Frozen or Archived (level 0) | None | Nothing. Add the core group when the repository is revived |

The core group also covers writing. Where a private layer exists, its core group adds the writing skills. Every repository with prose turns them on.

A public repository names only this marketplace in its settings. People who also use a private layer turn its plugins on for themselves at user scope.

## Turn the groups on

Add the marketplace and plugins to the repository's `.claude/settings.json`, beside its permission rules and hooks. For an AI or agent repository:

```json
{
  "extraKnownMarketplaces": {
    "engineering-standards": {
      "source": { "source": "github", "repo": "marmigrace/engineering-standards" }
    }
  },
  "enabledPlugins": {
    "core@engineering-standards": true,
    "ai@engineering-standards": true
  }
}
```

Leave out `ai@engineering-standards` for other types. The [settings template](https://github.com/marmigrace/engineering-standards/blob/main/templates/repo/claude-settings.json) already turns on the core group.

Then, once per clone, install what the file turns on:

```sh
claude plugin install core@engineering-standards --scope project
```

Enabling a plugin in the committed file does not download it. Claude Code also ignores `extraKnownMarketplaces` until you trust the folder ([settings reference](https://code.claude.com/docs/en/settings-reference#extraknownmarketplaces), [plugin loading](https://code.claude.com/docs/en/plugins/loading#enabled-in-project-settings-but-not-installed)).

### Cloud sessions

Cloud sessions on claude.ai do not add the marketplaces a repository declares, and plugins you installed on your own computer do not carry over. To use the groups there, add the marketplace to your claude.ai account under [Customize, Plugins](https://claude.ai/customize/plugins) and start a new session ([install a plugin](https://code.claude.com/docs/en/plugins/install#install-a-plugin), [what carries over](https://code.claude.com/docs/en/cloud-environments#what-carries-over-from-your-setup)).

## Update

Each plugin's `plugin.json` has a `version`. Users stay on a version until it changes, so every change to a skill bumps its plugin's version in the same pull request: patch for wording, minor for a new skill or step, major for a removed or renamed skill.

To pick up new versions, run `/plugin`, open **Marketplaces**, choose the marketplace and **Update marketplace**, or run `claude plugin update core@engineering-standards`. Third-party marketplaces do not update in the background unless the settings entry sets `"autoUpdate": true` ([keep plugins updated](https://code.claude.com/docs/en/plugins/install#keep-plugins-updated)).

## Add or change a skill

1. Raise the change through intake, like any other work.
2. Decide its home. If it can be shared without names, employers or private details, it goes here. Otherwise it goes in the private layer.
3. Start from the [skill outline](https://github.com/marmigrace/engineering-standards/blob/main/templates/skill-template.md) and put it in `plugins/<plugin>/skills/<name>/SKILL.md`. Link to pages by full URL: an installed plugin does not have this repository's docs beside it.
4. Bump the plugin's `version`. Add a new plugin to `.claude-plugin/marketplace.json` and to the group table above.
5. Run `python3 scripts/check.py` and `claude plugin validate .`.
6. A packaged skill is not a released one. To call a skill released, meet the [release evidence](evaluation-contract.md#release-evidence) in the evaluation contract.

## Check for drift

| Drift | How it is caught |
| --- | --- |
| A plugin in the marketplace has no manifest, a different name or no version | `check.py` (BL-48) in the marketplace repository |
| A skill is copied into a repository and differs from its home | BL-48, where both copies are in the same repository. Copies made for other tools record the source in a lock file and are checked against it ([pinned copies](skills-and-agents.md#share-skills-across-repositories)) |
| A repository is missing a group for its type, or turns on a plugin from an undeclared marketplace | The `repo-sweep` skill checks `.claude/settings.json` against the table above. The private layer can script the same check |
| A plugin is installed at an old version | `/plugin`, **Installed** tab, or `claude plugin list` |

## Sources

- Claude Code: [create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces), [marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference), [settings reference](https://code.claude.com/docs/en/settings-reference), [plugin loading](https://code.claude.com/docs/en/plugins/loading), [install plugins](https://code.claude.com/docs/en/plugins/install) and [plugins reference](https://code.claude.com/docs/en/plugins-reference), read 9 December 2026.
