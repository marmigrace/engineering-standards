import importlib.util
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bootstrap", ROOT / "scripts" / "bootstrap.py")
bootstrap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap)


def run(*args):
    out = io.StringIO()
    with redirect_stdout(out):
        code = bootstrap.main([str(a) for a in args])
    return code, out.getvalue()


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                   env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid", "HOME": "/tmp",
                        "PATH": "/usr/bin:/bin:/usr/local/bin"})


class BootstrapTests(unittest.TestCase):
    """Synthetic repositories only: each test makes its own temporary Git repository."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        (self.repo / "README.md").write_text("# Synthetic\n")
        self.commit()
        self.manifest = bootstrap.load_manifest()
        self.required = [e["target"] for e in self.manifest["file"] if not e.get("optional")]

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def commit(self):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "x", "--allow-empty")

    def statuses(self, *extra):
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "r.json"
            code, out = run(self.repo, "--json", report, *extra)
            self.assertEqual(code, 0, out)
            return {f["target"]: f["status"] for f in json.loads(report.read_text())["files"]}

    def snapshot(self):
        return {p.relative_to(self.repo).as_posix(): p.read_bytes()
                for p in self.repo.rglob("*") if p.is_file() and ".git" not in p.relative_to(self.repo).parts}

    def test_dry_run_proposes_and_writes_nothing(self):
        before = self.snapshot()
        self.assertEqual(set(self.statuses().values()), {"create"})
        self.assertEqual(self.snapshot(), before)

    def test_apply_creates_files_and_lock(self):
        code, out = run(self.repo, "--apply")
        self.assertEqual(code, 0, out)
        for target in self.required:
            self.assertTrue((self.repo / target).is_file(), target)
        lock = (self.repo / bootstrap.LOCK).read_text()
        self.assertIn('baseline = "2027.01"', lock)
        self.assertFalse((self.repo / ".github/CODEOWNERS").exists())  # optional, not asked for

    def test_second_run_changes_nothing(self):
        run(self.repo, "--apply")
        self.commit()
        after_first = self.snapshot()
        code, out = run(self.repo, "--apply")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.snapshot(), after_first)
        self.assertEqual(set(self.statuses().values()), {"current"})

    def test_conflicting_user_edit_is_kept(self):
        run(self.repo, "--apply")
        (self.repo / "AGENTS.md").write_text("# Our own agent rules\n")
        self.commit()
        self.assertEqual(self.statuses()["AGENTS.md"], "keep")
        run(self.repo, "--apply")
        self.assertEqual((self.repo / "AGENTS.md").read_text(), "# Our own agent rules\n")
        code, out = run(self.repo, "--diff")
        self.assertIn("AGENTS.md (template)", out)

    def test_existing_file_before_bootstrap_is_kept(self):
        (self.repo / ".editorconfig").write_text("root = true\n")
        self.commit()
        self.assertEqual(self.statuses()[".editorconfig"], "keep")
        run(self.repo, "--apply")
        self.assertEqual((self.repo / ".editorconfig").read_text(), "root = true\n")

    def test_untouched_copy_updates_when_the_template_changes(self):
        run(self.repo, "--apply")
        self.commit()
        templates = self.tmp / "templates"
        shutil.copytree(ROOT / "templates", templates)
        (templates / "repo/CLAUDE.md").write_text("# Claude instructions\n\nNew wording.\n")
        manifest = self.tmp / "manifest.toml"
        manifest.write_text((ROOT / "templates/manifest.toml").read_text().replace(
            'source = "templates/repo/CLAUDE.md"', f'source = "{(templates / "repo/CLAUDE.md").as_posix()}"'))
        (self.repo / "AGENTS.md").write_text("# Edited\n")
        self.commit()
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "r.json"
            run(self.repo, "--manifest", manifest, "--json", report)
            status = {f["target"]: f["status"] for f in json.loads(report.read_text())["files"]}
        self.assertEqual(status["CLAUDE.md"], "update")
        self.assertEqual(status["AGENTS.md"], "keep")
        code, out = run(self.repo, "--manifest", manifest, "--apply")
        self.assertEqual(code, 0, out)
        self.assertIn("New wording.", (self.repo / "CLAUDE.md").read_text())
        self.assertEqual((self.repo / "AGENTS.md").read_text(), "# Edited\n")

    def test_apply_refuses_a_dirty_tree(self):
        (self.repo / "notes.txt").write_text("work in progress\n")
        code, out = run(self.repo, "--apply")
        self.assertEqual(code, 2)
        self.assertIn("uncommitted changes", out)
        self.assertFalse((self.repo / "AGENTS.md").exists())

    def test_apply_refuses_a_directory_without_git(self):
        plain = self.tmp / "plain"
        plain.mkdir()
        code, out = run(plain, "--apply")
        self.assertEqual(code, 2)
        self.assertIn("not a Git working tree", out)
        self.assertEqual(list(plain.iterdir()), [])

    def test_rollback_with_git_restores_the_repository(self):
        before = self.snapshot()
        run(self.repo, "--apply")
        git(self.repo, "clean", "-fdq")
        git(self.repo, "restore", ".")
        self.assertEqual(self.snapshot(), before)

    def test_optional_file_only_when_asked(self):
        self.assertNotIn(".github/CODEOWNERS", self.statuses())
        self.assertEqual(self.statuses("--with", ".github/CODEOWNERS")[".github/CODEOWNERS"], "create")
        code, out = run(self.repo, "--with", "nope.txt")
        self.assertEqual(code, 2)

    def test_symlinked_target_is_never_followed(self):
        outside = self.tmp / "outside.txt"
        outside.write_text("secret\n")
        (self.repo / "CLAUDE.md").symlink_to(outside)
        self.commit()
        self.assertEqual(self.statuses()["CLAUDE.md"], "keep")
        run(self.repo, "--apply")
        self.assertEqual(outside.read_text(), "secret\n")

    def test_symlinked_parent_folder_is_never_followed(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        (self.repo / ".github").symlink_to(outside)
        self.commit()
        for extra in ((), ("--apply",)):
            code, out = run(self.repo, *extra)
            self.assertEqual(code, 2, out)
            self.assertIn(".github is a symbolic link", out)
        self.assertEqual(list(outside.iterdir()), [])

    def test_symlinked_lock_file_is_refused(self):
        target = self.tmp / "elsewhere.toml"
        target.write_text("[files]\n")
        (self.repo / ".github").mkdir()
        (self.repo / bootstrap.LOCK).symlink_to(target)
        self.commit()
        code, out = run(self.repo, "--apply")
        self.assertEqual(code, 2, out)
        self.assertIn("must be a plain file", out)
        self.assertEqual(target.read_text(), "[files]\n")
        self.assertFalse((self.repo / "CLAUDE.md").exists())

    def test_parent_that_is_a_file_is_refused_before_any_write(self):
        (self.repo / ".github").write_text("not a folder\n")
        self.commit()
        code, out = run(self.repo, "--apply")
        self.assertEqual(code, 2, out)
        self.assertIn(".github is a file, not a folder", out)
        self.assertFalse((self.repo / "CLAUDE.md").exists())


class ManifestTests(unittest.TestCase):
    def write(self, text):
        path = Path(self.tmp.name) / "manifest.toml"
        path.write_text(text)
        return path

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.good = (ROOT / "templates/manifest.toml").read_text()

    def tearDown(self):
        self.tmp.cleanup()

    def test_repository_manifest_is_valid(self):
        code, out = run("--check-manifest")
        self.assertEqual(code, 0, out)

    def test_invalid_manifests_are_refused(self):
        cases = {
            "baseline drift": (self.good.replace('baseline = "2027.01"', 'baseline = "2026.12"'), "docs/baseline/controls.toml"),
            "missing source": (self.good.replace("templates/repo/CLAUDE.md", "templates/repo/NOPE.md"), "source file does not exist"),
            "escaping target": (self.good.replace('target = "CLAUDE.md"', 'target = "../CLAUDE.md"'), "relative path inside"),
            "into .git": (self.good.replace('target = "CLAUDE.md"', 'target = ".git/hooks/pre-commit"'), "relative path inside"),
            "dot": (self.good.replace('target = "CLAUDE.md"', 'target = "."'), "relative path inside"),
            "into .GIT": (self.good.replace('target = "CLAUDE.md"', 'target = ".GIT/config"'), "relative path inside"),
            "absolute": (self.good.replace('target = "CLAUDE.md"', 'target = "/etc/passwd"'), "relative path inside"),
            "the lock": (self.good.replace('target = "CLAUDE.md"', f'target = "{bootstrap.LOCK}"'), "relative path inside"),
            "duplicate": (self.good.replace('target = "CLAUDE.md"', 'target = "AGENTS.md"'), "listed twice"),
            "schema": (self.good.replace("template-manifest/1", "template-manifest/0"), "schema must be"),
        }
        for name, (text, message) in cases.items():
            with self.subTest(name):
                code, out = run("--check-manifest", "--manifest", self.write(text))
                self.assertEqual(code, 2, out)
                self.assertIn(message, out)


if __name__ == "__main__":
    unittest.main()
