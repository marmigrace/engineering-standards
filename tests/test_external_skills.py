import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("external_skills", ROOT / "scripts/external_skills.py")
ext = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ext)


class ExternalSkillsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root / "source"
        self.source.mkdir()
        self.workspace = self.root / "workspace"
        self.workspace.mkdir()
        self.name = "example"
        self.skill = self.source / "skills/example"
        self.skill.mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("---\nname: example\ndescription: Synthetic task\n---\n# Example\n")
        (self.source / "LICENSE").write_text("Synthetic licence fixture\n")
        (self.source / "apm.yml").write_text("version: 1.0.0\n")
        self.git("init", "-q")
        self.commit()
        self.lock = self.make_lock()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.source), "-c", "user.name=Fixture", "-c",
                               "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false", *args],
                              check=True, capture_output=True, text=True).stdout.strip()

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "Synthetic test source")

    def make_lock(self):
        return self.make_lock_for("skills/example", "apm.yml")

    def make_lock_for(self, skill, manifest):
        return {"schema": "external-skills-lock/1", "source": "https://github.com/example/source",
                "commit": self.git("rev-parse", "HEAD"), "tree": self.git("rev-parse", "HEAD^{tree}"),
                "licence": {"spdx": "MIT", "path": "LICENSE", "blob": self.git("rev-parse", "HEAD:LICENSE")},
                "manifest": {"path": manifest, "blob": self.git("rev-parse", "HEAD:" + manifest)},
                "skills": {self.name: {"path": skill, "tree": self.git("rev-parse", "HEAD:" + skill),
                                       "skill_blob": self.git("rev-parse", f"HEAD:{skill}/SKILL.md"),
                                       "files": len(self.git("ls-tree", "-r", "HEAD:" + skill).splitlines()),
                                       "policy": "pilot-docs-only"}}, "profiles": {"example-profile": [self.name]}}

    def inspect(self):
        licence, packages = ext.inspect(self.source, self.lock, [self.name])
        return licence, packages[self.name]

    def approval(self, licence, package, target="codex"):
        return {"schema": "external-skill-pilot-review/1", "decision": "approved-offline-pilot",
                "source": self.lock["source"], "commit": self.lock["commit"], "skill": self.name,
                "package_sha256": package[1]["package_sha256"], "licence_sha256": ext.sha(licence),
                "target": target, "workspace": str(self.workspace), "offline_only": True,
                "reviewed_by": "Synthetic fixture", "approval_ref": "test", "sandbox_ref": "test"}

    def test_catalogue_pins_and_profiles(self):
        lock = ext.load_lock(ROOT / "capabilities/azure-skills.lock.json")
        self.assertEqual(len(lock["skills"]), 59)
        self.assertEqual(set(lock["profiles"]), {
            "azure-architecture", "azure-aac", "azure-engineering", "azure-assurance",
            "azure-finops", "azure-operations", "azure-ai", "azure-deployment",
        })
        self.assertEqual(set().union(*lock["profiles"].values()), set(lock["skills"]))
        candidates = {name for name, row in lock["skills"].items() if row["policy"] == "pilot-docs-only"}
        self.assertEqual(candidates, {
            "azure-messaging", "azure-compliance", "azure-reliability",
            "cost-estimation", "azure-enterprise-infra-planner",
        })
        for name in ("azure-diagnostics", "azure-validate"):
            self.assertEqual(lock["skills"][name]["policy"], "review-only", name)
        for name in ("azure-deploy", "aks-network-capture", "deploy-model", "entra-app-registration"):
            self.assertEqual(lock["skills"][name]["policy"], "restricted", name)

    def test_immutable_commit_ignores_uncommitted_changes(self):
        before = self.inspect()
        (self.skill / "SKILL.md").write_text("Changed uncommitted content")
        self.assertEqual(self.inspect(), before)

    def test_mismatched_tree_and_licence_block(self):
        original = self.lock["skills"][self.name]["tree"]
        self.lock["skills"][self.name]["tree"] = "0" * 40
        with self.assertRaises(ValueError):
            self.inspect()
        self.lock["skills"][self.name]["tree"] = original
        self.lock["licence"]["blob"] = "0" * 40
        with self.assertRaises(ValueError):
            self.inspect()

    def test_manifest_rejects_floating_pin_and_unknown_profile_member(self):
        path = self.root / "lock.json"
        self.lock["commit"] = "main"
        path.write_text(json.dumps(self.lock))
        with self.assertRaises(ValueError):
            ext.load_lock(path)
        self.lock = self.make_lock()
        self.lock["profiles"]["bad"] = ["missing"]
        path.write_text(json.dumps(self.lock))
        with self.assertRaises(ValueError):
            ext.load_lock(path)

    def plugin_source(self):
        """Move the fixture into a marketplace plugin layout and return its lock and lock path."""
        manifest = self.source / "plugins/core/.claude-plugin/plugin.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text('{"name": "core", "version": "1.0.0"}\n')
        (self.source / "plugins/core/skills").mkdir()
        self.skill.rename(self.source / "plugins/core/skills/example")
        self.skill = self.source / "plugins/core/skills/example"
        (self.source / "marketplace.json").write_text('{"name": "market"}\n')
        self.commit()
        lock = self.make_lock_for("plugins/core/skills/example", "marketplace.json")
        lock["skills"][self.name].update(plugin="core", plugin_version="1.0.0")
        return lock, self.root / "lock.json"

    def check(self, lock, path, *args):
        path.write_text(json.dumps(lock))
        with redirect_stdout(io.StringIO()):
            return ext.main(["check", "--lock", str(path), *(args or ("--source", str(self.source)))])

    def test_check_passes_on_a_matching_lock_and_in_a_shallow_clone(self):
        lock, path = self.plugin_source()
        self.assertEqual(self.check(lock, path), 0)
        (self.source / "later.txt").write_text("later\n")
        self.commit()
        shallow = self.root / "shallow"
        subprocess.run(["git", "clone", "-q", "--depth", "2", self.source.as_uri(), str(shallow)], check=True)
        self.assertEqual(self.check(lock, path, "--source", str(shallow)), 0)

    def test_check_blocks_a_missing_malformed_or_edited_lock(self):
        lock, path = self.plugin_source()
        with redirect_stdout(io.StringIO()):
            self.assertEqual(ext.main(["check", "--lock", str(path), "--source", str(self.source)]), 1)
        path.write_text("{not json")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(ext.main(["check", "--lock", str(path), "--source", str(self.source)]), 1)
        for key, value in (("tree", "0" * 40), ("skill_blob", "0" * 40), ("files", 2),
                           ("plugin_version", "9.9.9"), ("plugin", "nope")):
            with self.subTest(key=key):
                edited = json.loads(json.dumps(lock))
                edited["skills"][self.name][key] = value
                self.assertEqual(self.check(edited, path), 1)
        for key in ("commit", "tree"):
            with self.subTest(key=key):
                self.assertEqual(self.check({**lock, key: "0" * 40}, path), 1)

    def test_check_blocks_edited_untracked_and_unlisted_packages(self):
        lock, path = self.plugin_source()
        skill = self.skill / "SKILL.md"
        original = skill.read_text()
        skill.write_text(original + "Unreviewed step.\n")
        self.assertEqual(self.check(lock, path), 1)
        skill.write_text(original)
        (self.skill / "extra.md").write_text("Untracked\n")
        self.assertEqual(self.check(lock, path), 1)
        (self.skill / "extra.md").unlink()
        other = self.source / "plugins/core/skills/other/SKILL.md"
        other.parent.mkdir()
        other.write_text("---\nname: other\n---\n")
        self.assertEqual(self.check(lock, path), 1)

    def test_check_blocks_a_pin_that_is_not_in_the_history(self):
        lock, path = self.plugin_source()
        self.git("commit", "--amend", "-qm", "Rewritten, as a squash merge would")
        self.assertEqual(self.check(lock, path), 1)

    def test_check_blocks_a_second_loading_route(self):
        lock, path = self.plugin_source()
        workspace = ("--workspace", str(self.workspace))
        settings = self.workspace / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text('{"enabledPlugins": {"core@market": true}}')
        self.assertEqual(self.check(lock, path, "--source", str(self.source), *workspace), 0)
        for folder in (".claude/skills", ".agents/skills", ".github/skills", ".gemini/skills"):
            with self.subTest(folder=folder):
                copy = self.workspace / folder / self.name
                copy.mkdir(parents=True)
                self.assertEqual(self.check(lock, path, "--source", str(self.source), *workspace), 1)
                copy.rmdir()
        settings.write_text('{"enabledPlugins": {"core@market": false, "core@another": true}}')
        (self.workspace / ".claude/skills" / self.name).mkdir()
        self.assertEqual(self.check(lock, path, "--source", str(self.source), *workspace), 0)
        (self.workspace / ".agents/skills" / self.name).mkdir()
        self.assertEqual(self.check(lock, path, "--source", str(self.source), *workspace), 1)

    def test_check_accepts_aliases_of_the_source_until_the_plugin_is_also_on(self):
        lock, path = self.plugin_source()
        both = ("--source", str(self.source), "--workspace", str(self.source))
        alias = self.source / ".claude/skills" / self.name
        alias.parent.mkdir(parents=True)
        alias.symlink_to("../../plugins/core/skills/example")
        self.assertEqual(self.check(lock, path, *both), 0)
        (self.source / ".claude/settings.json").write_text('{"enabledPlugins": {"core@market": true}}')
        self.assertEqual(self.check(lock, path, *both), 1)

    def test_verify_rejects_a_second_loading_route(self):
        licence, package = self.inspect()
        ext.install(self.lock, self.name, package, licence, "claude-code", self.workspace,
                    self.approval(licence, package, "claude-code"))
        args = (self.name, package, licence, "claude-code", self.workspace)
        ext.verify(*args, plugin="core@market")
        settings = self.workspace / ".claude/settings.local.json"
        settings.write_text('{"enabledPlugins": {"core@market": true}}')
        with self.assertRaisesRegex(ValueError, "second loading route"):
            ext.verify(*args, plugin="core@market")
        settings.unlink()
        (self.workspace / ".gemini/skills" / self.name).mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "second loading route"):
            ext.verify(*args)

    def test_inspect_rejects_a_wrong_plugin_version(self):
        lock, _ = self.plugin_source()
        ext.inspect(self.source, lock, [self.name])
        lock["skills"][self.name]["plugin_version"] = "9.9.9"
        with self.assertRaisesRegex(ValueError, "Plugin pin mismatch"):
            ext.inspect(self.source, lock, [self.name])

    def test_missing_lock_fails_closed(self):
        with redirect_stdout(io.StringIO()) as output:
            result = ext.main(["catalogue", "--lock", str(self.root / "missing-lock.json")])
        self.assertEqual(result, 1)
        self.assertEqual(json.loads(output.getvalue())["status"], "BLOCKED")

    def test_symlink_and_escaping_path_block(self):
        (self.skill / "link.md").symlink_to("../../LICENSE")
        self.commit()
        self.lock = self.make_lock()
        with self.assertRaises(ValueError):
            self.inspect()
        for path in ("../escape", "/escape", "a/../../b", ".", ".git/x", "a\\b"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                ext.relative(path)

    def test_install_review_and_verify_drift(self):
        licence, package = self.inspect()
        dest = ext.install(self.lock, self.name, package, licence, "codex", self.workspace,
                           self.approval(licence, package))
        self.assertEqual(ext.verify(self.name, package, licence, "codex", self.workspace), dest)
        self.assertEqual((dest / "LICENSE").read_bytes(), licence)
        self.assertFalse((dest / "SKILL.md").stat().st_mode & 0o111)
        (dest / "SKILL.md").write_text("changed")
        with self.assertRaises(ValueError):
            ext.verify(self.name, package, licence, "codex", self.workspace)

    def test_verify_covers_nested_and_rejects_untracked_package_files(self):
        reference = self.skill / "references/guide.md"
        reference.parent.mkdir()
        reference.write_text("Reviewed guide\n")
        self.commit()
        self.lock = self.make_lock()
        licence, package = self.inspect()
        dest = ext.install(self.lock, self.name, package, licence, "codex", self.workspace,
                           self.approval(licence, package))
        self.assertIn("references/guide.md", package[1]["files"])
        self.assertEqual(ext.verify(self.name, package, licence, "codex", self.workspace), dest)
        (dest / "unexpected.md").write_text("Unreviewed file\n")
        with self.assertRaises(ValueError):
            ext.verify(self.name, package, licence, "codex", self.workspace)

        (dest / "untracked.md").write_text("Not in the reviewed package\n")
        with self.assertRaisesRegex(ValueError, "differs from reviewed source"):
            ext.verify(self.name, package, licence, "codex", self.workspace)

    def test_missing_or_mismatched_review_blocks(self):
        licence, package = self.inspect()
        for bad in ({}, {"skill": "other"}, {"workspace": str(self.root)}, {"target": "claude-code"},
                    {"package_sha256": "wrong"}, {"licence_sha256": "wrong"},
                    {"commit": "0" * 40}, {"offline_only": False}):
            approval = self.approval(licence, package) | bad if bad else {}
            with self.assertRaises(ValueError):
                ext.install(self.lock, self.name, package, licence, "codex", self.workspace, approval)
        self.assertFalse((self.workspace / ".agents").exists())

    def test_existing_copy_is_not_overwritten_or_duplicated(self):
        licence, package = self.inspect()
        prior = self.workspace / ".claude/skills/example"
        prior.mkdir(parents=True)
        (prior / "SKILL.md").write_text("existing")
        with self.assertRaises(ValueError):
            ext.install(self.lock, self.name, package, licence, "codex", self.workspace, self.approval(licence, package))
        self.assertEqual((prior / "SKILL.md").read_text(), "existing")

    def test_owner_review_cannot_override_package_policy(self):
        self.lock["skills"][self.name]["policy"] = "review-only"
        licence, package = self.inspect()
        approval = self.approval(licence, package)
        with self.assertRaisesRegex(ValueError, "review-only"):
            ext.install(self.lock, self.name, package, licence, "codex", self.workspace, approval)
        self.assertEqual(list(self.workspace.iterdir()), [])

    def test_restricted_and_executable_content_refused(self):
        licence, package = self.inspect()
        package[1]["policy"] = "restricted"
        with self.assertRaises(ValueError):
            ext.pilot_files(self.name, package, licence)
        script = self.skill / "run.sh"
        script.write_text("exit 0\n")
        script.chmod(0o755)
        self.commit()
        self.lock = self.make_lock()
        licence, package = self.inspect()
        with self.assertRaises(ValueError):
            ext.pilot_files(self.name, package, licence)

    def test_frontmatter_permission_refused(self):
        (self.skill / "SKILL.md").write_text("---\nname: example\nallowed-tools: Bash\n---\nTest\n")
        self.commit()
        self.lock = self.make_lock()
        licence, package = self.inspect()
        with self.assertRaises(ValueError):
            ext.pilot_files(self.name, package, licence)

    def test_stage_never_installs_or_overwrites(self):
        path = self.root / "lock.json"
        path.write_text(json.dumps(self.lock))
        dest = self.root / "review"
        args = ["stage", "--lock", str(path), "--source", str(self.source), "--skill", self.name,
                "--destination", str(dest)]
        self.assertEqual(ext.main(args), 0)
        receipt = json.loads((dest / "inspection.json").read_text())
        self.assertFalse(receipt["authorised_for_execution"])
        self.assertEqual(receipt["evaluation"], "NOT RUN")
        self.assertEqual(ext.main(args), 1)
        self.assertEqual(ext.main(args[:-1] + [str(self.workspace / ".agents/skills")]), 1)

    def test_duplicate_json_keys_block(self):
        p = self.root / "bad.json"
        p.write_text('{"a": 1, "a": 2}')
        with self.assertRaises(ValueError):
            ext.read_json(p)


if __name__ == "__main__":
    unittest.main()
