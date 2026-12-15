import datetime
import io
import importlib.util
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_baseline.py"
spec = importlib.util.spec_from_file_location("check_baseline", SCRIPT)
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)

SHA = "a" * 40
# Legacy exception lines stop counting on a fixed date. Tests of today's behaviour must not
# change on that date, so they run with the cut-off moved out of reach; the cut-off tests use it.
LEGACY_FAILS_FROM = baseline.LEGACY_FAILS_FROM


def setUpModule():
    baseline.LEGACY_FAILS_FROM = datetime.date.max


def tearDownModule():
    baseline.LEGACY_FAILS_FROM = LEGACY_FAILS_FROM

GOOD = {
    "README.md": (
        "# Demo\n\n**Status:** Active. Early development.\n\n## Quick start\n\nRun it.\n\n"
        "## Contributing\n\nSee Start here.\n\n## Licence\n\nMIT.\n"
    ),
    "SECURITY.md": "Report privately.\n",
    "AGENTS.md": "# Agents\n",
    "CLAUDE.md": "Read AGENTS.md.\n",
    ".github/copilot-instructions.md": "Follow AGENTS.md.\n",
    "scripts/check.py": "print('ok')\n",
    ".github/PULL_REQUEST_TEMPLATE.md": "## Validation\n",
    ".gitignore": ".env\n.env.*\n!.env.example\nCLAUDE.local.md\n.claude/settings.local.json\n",
    ".editorconfig": "root = true\n[*]\nend_of_line = lf\ninsert_final_newline = true\n",
    ".github/dependabot.yml": "version: 2\nupdates:\n  - package-ecosystem: \"github-actions\"\n",
    ".github/workflows/ci.yml": (
        "name: ci\non: pull_request\npermissions:\n  contents: read\nconcurrency:\n  group: ci\n"
        "jobs:\n  t:\n    timeout-minutes: 5\n    steps:\n"
        f"      - uses: actions/checkout@{SHA} # v4\n        with:\n          persist-credentials: false\n"
        "      - uses: ./local-action\n"
    ),
}


class BaselineTests(unittest.TestCase):
    def run_checks(self, changes=None, remove=(), keep_conventions=False, symlinks=()):
        files = {**GOOD, **(changes or {})}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for name, text in files.items():
                if name in remove:
                    continue
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
            for name, target in symlinks:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(target)
            results, _ = baseline.findings(root)
        # BL-62 (workflow conventions) has its own tests; most fixtures here are minimal workflows.
        return results if keep_conventions else [r for r in results if r[0] != "BL-62"]

    def rules(self, **kwargs):
        return sorted({rule for rule, _, _ in self.run_checks(**kwargs)})

    def test_lessons_register_is_reported_as_bl63(self):
        self.assertIn("BL-63", baseline.REPORT_ONLY)
        bad = '[[lesson]]\nid = "LL-0001"\nstatus = "active"\n'
        found = self.run_checks(changes={"docs/lessons.toml": bad})
        self.assertEqual(sorted({r[0] for r in found}), ["BL-63"])
        self.assertTrue(any("approved_by" in r[2] for r in found))
        malformed = self.run_checks(changes={"docs/lessons.toml": "[[lesson]\n"})
        self.assertEqual([r[:2] for r in malformed], [("BL-63", "docs/lessons.toml")])
        good = (Path(__file__).resolve().parents[1] / "docs" / "lessons.toml").read_text(encoding="utf-8").replace(
            "tests/test_check_local_links.py::test_missing_anchor_is_reported", "README.md")
        self.assertEqual(self.run_checks(changes={"docs/lessons.toml": good}), [])

    def test_compliant_repository_passes(self):
        self.assertEqual(self.run_checks(), [])

    def test_workflow_conventions_are_reported_as_bl62(self):
        bare = "on: pull_request\npermissions:\n  contents: read\njobs:\n  t:\n    steps:\n      - run: echo\n"
        found = self.run_checks(changes={".github/workflows/ci.yml": bare}, keep_conventions=True)
        self.assertEqual(sorted({r[0] for r in found}), ["BL-62"])
        self.assertTrue(any("GA-04" in r[2] for r in found))
        self.assertIn("BL-62", baseline.REPORT_ONLY)
        good = (
            "name: ci\non: pull_request\npermissions:\n  contents: read\nconcurrency:\n  group: ci\n"
            "jobs:\n  t:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 5\n    steps:\n"
            f"      - uses: actions/checkout@{SHA} # v4\n        with:\n          persist-credentials: false\n"
        )
        self.assertEqual(self.run_checks(changes={".github/workflows/ci.yml": good}, keep_conventions=True), [])

    def test_missing_documents(self):
        self.assertEqual(self.rules(remove=("README.md",)), ["BL-01"])
        self.assertEqual(self.rules(remove=("SECURITY.md",)), ["BL-02"])
        self.assertEqual(self.rules(changes={"CLAUDE.md": "No pointer\n"}), ["BL-03"])
        self.assertEqual(self.rules(remove=("scripts/check.py",)), ["BL-04"])
        self.assertEqual(self.rules(remove=(".github/PULL_REQUEST_TEMPLATE.md",)), ["BL-12"])

    def test_stack_check_entry_points_satisfy_bl04(self):
        no_script = ("scripts/check.py",)
        for name, text in (("Makefile", "lint:\n\truff .\ncheck: lint\n"),
                           ("justfile", "check:\n    pytest\n"),
                           ("Taskfile.yml", "version: '3'\ntasks:\n  check:\n    cmds: [pytest]\n"),
                           ("package.json", '{"scripts": {"check": "npm run lint && npm test"}}')):
            with self.subTest(name=name):
                self.assertEqual(self.rules(remove=no_script, changes={name: text}), [])
        self.assertEqual(self.rules(remove=no_script, changes={"Makefile": "lint:\n\truff .\n"}), ["BL-04"])
        self.assertEqual(self.rules(remove=no_script, changes={"package.json": '{"scripts": {"test": "x"}}'}), ["BL-04"])
        self.assertEqual(self.rules(remove=no_script, changes={"package.json": "not json"}), ["BL-04"])

    def test_gitignore_must_hide_env_but_not_example(self):
        self.assertEqual(self.rules(changes={".gitignore": "*.pyc\n"}), ["BL-05"])
        self.assertEqual(self.rules(changes={".gitignore": GOOD[".gitignore"] + ".env.example\n"}), ["BL-05"])

    def test_secret_file_names(self):
        for name in ("deploy/id_rsa", "certs/server.pem", "config/credentials.json"):
            with self.subTest(name=name):
                self.assertEqual(self.rules(changes={name: "x\n"}), ["BL-06"])

    def test_env_example_is_allowed(self):
        self.assertEqual(self.rules(changes={".env.example": "API_KEY=\n"}), [])

    def test_secret_patterns(self):
        samples = {
            "private key": "-----BEGIN " + "RSA PRIVATE KEY-----",
            "aws": "key = " + "AKIA" + "ABCDEFGHIJKLMNOP",
            "github": "token: " + "ghp_" + "A1b2" * 9,
            "anthropic": "ANTHROPIC_API_KEY=" + "sk-ant-" + "api03-" + "x" * 30,
        }
        for label, line in samples.items():
            with self.subTest(label=label):
                self.assertEqual(self.rules(changes={"notes.txt": line + "\n"}), ["BL-06"])

    def test_modern_openai_keys_with_dashes_and_underscores(self):
        body = "aB3_x-" * 12
        for key in ("sk-proj-" + body, "sk-svcacct-" + body, "sk-" + "A1b2" * 10):
            with self.subTest(key=key[:12]):
                self.assertEqual(self.rules(changes={"notes.txt": f"OPENAI_API_KEY={key}\n"}), ["BL-06"])
        self.assertEqual(self.rules(changes={"notes.txt": "see sk-proj-xxxx and sk-learn-docs\n"}), [])

    def test_placeholders_are_not_secrets(self):
        self.assertEqual(self.rules(changes={"notes.txt": "ANTHROPIC_API_KEY=<your key>\nAKIA_EXAMPLE\n"}), [])

    def test_workflow_needs_read_only_top_level_permissions(self):
        no_block = GOOD[".github/workflows/ci.yml"].replace("permissions:\n  contents: read\n", "")
        self.assertEqual(self.rules(changes={".github/workflows/ci.yml": no_block}), ["BL-07"])
        write = GOOD[".github/workflows/ci.yml"].replace("contents: read", "contents: write")
        self.assertEqual(self.rules(changes={".github/workflows/ci.yml": write}), ["BL-07"])
        write_all = no_block.replace("on: pull_request\n", "on: pull_request\npermissions: write-all\n")
        self.assertEqual(self.rules(changes={".github/workflows/ci.yml": write_all}), ["BL-07"])

    def test_comment_inside_permissions_block_does_not_end_it(self):
        text = GOOD[".github/workflows/ci.yml"].replace("permissions:\n  contents: read\n", "permissions:\n# note\n  contents: write\n")
        self.assertEqual(self.rules(changes={".github/workflows/ci.yml": text}), ["BL-07"])

    def test_job_level_write_is_allowed(self):
        job_write = GOOD[".github/workflows/ci.yml"].replace(
            "  t:\n", "  t:\n    permissions:\n      contents: write\n")
        self.assertEqual(self.rules(changes={".github/workflows/ci.yml": job_write}), [])

    def test_actions_must_be_sha_pinned(self):
        for ref in ("actions/checkout@v4", "actions/checkout@main", "docker://alpine:3"):
            with self.subTest(ref=ref):
                workflow = GOOD[".github/workflows/ci.yml"].replace(f"actions/checkout@{SHA}", ref)
                self.assertEqual(self.rules(changes={".github/workflows/ci.yml": workflow}), ["BL-08"])

    def test_action_metadata_must_pin_its_actions(self):
        action = "runs:\n  using: composite\n  steps:\n    - uses: actions/setup-python@v6\n"
        self.assertEqual(self.rules(changes={"action.yml": action}), ["BL-08"])
        pinned = action.replace("@v6", f"@{SHA} # v6")
        self.assertEqual(self.rules(changes={"action.yml": pinned, "tools/x/action.yaml": pinned}), [])

    def test_exceptions_file_can_move(self):
        files = {"ci/exceptions.txt": "BL-11: generated code only\n"}
        files = {**GOOD, **files}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for name, text in files.items():
                if name == ".editorconfig":
                    continue
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            self.assertEqual(baseline.findings(root)[0][0][0], "BL-11")
            self.assertEqual([r[0] for r in baseline.findings(root, "ci/exceptions.txt")[0]], ["BL-00L"])

    def test_risky_triggers(self):
        workflow = GOOD[".github/workflows/ci.yml"].replace("on: pull_request", "on: pull_request_target")
        self.assertEqual(self.rules(changes={".github/workflows/ci.yml": workflow}), ["BL-09"])

    def test_risky_trigger_in_comment_is_ignored(self):
        workflow = "# never use pull_request_target here\n" + GOOD[".github/workflows/ci.yml"]
        self.assertEqual(self.rules(changes={".github/workflows/ci.yml": workflow}), [])

    def test_dependency_updates(self):
        self.assertEqual(self.rules(remove=(".github/dependabot.yml",)), ["BL-10"])
        npm_only = "version: 2\nupdates:\n  - package-ecosystem: npm\n"
        self.assertEqual(self.rules(changes={".github/dependabot.yml": npm_only}), ["BL-10"])
        self.assertEqual(self.rules(remove=(".github/dependabot.yml",), changes={"renovate.json": "{}\n"}), [])

    def test_commented_out_actions_ecosystem_does_not_count(self):
        for text in (
            'version: 2\nupdates:\n  # - package-ecosystem: "github-actions"\n  - package-ecosystem: "npm"\n',
            'version: 2\nupdates:\n  - package-ecosystem: "npm" # not github-actions: package-ecosystem: "github-actions"\n',
        ):
            self.assertEqual(self.rules(changes={".github/dependabot.yml": text}), ["BL-10"])

    def test_editorconfig(self):
        self.assertEqual(self.rules(remove=(".editorconfig",)), ["BL-11"])
        self.assertEqual(self.rules(changes={".editorconfig": "root = true\n"}), ["BL-11"])

    def test_documented_exception_suppresses_rule(self):
        exceptions = {".github/baseline-exceptions.txt": "# reasons required\nBL-11: generated code only\n"}
        # A legacy line still excuses the finding, and is itself reported (report only).
        self.assertEqual(self.rules(remove=(".editorconfig",), changes=exceptions), ["BL-00L"])

    def test_exception_without_reason_is_an_error(self):
        self.assertEqual(self.rules(changes={".github/baseline-exceptions.txt": "BL-11:\n"}), ["BL-00"])


    def test_iac_state_and_plan_files(self):
        for name in ("envs/dev/terraform.tfstate", "terraform.tfstate.backup", "plans/dev.tfplan"):
            with self.subTest(name=name):
                self.assertEqual(self.rules(changes={name: "{}\n"}), ["BL-35"])

    def test_iac_git_sources_must_be_pinned(self):
        unpinned = ['git::https://github.com/org/terraform-azurerm-net.git',
                    'github.com/org/catalog//units/vnet', 'git::https://github.com/org/net.git?ref=main',
                    'git@github.com:org/catalog.git//units/vnet?depth=1']
        for source in unpinned:
            for name in ("main.tf", "live/dev/terragrunt.hcl"):
                with self.subTest(source=source, name=name):
                    self.assertEqual(self.rules(changes={name: f'  source = "{source}"\n'}), ["BL-35"])

    def test_iac_pinned_local_and_registry_sources_pass(self):
        sources = ['git::https://github.com/org/net.git?ref=v1.4.0', 'github.com/org/catalog//units/vnet?ref=v2.0.0',
                   'git::https://github.com/org/net.git?depth=1&ref=' + SHA, '../../..//modules/azure/vnet',
                   'Azure/avm-res-network-virtualnetwork/azurerm', './modules/network']
        for source in sources:
            with self.subTest(source=source):
                self.assertEqual(self.rules(changes={"main.tf": f'module "m" {{\n  source = "{source}"\n}}\n'}), [])

    def mcp(self, command, args):
        import json
        return {".mcp.json": json.dumps({"mcpServers": {"demo": {"command": command, "args": args}}})}

    def test_mcp_servers_must_pin_packages(self):
        unpinned = [("npx", ["-y", "@scope/server"]), ("npx", ["server@latest"]), ("npx", ["server@^1.2.0"]),
                    ("uvx", ["mcp-server"]), ("uvx", ["--from", "mcp-server>=1", "run"]),
                    ("docker", ["run", "-i", "--rm", "ghcr.io/org/server:1"]), ("npx", ["{not json"])]
        for command, args in unpinned:
            with self.subTest(command=command, args=args):
                changes = self.mcp(command, args) if args != ["{not json"] else {".mcp.json": "{not json"}
                self.assertEqual(self.rules(changes=changes), ["BL-46"])

    def test_pinned_and_remote_mcp_servers_pass(self):
        pinned = [("npx", ["-y", "@scope/server@1.2.3"]), ("/usr/bin/npx", ["server@0.4.0-beta.1"]),
                  ("uvx", ["mcp-server==1.0.2"]), ("uvx", ["--from", "mcp-server==1.0.2", "mcp-server"]),
                  ("docker", ["run", "-i", "ghcr.io/org/server@sha256:" + "b" * 64]), ("node", ["dist/index.js"])]
        for command, args in pinned:
            with self.subTest(command=command, args=args):
                self.assertEqual(self.rules(changes=self.mcp(command, args)), [])
        remote = {".vscode/mcp.json": '{"servers": {"docs": {"type": "http", "url": "https://example.com/mcp"}}}'}
        self.assertEqual(self.rules(changes=remote), [])

    def test_hidden_characters_in_agent_instructions(self):
        for name in ("AGENTS.md", ".claude/agents/reviewer.md", "skills/demo/SKILL.md", ".github/prompts/x.prompt.md"):
            for char in ("\u200b", "\u202e", "\U000e0041"):
                with self.subTest(name=name, char=repr(char)):
                    text = "---\nname: demo\ndescription: Demo\n---\nOK" + char + "\n"
                    self.assertEqual(self.rules(changes={name: text}), ["BL-47"])

    def test_hidden_characters_elsewhere_or_leading_bom_pass(self):
        self.assertEqual(self.rules(changes={"docs/emoji.md": "family \u200d\n", "AGENTS.md": "\ufeff# Agents\n"}), [])

    def test_skill_metadata(self):
        good = "---\nname: review-pr\ndescription: Use when reviewing a pull request.\n---\n# Review\n"
        self.assertEqual(self.rules(changes={"skills/review-pr/SKILL.md": good}), [])
        self.assertEqual(self.rules(changes={".gemini/skills/review-pr/SKILL.md": good}), [])
        bad = {
            "no front matter": "# Review\n",
            "bad name": good.replace("review-pr", "Review_PR"),
            "wrong folder": good.replace("name: review-pr", "name: other"),
            "no description": good.replace("description: Use when reviewing a pull request.", "description:"),
            "long description": good.replace("Use when reviewing a pull request.", "x" * 1025),
        }
        for label, text in bad.items():
            with self.subTest(label=label):
                self.assertEqual(self.rules(changes={"skills/review-pr/SKILL.md": text}), ["BL-48"])

    def test_skill_copies_must_match(self):
        skill = "---\nname: demo\ndescription: Demo skill.\n---\n"
        same = {"skills/demo/SKILL.md": skill, ".claude/skills/demo/SKILL.md": skill}
        self.assertEqual(self.rules(changes=same), [])
        drift = {**same, ".claude/skills/demo/SKILL.md": skill + "Old step.\n"}
        self.assertEqual(self.rules(changes=drift), ["BL-48"])
        extra = {**same, "skills/demo/references/notes.md": "More\n"}
        self.assertEqual(self.rules(changes=extra), ["BL-48"])

    def test_plugin_skills(self):
        skill = "---\nname: demo\ndescription: Demo skill.\n---\n"
        market = '{"name": "m", "plugins": [{"name": "core", "source": "./plugins/core"}]}'
        manifest = '{"name": "core", "version": "1.0.0"}'
        good = {".claude-plugin/marketplace.json": market, "plugins/core/.claude-plugin/plugin.json": manifest,
                "plugins/core/skills/demo/SKILL.md": skill}
        self.assertEqual(self.rules(changes=good), [])
        self.assertEqual(self.rules(changes={**good, "plugins/core/skills/demo/SKILL.md": "# Demo\n"}), ["BL-48"])
        other = {**good, "plugins/extra/skills/demo/SKILL.md": skill + "Different.\n"}
        self.assertEqual(self.rules(changes=other), [])  # two plugins may each ship a skill called demo
        copy = {**good, ".claude/skills/demo/SKILL.md": skill + "Old step.\n"}
        self.assertEqual(self.rules(changes=copy), ["BL-48"])

    def test_enabled_plugin_and_native_claude_skill_cannot_duplicate(self):
        skill = "---\nname: demo\ndescription: Demo skill.\n---\n"
        files = {
            ".claude-plugin/marketplace.json": (
                '{"name":"demo-marketplace","plugins":[{"name":"core","source":"./plugins/core"}]}'
            ),
            "plugins/core/.claude-plugin/plugin.json": '{"name":"core","version":"1.0.0"}',
            "plugins/core/skills/demo/SKILL.md": skill,
        }
        alias = (".claude/skills/demo", "../../plugins/core/skills/demo")
        # A compatibility alias is not a conflict unless the matching plugin is enabled.
        self.assertEqual(self.rules(changes=files, symlinks=[alias]), [])
        active = {**files, ".claude/settings.json": '{"enabledPlugins":{"core@demo-marketplace":true}}'}
        found = self.run_checks(changes=active, symlinks=[alias])
        self.assertEqual(sorted({rule for rule, _, _ in found}), ["BL-48"])

    def test_skill_package_references_stay_inside_and_exist(self):
        skill = "---\nname: demo\ndescription: Demo skill.\n---\n# Demo\n\n[Guide](references/guide.md)\n"
        package = "plugins/core/skills/demo"
        valid = {f"{package}/SKILL.md": skill, f"{package}/references/guide.md": "# Guide\n"}
        self.assertEqual(self.rules(changes=valid), [])
        missing = {f"{package}/SKILL.md": skill.replace("references/guide.md", "references/missing.md")}
        self.assertEqual(self.rules(changes=missing), ["BL-48"])
        escaping = {f"{package}/SKILL.md": skill.replace("references/guide.md", "../../../../README.md")}
        self.assertEqual(self.rules(changes=escaping), ["BL-48"])

    def test_skill_packages_reject_symlinked_resources(self):
        skill = "---\nname: demo\ndescription: Demo skill.\n---\n"
        found = self.run_checks(
            changes={"plugins/core/skills/demo/SKILL.md": skill, "outside.md": "External\n"},
            symlinks=[("plugins/core/skills/demo/references", "../../../../outside.md")],
        )
        self.assertEqual(sorted({rule for rule, _, _ in found}), ["BL-48"])

    def test_skill_package_resources_reject_hidden_controls(self):
        skill = "---\nname: demo\ndescription: Demo skill.\n---\n"
        found = self.rules(changes={
            "plugins/core/skills/demo/SKILL.md": skill,
            "plugins/core/skills/demo/references/guide.md": "Review\u202e this\n",
        })
        self.assertEqual(found, ["BL-47"])

    SKILL = "---\nname: demo\ndescription: Demo skill.\n---\n"
    PACKAGE = "plugins/core/skills/demo"

    def package(self, body="", **extra):
        files = {f"{self.PACKAGE}/SKILL.md": self.SKILL + body}
        files.update({f"{self.PACKAGE}/{name}": text for name, text in extra.items()})
        return files

    def test_symlinked_packages_and_skill_folders_fail(self):
        for link in (self.PACKAGE, "plugins/core/skills", "plugins/core"):
            tail = {self.PACKAGE: "", "plugins/core/skills": "/demo", "plugins/core": "/skills/demo"}[link]
            target = "../" * link.count("/") + "elsewhere"
            found = self.run_checks(changes={f"elsewhere{tail}/SKILL.md": self.SKILL}, symlinks=[(link, target)])
            self.assertIn(("BL-48", link), [(rule, where) for rule, where, _ in found], link)

    def test_package_links_of_every_form_are_checked(self):
        guide = {"references/guide.md": "# G\n"}
        escape = "../../../../README.md"
        for body in (
            f"[g][r]\n\n[r]: {escape}\n", "[g][r]\n\n[r]: references/none.md\n",
            f'<a href="{escape}">g</a>\n', '<img alt="x" src="assets/none.png">\n',
            "[see [1]](references/none.md)\n", "[see the\nguide](references/none.md)\n",
            "[g](\nreferences/none.md)\n", "[g](file:///srv/x.md)\n", "[g](C:/x.md)\n",
            f"[![a](references/guide.md)]({escape})\n", "[g](references/guide.md#no-such)\n",
            "[g](#no-such)\n", "[g](References/Guide.md)\n", "[g](/etc/hosts)\n",
        ):
            with self.subTest(body=body):
                self.assertEqual(self.rules(changes=self.package(body, **guide)), ["BL-48"])

    def test_package_links_that_are_fine_or_only_examples_pass(self):
        body = ("# Demo\n[g](references/guide.md#g) [t](#demo) [d](references) [p](<references/my guide.md>)\n"
                "[v](references/guide(v2).md)\n\n    [x](none.md)\n\n<!-- [x](none.md) -->\n\n"
                "> ```\n> [x](none.md)\n> ```\n\nWrite `\n[x](none.md)\n` or \\[x](none.md).\n")
        files = self.package(body, **{"references/guide.md": "# G\n", "references/my guide.md": "x\n",
                                      "references/guide(v2).md": "x\n"})
        self.assertEqual(self.rules(changes=files), [])

    def test_package_checks_read_what_git_ships(self):
        ignored = {".gitignore": GOOD[".gitignore"] + "node_modules/\nlocal.md\n"}
        files = {**ignored, **self.package(), f"{self.PACKAGE}/scripts/node_modules/p/README.md": "[x](none.md)\n"}
        self.assertEqual(self.rules(changes=files), [])
        files = {**ignored, **self.package("[l](references/local.md)\n", **{"references/local.md": "x\n"})}
        self.assertEqual(self.rules(changes=files), ["BL-48"])

    def test_non_utf8_asset_does_not_block_package_checks(self):
        files = {**self.package(**{"assets/latin1.txt": b"caf\xe9\n"}), "plugins/core/skills/zzz/SKILL.md": "junk\n"}
        self.assertEqual([(rule, where) for rule, where, _ in self.run_checks(changes=files)],
                         [("BL-48", "plugins/core/skills/zzz/SKILL.md")])

    def test_hidden_controls_in_package_scripts_and_data_are_reported_once(self):
        for name in ("scripts/a.sh", "references/d.json", "references/g.md", "SKILL.md"):
            with self.subTest(name=name):
                text = (self.SKILL if name == "SKILL.md" else "") + "a\u202eb\n"
                self.assertEqual(self.rules(changes={**self.package(), f"{self.PACKAGE}/{name}": text}), ["BL-47"])

    def test_consumer_project_skills_keep_the_released_rules(self):
        for root in (".claude/skills", ".github/skills", ".agents/skills"):
            with self.subTest(root=root):
                files = {f"{root}/demo/SKILL.md": self.SKILL + "[s](../../../docs/s.md) [a](../../../scripts/a.py)\n",
                         "docs/s.md": "x\n", "scripts/a.py": "x = 1\n"}
                self.assertEqual(self.rules(changes=files), [])
        found = self.run_checks(changes={"shared/demo/SKILL.md": self.SKILL},
                                symlinks=[(".claude/skills/demo", "../../shared/demo")])
        self.assertEqual(found, [])

    def test_marketplace_plugins_need_a_versioned_manifest(self):
        market = '{"name": "m", "plugins": [{"name": "core", "source": "./plugins/core"}, ' \
                 '{"name": "far", "source": {"source": "github", "repo": "o/r"}}]}'
        base = {".claude-plugin/marketplace.json": market}
        cases = {
            "missing manifest": {},
            "no version": {"plugins/core/.claude-plugin/plugin.json": '{"name": "core"}'},
            "wrong name": {"plugins/core/.claude-plugin/plugin.json": '{"name": "other", "version": "1"}'},
            "bad json": {"plugins/core/.claude-plugin/plugin.json": "{"},
        }
        for label, extra in cases.items():
            with self.subTest(label=label):
                self.assertEqual(self.rules(changes={**base, **extra}), ["BL-48"])
        self.assertEqual(self.rules(changes={".claude-plugin/marketplace.json": "[]"}), ["BL-48"])
        for market in ('{"plugins": "core"}', '{"plugins": [null]}'):
            with self.subTest(market=market):
                self.assertEqual(self.rules(changes={".claude-plugin/marketplace.json": market}), ["BL-48"])

    def test_captures_dumps_and_build_output(self):
        for name in ("logs/session.pcap", "fixtures/prod.sqlite", "media/clip.MP4", "app/__pycache__/m.pyc",
                     "build/App.class", "bin/tool.exe"):
            with self.subTest(name=name):
                self.assertEqual(self.rules(changes={name: "x\n"}), ["BL-17"])

    def test_large_files(self):
        self.assertEqual(self.rules(changes={"data/big.csv": "x" * (10 * 1024 * 1024 + 1)}), ["BL-17"])
        self.assertEqual(self.rules(changes={"data/small.csv": "a,b\n1,2\n"}), [])

    def test_images_need_alt_text(self):
        for line in ("![](hero.png)", "[![ ](badge.svg)](https://example.com)", '<img src="a.png" width="80">'):
            with self.subTest(line=line):
                self.assertEqual(self.rules(changes={"docs/page.md": f"# Page\n\n{line}\n"}), ["BL-18"])

    def test_images_with_alt_text_or_in_code_pass(self):
        text = (
            "# Page\n\n![Architecture overview](arch.svg)\n"
            '<img src="a.png" alt="">\n<img alt="Logo" src="b.png">\n'
            "Use `![](x.png)` inline.\n\n```md\n![](example.png)\n```\n"
        )
        self.assertEqual(self.rules(changes={"docs/page.md": text}), [])

    def test_nested_fences_do_not_toggle_early(self):
        text = "# Page\n\n````md\n```md\n![](a.png)\n```\n![](b.png)\n````\n\n![Ok](c.png)\n"
        self.assertEqual(self.rules(changes={"docs/page.md": text}), [])
        text = "# Page\n\n````md\n```\n````\n\n![](d.png)\n"
        self.assertEqual(self.rules(changes={"docs/page.md": text}), ["BL-18"])

    def test_container_base_images_and_user(self):
        cases = {
            "untagged": "FROM python\nUSER app\n",
            "latest": "FROM registry.example.com:5000/team/app:latest\nUSER app\n",
            "no user": "FROM python:3.13-slim\nRUN pip install .\n",
            "root user": "FROM python:3.13-slim\nUSER root\n",
            "user only in build stage": "FROM python:3.13 AS build\nUSER app\nFROM python:3.13-slim\nCOPY --from=build /a /a\n",
        }
        for label, text in cases.items():
            with self.subTest(label=label):
                self.assertEqual(self.rules(changes={"Dockerfile": text}), ["BL-27"])

    def test_user_inherited_from_an_earlier_stage(self):
        text = "FROM python:3.13-slim AS base\nRUN useradd app\nUSER app\nFROM base\nCMD [\"x\"]\n"
        self.assertEqual(self.rules(changes={"Dockerfile": text}), [])
        root_base = "FROM python:3.13-slim AS base\nFROM base\nCMD [\"x\"]\n"
        self.assertEqual(self.rules(changes={"Dockerfile": root_base}), ["BL-27"])

    def test_good_container_passes(self):
        text = (
            "# syntax=docker/dockerfile:1\n"
            "ARG BASE=python:3.13-slim\n"
            "FROM --platform=linux/amd64 python:3.13-slim@sha256:" + "b" * 64 + " AS build\n"
            "RUN pip wheel . \\\n    -w /wheels\n"
            "FROM ${BASE}\nFROM build AS test\n"
            "FROM gcr.io/distroless/python3-debian12:nonroot\n"
            "COPY --from=build /wheels /wheels\nUSER 65532:65532\n"
        )
        self.assertEqual(self.rules(changes={"app/Dockerfile.prod": text}), [])


class ReadmeAndStructureTests(unittest.TestCase):
    README = GOOD["README.md"]
    run_checks = BaselineTests.run_checks
    rules = BaselineTests.rules

    def test_readme_needs_lifecycle_status_near_the_top(self):
        missing = self.README.replace("**Status:** Active. Early development.", "Early development.")
        self.assertEqual(self.rules(changes={"README.md": missing}), ["BL-19"])
        late = "# Demo\n" + "\n" * 70 + "**Status:** Active\n" + self.README.split("\n", 3)[3]
        self.assertEqual(self.rules(changes={"README.md": late}), ["BL-19"])
        proposal = self.README.replace("Active. Early", "proposal, early")
        self.assertEqual(self.rules(changes={"README.md": proposal}), ["BL-19"])

    def test_lifecycle_status_forms_that_pass(self):
        for line in ("> **Status:** Maintained (security fixes only)", "**Status: Frozen** since 2026-12",
                     "**Status**: archived", "[![Project Status: Active](https://www.repostatus.org/badges/latest/active.svg)](x)"):
            text = self.README.replace("**Status:** Active. Early development.", line)
            self.assertEqual(self.rules(changes={"README.md": text}), [], line)

    def test_status_inside_code_or_comment_does_not_count(self):
        fenced = self.README.replace("**Status:** Active. Early development.", "```\n**Status:** Active\n```")
        self.assertEqual(self.rules(changes={"README.md": fenced}), ["BL-19"])
        comment = self.README.replace("**Status:** Active. Early development.", "<!--\n**Status:** Active\n-->")
        self.assertEqual(self.rules(changes={"README.md": comment}), ["BL-19"])

    def test_readme_needs_title_and_sections(self):
        found = self.run_checks(changes={"README.md": "**Status:** Active\n\nText only.\n"})
        messages = sorted(m for rule, _, m in found if rule == "BL-59")
        self.assertEqual(len(messages), 4)
        self.assertTrue(any("title" in m for m in messages))
        self.assertTrue(any("getting-started" in m for m in messages))
        self.assertTrue(any("contributing" in m for m in messages))
        self.assertTrue(any("licence" in m for m in messages))

    def test_html_title_and_heading_aliases_pass(self):
        text = ('<h1 align="center">Demo</h1>\n\n**Status:** Active\n\n## Start reading\n\n'
                "### Working here\n\n## License\n")
        self.assertEqual(self.rules(changes={"README.md": text}), [])

    def test_long_readme_needs_a_table_of_contents(self):
        long = self.README + "\n".join(f"Line {i}" for i in range(120)) + "\n"
        self.assertEqual(self.rules(changes={"README.md": long}), ["BL-59"])
        nav = long.replace("**Status:**", "[Why](#why) · [How](#how) · [Licence](#licence)\n\n**Status:**")
        self.assertEqual(self.rules(changes={"README.md": nav}), [])
        heading = long.replace("## Quick start", "## Contents\n\n- Quick start\n\n## Quick start")
        self.assertEqual(self.rules(changes={"README.md": heading}), [])

    def test_document_in_two_formats(self):
        found = self.run_checks(changes={"docs/status.md": "x\n", "docs/status.rst": "x\n"})
        self.assertEqual([(r, w) for r, w, _ in found], [("BL-60", "docs/status.md, docs/status.rst")])
        self.assertEqual(self.rules(changes={"docs/status.md": "x\n", "docs/other.rst": "x\n"}), [])

    def test_agents_file_size_limit(self):
        at_limit = "# Agents\n" + "line\n" * 149
        self.assertEqual(self.rules(changes={"AGENTS.md": at_limit}), [])
        found = self.run_checks(changes={"AGENTS.md": at_limit + "one too many\n"})
        self.assertEqual([(r, w) for r, w, _ in found], [("BL-03", "AGENTS.md")])
        self.assertIn("151 lines", found[0][2])

    def test_readme_and_structure_exceptions(self):
        changes = {"README.md": "Plain text\n", "a.md": "x\n", "a.txt": "x\n",
                   ".github/baseline-exceptions.txt": "BL-19: legacy\nBL-59: legacy\nBL-60: generated copies\n"}
        self.assertEqual({r[0] for r in self.run_checks(changes=changes)}, {"BL-00L"})


PR = "https://github.com/example/repo/pull/7"


def record(control="BL-11", **fields):
    values = {"id": control, "reason": "generated code only", "owner": "owner-name",
              "approved_in": PR, "expires": "2027-06-30", **fields}
    lines = ["[[exception]]"]
    for key, value in values.items():
        if value is None:
            continue
        lines.append(f"{key} = {value}" if key == "expires" and value[:1].isdigit() else f'{key} = "{value}"')
    return "\n".join(lines) + "\n"


class ExceptionRecordTests(unittest.TestCase):
    """Structured exceptions (.github/baseline-exceptions.toml) and their failure cases."""

    TODAY = datetime.date(2027, 1, 15)

    def run_checks(self, files, remove=(".editorconfig",)):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for name, text in {**GOOD, **files}.items():
                if name in remove:
                    continue
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            results, exceptions = baseline.findings(root, today=self.TODAY)
        return sorted({r[0] for r in results if r[0] != "BL-62"}), exceptions, results

    def test_valid_exception_excuses_the_finding(self):
        rules, exceptions, _ = self.run_checks({".github/baseline-exceptions.toml": record()})
        self.assertEqual(rules, [])
        self.assertEqual(exceptions["BL-11"]["owner"], "owner-name")
        self.assertEqual(exceptions["BL-11"]["expires"], "2027-06-30")

    def test_expiry_as_a_string_date_works(self):
        text = record().replace("expires = 2027-06-30", 'expires = "2027-06-30"')
        self.assertIn('"2027-06-30"', text)
        rules, _, _ = self.run_checks({".github/baseline-exceptions.toml": text})
        self.assertEqual(rules, [])

    def test_each_bad_record_is_an_error_and_excuses_nothing(self):
        cases = {
            "expired": record(expires="2027-01-14"),
            "unknown id": record(control="BL-99"),
            "malformed id": record(control="BL-1"),
            "no owner": record(owner=None),
            "no approval": record(approved_in=None),
            "approval not a pull request": record(approved_in="https://github.com/example/repo/issues/7"),
            "no expiry": record(expires=None),
            "bad expiry": record(expires="soon"),
            "no reason": record(reason=" "),
        }
        for name, text in cases.items():
            with self.subTest(name):
                rules, exceptions, results = self.run_checks({".github/baseline-exceptions.toml": text})
                self.assertEqual(rules, ["BL-00", "BL-11"])
                self.assertEqual(exceptions, {})
                self.assertIn("excuses nothing", next(r[2] for r in results if r[0] == "BL-00"))

    def test_expires_today_is_still_valid(self):
        rules, _, _ = self.run_checks({".github/baseline-exceptions.toml": record(expires="2027-01-15")})
        self.assertEqual(rules, [])

    def test_unreadable_toml_is_an_error(self):
        rules, _, results = self.run_checks({".github/baseline-exceptions.toml": "[[exception]\n"})
        self.assertEqual(rules, ["BL-00", "BL-11"])

    def test_retired_control_cannot_be_excused(self):
        with tempfile.TemporaryDirectory() as directory:
            controls = Path(directory) / "controls.toml"
            controls.write_text('[[control]]\nid = "BL-11"\nstatus = "retired"\n', encoding="utf-8")
            self.assertIn("retired", baseline.id_problem("BL-11", baseline.control_statuses(controls)))
        self.assertIsNone(baseline.id_problem("BL-11", baseline.control_statuses()))

    def test_legacy_line_with_unknown_id_is_an_error(self):
        rules, exceptions, _ = self.run_checks({".github/baseline-exceptions.txt": "BL-99: typo\n"})
        self.assertEqual(rules, ["BL-00", "BL-11"])
        self.assertEqual(exceptions, {})

    def test_toml_record_wins_over_a_legacy_line(self):
        files = {".github/baseline-exceptions.toml": record(), ".github/baseline-exceptions.txt": "BL-11: old\n"}
        rules, exceptions, _ = self.run_checks(files)
        self.assertEqual(rules, ["BL-00L"])
        self.assertEqual(exceptions["BL-11"]["source"], ".github/baseline-exceptions.toml")

    def test_exceptions_option_can_name_a_toml_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for name, text in {**GOOD, "ci/exceptions.toml": record()}.items():
                if name != ".editorconfig":
                    (root / name).parent.mkdir(parents=True, exist_ok=True)
                    (root / name).write_text(text, encoding="utf-8")
            results, _ = baseline.findings(root, "ci/exceptions.toml", today=self.TODAY)
            self.assertEqual([r for r in results if r[0] != "BL-62"], [])

    def test_optional_fields_are_kept(self):
        text = record() + 'compensating_controls = ["BL-12 review of every change"]\nreview = 2027-03-31\n'
        rules, exceptions, _ = self.run_checks({".github/baseline-exceptions.toml": text})
        self.assertEqual(rules, [])
        self.assertEqual(exceptions["BL-11"]["compensating_controls"], ["BL-12 review of every change"])
        self.assertEqual(exceptions["BL-11"]["review"], "2027-03-31")
        rules, exceptions, _ = self.run_checks({".github/baseline-exceptions.toml": record()})
        self.assertEqual((exceptions["BL-11"]["compensating_controls"], exceptions["BL-11"]["review"]), ([], None))

    def test_bad_optional_fields_excuse_nothing(self):
        cases = {
            "compensating not a list": 'compensating_controls = "BL-12"\n',
            "empty compensating entry": 'compensating_controls = [" "]\n',
            "review after expiry": "review = 2027-07-01\n",
            "review not a date": 'review = "soon"\n',
        }
        for name, extra in cases.items():
            with self.subTest(name):
                rules, exceptions, results = self.run_checks({".github/baseline-exceptions.toml": record() + extra})
                self.assertEqual(rules, ["BL-00", "BL-11"])
                self.assertEqual(exceptions, {})

    def test_legacy_lines_stop_counting_on_the_cut_off_date(self):
        self.assertEqual(LEGACY_FAILS_FROM, datetime.date(2027, 3, 31))
        files = {".github/baseline-exceptions.txt": "# comment\nBL-11: generated code only\n"}
        baseline.LEGACY_FAILS_FROM = LEGACY_FAILS_FROM
        try:
            self.TODAY = LEGACY_FAILS_FROM - datetime.timedelta(days=1)
            rules, exceptions, results = self.run_checks(files)
            self.assertEqual((rules, list(exceptions)), (["BL-00L"], ["BL-11"]))
            self.assertIn("2027-03-31", results[0][2])
            self.TODAY = LEGACY_FAILS_FROM
            rules, exceptions, results = self.run_checks(files)
            self.assertEqual((rules, exceptions), (["BL-00", "BL-11"], {}))
            self.assertIn("excuses nothing", next(r[2] for r in results if r[0] == "BL-00"))
        finally:
            baseline.LEGACY_FAILS_FROM = datetime.date.max


class BlockedTests(unittest.TestCase):
    def test_a_check_that_cannot_read_its_input_is_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for name, text in GOOD.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text, encoding="utf-8")
            (root / ".github/workflows/ci.yml").write_bytes(b"name: ci\n\xff\xfe not text\n")
            results, _ = baseline.findings(root)
            blocked = [r for r in results if r[0] == baseline.BLOCKED]
            self.assertIn("check_workflows", [r[1] for r in blocked])
            self.assertIn("UnicodeDecodeError", blocked[0][2])
            self.assertNotIn(baseline.BLOCKED, baseline.REPORT_ONLY)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(baseline.main([str(root)]), 1)


if __name__ == "__main__":
    unittest.main()
