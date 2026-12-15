"""Check a repository against the automated items of the repository baseline.

The baseline: https://github.com/marmigrace/engineering-standards/blob/main/docs/baseline/index.md

Dependency-free (Python 3.9+ and Git). Run from anywhere inside the repository:

    python3 scripts/check_baseline.py [PATH] [--exceptions FILE]

Exceptions: record them in .github/baseline-exceptions.toml, one [[exception]]
table each with id, reason, owner, approved_in (the URL of the pull request that
added it) and expires (a date). An exception with a missing field, an unknown or
retired ID, or a past expiry date is itself an error (BL-00) and excuses nothing.
The legacy .github/baseline-exceptions.txt (or FILE, relative to the repository
root), one "BL-NN: reason" per line, still works in baseline 2027.01 but each
line is reported (BL-00L, report only) until it moves to the TOML file. From
LEGACY_FAILS_FROM (31 March 2027) a legacy line is a BL-00 error and excuses nothing.
An exception may also give compensating_controls (a list of what else limits the
risk) and review (the date of its next review, on or before expires).

A check that cannot read its input (for example a file that is not UTF-8 text)
is reported as BLOCKED, never as a pass, and fails the run.
"""

import argparse
import datetime
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

try:
    import tomllib
except ModuleNotFoundError:  # Python before 3.11: the TOML exceptions file needs 3.11
    tomllib = None

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_lessons as lessons_register  # noqa: E402
import check_local_links as local_links  # noqa: E402
import check_workflows as workflow_conventions  # noqa: E402

MAX_SCAN_BYTES = 1_000_000
EXCEPTIONS_FILE = ".github/baseline-exceptions.txt"
EXCEPTIONS_TOML = ".github/baseline-exceptions.toml"
CONTROLS_FILE = Path(__file__).resolve().parents[1] / "docs/baseline/controls.toml"
LEGACY_EXCEPTION = "BL-00L"
EXCEPTION_FIELDS = ("id", "reason", "owner", "approved_in", "expires")
OPTIONAL_EXCEPTION_FIELDS = ("compensating_controls", "review")
# Proposed by the board review on 12 Dec 2026; the owner may move it (docs/baseline/releases.md).
LEGACY_FAILS_FROM = datetime.date(2027, 3, 31)
BLOCKED = "BLOCKED"
PULL_REQUEST_URL = re.compile(r"^https://github\.com/[^/\s]+/[^/\s]+/pull/\d+$")
# Controls whose findings are reported but do not fail the check yet.
REPORT_ONLY = {"BL-62", "BL-63", LEGACY_EXCEPTION}
BASELINE_URL = "https://github.com/marmigrace/engineering-standards/blob/main/docs/baseline/index.md"

SECRET_FILENAMES = re.compile(
    r"(^|/)(\.env(\.(?!example$)[^/]+)?|id_(rsa|dsa|ecdsa|ed25519)|[^/]+\.(pem|key|pfx|p12|jks|keystore)"
    r"|credentials\.json|service-account[^/]*\.json)$"
)
SECRET_PATTERNS = {
    "private key": re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
    "AWS access key ID": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})\b"),
    "Anthropic API key": re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}"),
    "OpenAI API key": re.compile(r"\bsk-(?:(?:proj|svcacct|admin)-[A-Za-z0-9_-]{40,}|[A-Za-z0-9]{32,}\b)"),
    "Slack token": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    "Azure storage key": re.compile(r"AccountKey=[A-Za-z0-9+/]{80,}={0,2}"),
}
USES = re.compile(r"^\s*-?\s*uses:\s*['\"]?([^\s'\"#]+)")
SHA_PIN = re.compile(r"@[0-9a-f]{40}$")
RISKY_TRIGGER = re.compile(r"\b(pull_request_target|workflow_run)\b")
DEPENDABOT_ACTIONS = re.compile(r"package-ecosystem:\s*['\"]?github-actions['\"]?")
EXCEPTION_LINE = re.compile(r"^(BL-\d{2})\s*:\s*(.*)$")

# Agent tooling (AI tier). Ideas adapted from affaan-m/ECC (MIT); see docs/ai/agent-harness.md.
MCP_CONFIGS = re.compile(r"(^|/)(\.mcp\.json|mcp\.json|\.vscode/mcp\.json|\.cursor/mcp\.json)$")
PACKAGE_RUNNERS = {"npx", "bunx", "pnpx", "uvx", "pipx"}
NPM_PINNED = re.compile(r"^(@[^/@\s]+/)?[^@\s]+@v?\d+\.\d+\.\d+([-+][0-9A-Za-z.-]+)?$")
PY_PINNED = re.compile(r"^[A-Za-z0-9._\[\],-]+==[0-9][0-9A-Za-z.+!-]*$")
AGENT_FILES = re.compile(
    r"(^|/)(AGENTS\.md|CLAUDE\.md|GEMINI\.md|SKILL\.md|copilot-instructions\.md|[^/]+\.(agent|prompt|instructions)\.md)$"
    r"|^(\.claude|\.github/(agents|prompts|instructions|skills)|\.cursor/rules|agents|skills)/.+\.(md|mdc|json|ya?ml)$"
)
HIDDEN_CHARS = re.compile("[\u200b-\u200f\u2028-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]")
SKILL_ROOTS = ("skills/", ".claude/skills/", ".github/skills/", ".agents/skills/", ".gemini/skills/")
SKILL_NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PLUGIN_SKILL_ROOT = re.compile(r"^plugins/[^/]+/skills/")
# A distributed package, or a folder that holds packages.
PLUGIN_SKILL_PACKAGE = re.compile(r"^plugins/[^/]+/skills/[^/]+(?=/)")
PLUGIN_SKILL_PATH = re.compile(r"^plugins/[^/]+(/skills(/.*)?)?$")
MARKETPLACE = ".claude-plugin/marketplace.json"

# Infrastructure as code (Cloud tier); see docs/cloud/terraform-terragrunt-standard.md.
IAC_STATE = re.compile(r"(^|/)[^/]*\.(tfstate(\.[^/]+)?|tfplan)$")
IAC_SOURCE = re.compile(r"^\s*source\s*=\s*\"([^\"]+)\"")
GIT_SOURCE = re.compile(r"^(git::|hg::|git@|github\.com/|bitbucket\.org/)|\.git(//|\?|$)")
PINNED_REF = re.compile(r"[?&]ref=(?!(main|master|develop|trunk|HEAD)(&|$))[^&\s]+")

# Data and build outputs (Core tier); see docs/security/sensitive-data.md.
# Captures, recordings, database dumps and compiled output do not belong in Git.
DATA_DUMPS = re.compile(
    r"\.(pcap|pcapng|cap|har|mp4|mov|avi|mkv|wmv|sqlite|sqlite3|db|mdf|ldf|bak|dump|"
    r"pyc|pyo|class|o|obj|exe|dll|so|dylib)$",
    re.IGNORECASE,
)
MAX_FILE_BYTES = 10 * 1024 * 1024

# Accessible images (Core tier); see docs/documentation/generated-documents.md.
MARKDOWN_IMAGE = re.compile(r"!\[([^\]]*)\]\(")
HTML_IMG = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
HTML_ALT = re.compile(r"\balt\s*=", re.IGNORECASE)
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")

# Containers (Code tier); see docs/cloud/containers.md.
DOCKERFILE = re.compile(r"(^|/)(Dockerfile|Containerfile)(\.[^/]+)?$|(^|/)[^/]+\.(dockerfile|Dockerfile)$")
FROM_LINE = re.compile(r"^FROM\s+(?:--\S+\s+)*(\S+)(?:\s+AS\s+(\S+))?", re.IGNORECASE)
USER_LINE = re.compile(r"^USER\s+(\S+)", re.IGNORECASE)
ROOT_USERS = {"root", "0", "0:0", "root:root"}

# Shared agent instructions stay short enough to load in full (Core tier); see docs/delivery/repository-structure.md.
AGENTS_MAX_LINES = 150

# README structure (Core tier); see docs/documentation/readme-standard.md.
README_TOP_LINES = 60
README_TOC_THRESHOLD = 100
LIFECYCLE = re.compile(
    r"^\s*(?:>\s*)?\*\*Status:?\s*(?:\*\*)?:?\s*\**\s*(Active|Maintained|Frozen|Archived)\b"
    r"|repostatus\.org/badges/",
    re.IGNORECASE,
)
MD_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
HTML_H1 = re.compile(r"<h1\b", re.IGNORECASE)
README_SECTIONS = {
    "getting-started heading (Getting started, Quick start, Install, Usage or Start here)":
        re.compile(r"getting started|quick ?start|install|usage|run it|start here|start reading|how to use", re.I),
    "contributing heading (Contributing, Working here or Support)":
        re.compile(r"contribut|working here|working on this|support|talk to me", re.I),
    "licence heading (Licence or License)": re.compile(r"licen[cs]e", re.I),
}
TOC_HEADING = re.compile(r"contents", re.I)
IN_PAGE_LINK = re.compile(r"\]\(#|href=[\"']#", re.I)

# Repository structure (Core tier); see docs/delivery/repository-structure.md.
DOC_FORMATS = (".md", ".rst", ".txt", ".adoc")


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def listed_paths(root):
    """Paths Git tracks or would add, including symlinks to folders."""
    output = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    )
    return sorted({p.decode("utf-8") for p in output.split(b"\0") if p})


def repo_files(root):
    return [p for p in listed_paths(root) if (root / p).is_file()]


def read_text(path):
    """Text of a file up to MAX_SCAN_BYTES, decoding errors replaced."""
    with open(path, "rb") as handle:
        return handle.read(MAX_SCAN_BYTES).decode("utf-8", errors="replace")


def next_fence(line, fence):
    """Track fenced code blocks: returns (is_marker_line, open fence marker or None).

    A fence closes only on the same character, at least as long, with no
    info string, so a ```md example inside a ````md block does not close it.
    """
    match = FENCE.match(line)
    if not match:
        return False, fence
    marker, rest = match.groups()
    if fence is None:
        return True, marker
    if marker[0] == fence[0] and len(marker) >= len(fence) and not rest.strip():
        return True, None
    return False, fence


def strip_comment(line):
    return line.split("#", 1)[0]


def workflows(root, files):
    return [f for f in files if re.match(r"^\.github/workflows/[^/]+\.ya?ml$", f)]


def action_metadata(root, files):
    """action.yml files of actions defined in the repository (their steps can call other actions)."""
    return [f for f in files if re.search(r"(^|/)action\.ya?ml$", f)]


def unpinned_uses(name, lines):
    for number, line in enumerate(lines, 1):
        match = USES.match(line)
        if not match:
            continue
        ref = match.group(1)
        if ref.startswith("./"):
            continue
        if ref.startswith("docker://"):
            if "@sha256:" not in ref:
                yield "BL-08", f"{name}:{number}", f"container not pinned to a digest: {ref}"
        elif not SHA_PIN.search(ref):
            yield "BL-08", f"{name}:{number}", f"action not pinned to a full commit SHA: {ref}"


def first_existing(root, *candidates):
    return next((c for c in candidates if (root / c).is_file()), None)


CHECK_TARGET = re.compile(r"^check\s*:", re.MULTILINE)
TASKFILE_CHECK = re.compile(r"^\s+check\s*:", re.MULTILINE)


def has_check_command(root):
    """BL-04: scripts/check.py, or the stack's own single entry point named `check`."""
    if (root / "scripts/check.py").is_file():
        return True
    for name in ("Makefile", "makefile", "GNUmakefile", "justfile", "Justfile"):
        path = root / name
        if path.is_file() and CHECK_TARGET.search(path.read_text(encoding="utf-8", errors="replace")):
            return True
    for name in ("Taskfile.yml", "Taskfile.yaml"):
        path = root / name
        if path.is_file() and TASKFILE_CHECK.search(path.read_text(encoding="utf-8", errors="replace")):
            return True
    package = root / "package.json"
    if package.is_file():
        try:
            scripts = json.loads(package.read_text(encoding="utf-8")).get("scripts", {})
        except (ValueError, AttributeError):
            scripts = {}
        if isinstance(scripts, dict) and "check" in scripts:
            return True
    return False


def check_documents(root, files):
    if not first_existing(root, "README.md", "README", "readme.md"):
        yield "BL-01", "README.md", "missing README"
    if not first_existing(root, "SECURITY.md", ".github/SECURITY.md", "docs/SECURITY.md"):
        yield "BL-02", "SECURITY.md", "missing security policy"
    if not (root / "AGENTS.md").is_file():
        yield "BL-03", "AGENTS.md", "missing shared agent instructions"
    else:
        lines = len(read_text(root / "AGENTS.md").splitlines())
        if lines > AGENTS_MAX_LINES:
            yield "BL-03", "AGENTS.md", (f"{lines} lines; keep it to {AGENTS_MAX_LINES} and move rules for one "
                                         "folder to a nested AGENTS.md or .github/instructions/")
    for pointer in ("CLAUDE.md", ".github/copilot-instructions.md"):
        path = root / pointer
        if not path.is_file():
            yield "BL-03", pointer, "missing agent entry point"
        elif "AGENTS.md" not in path.read_text(encoding="utf-8", errors="replace"):
            yield "BL-03", pointer, "does not point to AGENTS.md"
    if not has_check_command(root):
        yield "BL-04", "scripts/check.py", ("missing one-command check: add scripts/check.py, or a `check` "
                                            "target in Makefile or justfile, a `check` task in Taskfile.yml "
                                            "or a `check` script in package.json")
    if not first_existing(root, ".github/PULL_REQUEST_TEMPLATE.md", ".github/pull_request_template.md",
                          "PULL_REQUEST_TEMPLATE.md", "docs/pull_request_template.md"):
        yield "BL-12", ".github/PULL_REQUEST_TEMPLATE.md", "missing pull request template"


def check_gitignore(root, files):
    for path in (".env", ".env.local", ".env.production", "CLAUDE.local.md", ".claude/settings.local.json"):
        if git(root, "check-ignore", "-q", "--no-index", path).returncode != 0:
            yield "BL-05", ".gitignore", f"does not ignore {path}"
    if git(root, "check-ignore", "-q", "--no-index", ".env.example").returncode == 0:
        yield "BL-05", ".gitignore", "ignores .env.example, which should be committed"


def check_secrets(root, files):
    for name in files:
        if SECRET_FILENAMES.search(name):
            yield "BL-06", name, "file name suggests a credential; remove it and rotate if real"
            continue
        path = root / name
        if path.stat().st_size > MAX_SCAN_BYTES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for label, pattern in SECRET_PATTERNS.items():
                if pattern.search(line):
                    yield "BL-06", f"{name}:{number}", f"possible {label}; remove it and rotate if real"


def check_workflows(root, files):
    for name in workflows(root, files):
        lines = (root / name).read_text(encoding="utf-8").splitlines()
        top = [i for i, line in enumerate(lines) if re.match(r"^permissions\s*:", line)]
        if not top:
            yield "BL-07", name, "no top-level permissions block"
        else:
            start = top[0]
            inline = strip_comment(lines[start]).split(":", 1)[1].strip()
            block = [inline] if inline else []
            for line in lines[start + 1:]:
                if line.strip().startswith("#"):
                    continue
                if line.strip() and not line.startswith((" ", "\t")):
                    break
                block.append(strip_comment(line))
            if any(re.search(r"(^|:\s*)write(-all)?\s*$", item.strip()) for item in block):
                yield "BL-07", f"{name}:{start + 1}", "top-level permissions grant write; grant it per job instead"
        yield from unpinned_uses(name, lines)
        for number, line in enumerate(lines, 1):
            trigger = RISKY_TRIGGER.search(strip_comment(line))
            if trigger:
                yield "BL-09", f"{name}:{number}", f"uses {trigger.group(1)}; document an exception if it is needed"
    for name in action_metadata(root, files):
        yield from unpinned_uses(name, (root / name).read_text(encoding="utf-8").splitlines())


def check_workflow_conventions(root, files):
    """BL-62: the Auto rules of the GitHub Actions standard (GA-01 to GA-09)."""
    if not workflows(root, files):
        return
    results, _ = workflow_conventions.findings(root=root)
    for rule, where, message in results:
        yield "BL-62", where, f"{rule}: {message}"


def check_lessons(root, files):
    """BL-63: docs/lessons.toml, where present, passes the lessons register check."""
    name = lessons_register.DEFAULT.as_posix()
    if name not in files:
        return
    try:
        lessons = lessons_register.load(root / name)
    except ValueError as error:
        yield "BL-63", name, str(error)
        return
    for problem in lessons_register.validate(lessons, root):
        yield "BL-63", name, problem


def check_config(root, files):
    dependabot = first_existing(root, ".github/dependabot.yml", ".github/dependabot.yaml")
    renovate = first_existing(root, "renovate.json", ".github/renovate.json", "renovate.json5", ".renovaterc")
    if dependabot:
        uncommented = "\n".join(strip_comment(line) for line in (root / dependabot).read_text(encoding="utf-8").splitlines())
        if not DEPENDABOT_ACTIONS.search(uncommented):
            yield "BL-10", dependabot, "does not update github-actions"
    elif not renovate:
        yield "BL-10", ".github/dependabot.yml", "no dependency update configuration"
    editorconfig = root / ".editorconfig"
    if not editorconfig.is_file():
        yield "BL-11", ".editorconfig", "missing"
    else:
        text = editorconfig.read_text(encoding="utf-8")
        for key in ("root", "end_of_line", "insert_final_newline"):
            if not re.search(rf"^\s*{key}\s*=", text, re.MULTILINE):
                yield "BL-11", ".editorconfig", f"does not set {key}"


def package_spec(command, args):
    """The package a runner fetches, or None when the arguments name no package."""
    args = [a for a in args if isinstance(a, str)]
    if "--from" in args and args.index("--from") + 1 < len(args):
        return args[args.index("--from") + 1]
    if command == "pipx" and args[:1] == ["run"]:
        args = args[1:]
    for index, arg in enumerate(args):
        if arg in ("-p", "--package") and index + 1 < len(args):
            return args[index + 1]
        if not arg.startswith("-"):
            return arg
    return None


def check_mcp_pins(root, files):
    """BL-46: MCP servers launched from a package registry or container name an exact version."""
    for name in files:
        if not MCP_CONFIGS.search(name):
            continue
        try:
            data = json.loads((root / name).read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            yield "BL-46", name, f"not valid JSON ({error.__class__.__name__}), so its servers cannot be checked"
            continue
        servers = (data.get("mcpServers") or data.get("servers") or {}) if isinstance(data, dict) else {}
        for server, spec in sorted(servers.items()) if isinstance(servers, dict) else ():
            if not isinstance(spec, dict) or not isinstance(spec.get("command"), str):
                continue
            command = Path(spec["command"]).name
            args = spec.get("args") or []
            if command in PACKAGE_RUNNERS:
                package = package_spec(command, args)
                pinned = NPM_PINNED if command in ("npx", "bunx", "pnpx") else PY_PINNED
                if package and not pinned.match(package):
                    yield "BL-46", name, f"server {server!r} runs {package} through {command} without an exact version"
            elif command in ("docker", "podman"):
                images = [a for a in args if isinstance(a, str) and not a.startswith("-") and ("/" in a or ":" in a)]
                if images and "@sha256:" not in images[-1]:
                    yield "BL-46", name, f"server {server!r} runs container {images[-1]} without a digest"


def check_hidden_characters(root, files):
    """BL-47: agent instructions contain no invisible or bidirectional control characters."""
    for name in files:
        if not AGENT_FILES.search(name) or (root / name).stat().st_size > MAX_SCAN_BYTES:
            continue
        try:
            text = (root / name).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        yield from hidden_characters(name, text, "agent instructions")


def hidden_characters(name, text, where):
    for number, line in enumerate(text.splitlines(), 1):
        found = HIDDEN_CHARS.findall(line[1:] if number == 1 and line.startswith("\ufeff") else line)
        if found:
            codes = ", ".join(sorted({f"U+{ord(c):04X}" for c in found}))
            yield "BL-47", f"{name}:{number}", f"hidden or bidirectional characters ({codes}) in {where}"


def frontmatter(text):
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    fields = {}
    for line in text[3:end].splitlines():
        key, sep, value = line.partition(":")
        if sep and key and not key.startswith((" ", "\t")):
            fields[key.strip()] = value.strip().strip("'\"")
    return fields


def check_skills(root, files):
    """BL-48: validate skill metadata, package references and duplicate copies."""
    skills = {}
    for name in files:
        plugin_root = PLUGIN_SKILL_ROOT.match(name)
        root_dir = plugin_root.group(0) if plugin_root else next((r for r in SKILL_ROOTS if name.startswith(r)), None)
        if not root_dir or not name.endswith("/SKILL.md"):
            continue
        folder = name[len(root_dir):-len("/SKILL.md")]
        if "/" in folder:
            continue
        skills.setdefault(folder, []).append(root_dir)
        fields = frontmatter((root / name).read_text(encoding="utf-8", errors="replace"))
        if fields is None:
            yield "BL-48", name, "no front matter with name and description"
            continue
        skill, description = fields.get("name", ""), fields.get("description", "")
        if not SKILL_NAME.match(skill) or len(skill) > 64:
            yield "BL-48", name, "name must be 1-64 lowercase letters, digits and single hyphens"
        elif skill != folder:
            yield "BL-48", name, f"name {skill!r} does not match its folder {folder!r}"
        if not description:
            yield "BL-48", name, "missing description"
        elif len(description) > 1024:  # a folded (>) or literal (|) block is not measured
            yield "BL-48", name, f"description is {len(description)} characters; keep it to 1024"
    for folder, roots in sorted(skills.items()):
        for other in roots[1:]:
            if PLUGIN_SKILL_ROOT.match(roots[0]) and PLUGIN_SKILL_ROOT.match(other):
                continue  # plugins are namespaced, so two plugins may ship different skills with one name
            first = sorted(f[len(roots[0] + folder):] for f in files if f.startswith(f"{roots[0]}{folder}/"))
            second = sorted(f[len(other + folder):] for f in files if f.startswith(f"{other}{folder}/"))
            same = first == second and all(
                (root / f"{roots[0]}{folder}{f}").read_bytes() == (root / f"{other}{folder}{f}").read_bytes() for f in first)
            if not same:
                yield "BL-48", f"{other}{folder}", f"differs from {roots[0]}{folder}; keep one copy and link the other"
    yield from check_packages(root, files)
    yield from check_plugin_skill_aliases(root, files)


def check_packages(root, files):
    """BL-47 and BL-48 for distributed plugins/*/skills packages: what Git ships is self-contained.

    Project skills (.claude/skills and the like) stay in their repository, so they may link into it.
    """
    for name in listed_paths(root):
        if PLUGIN_SKILL_PATH.match(name) and (root / name).is_symlink() \
                and ("/skills" in name or (root / name / "skills").is_dir()):
            yield "BL-48", name, "symlinks are not allowed in a distributed skill package"
    packages = {}
    for name in files:
        match = PLUGIN_SKILL_PACKAGE.match(name)
        if match and not (root / name).is_symlink():
            packages.setdefault(match.group(0), set()).add(name)
    for package, members in sorted(packages.items()):
        shipped = members | {parent.as_posix() for name in members for parent in Path(name).parents}
        for name in sorted(members):
            with open(root / name, "rb") as handle:
                data = handle.read(MAX_SCAN_BYTES)
            if b"\0" in data:
                continue  # binary asset
            text = data.decode("utf-8", errors="replace")
            if not AGENT_FILES.search(name):  # check_hidden_characters reports those
                yield from hidden_characters(name, text, "skill package resource")
            if not name.lower().endswith((".md", ".txt")):
                continue
            for number, target in local_links.all_link_targets(text):
                problem = package_link_problem(root, package, shipped, name, target)
                if problem:
                    yield "BL-48", f"{name}:{number}", f"{problem}: {target}"


def package_link_problem(root, package, shipped, name, target):
    """Why a link in a package file would not work from an installed package, or None."""
    parsed = urlsplit(target)
    if parsed.scheme == "file" or len(parsed.scheme) == 1:  # one letter is a Windows drive
        return "absolute path reference"
    if parsed.scheme or parsed.netloc:
        return None
    linked = name
    if parsed.path:
        linked = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(parsed.path)))
        if linked != package and not linked.startswith(package + "/"):
            return "relative reference escapes skill package"
        if linked not in shipped:  # exact case, and not ignored by Git
            return "missing in-package reference"
    if parsed.fragment and linked.lower().endswith(".md") \
            and unquote(parsed.fragment) not in local_links.anchors(root / linked):
        return "missing anchor"
    return None


def check_plugin_skill_aliases(root, files):
    settings_path = ".claude/settings.json"
    if settings_path not in files:
        return
    try:
        settings = json.loads(read_text(root / settings_path))
    except ValueError:
        yield "BL-48", settings_path, "not valid JSON; cannot check enabled plugin skill aliases"
        return
    if not isinstance(settings, dict):
        yield "BL-48", settings_path, "not a JSON object; cannot check enabled plugin skill aliases"
        return
    enabled = settings.get("enabledPlugins", {})
    if not isinstance(enabled, dict):
        yield "BL-48", settings_path, "enabledPlugins must be an object"
        return
    active = {name for name, value in enabled.items() if value}
    if not active or MARKETPLACE not in files:
        return
    try:
        marketplace = json.loads(read_text(root / MARKETPLACE))
    except ValueError:
        return  # check_marketplace reports the malformed marketplace
    if not isinstance(marketplace, dict) or not isinstance(marketplace.get("name"), str):
        return
    plugins = marketplace.get("plugins", [])
    if not isinstance(plugins, list):
        return

    native = set()
    prefix = ".claude/skills/"
    for path in files:
        if not path.startswith(prefix):
            continue
        relative = path[len(prefix):]
        if relative.endswith("/SKILL.md") and relative.count("/") == 1:
            native.add(relative[:-len("/SKILL.md")])
    aliases = root / prefix.rstrip("/")
    if aliases.is_dir():
        for alias in aliases.iterdir():
            if not alias.is_symlink():
                continue
            try:
                target = alias.resolve(strict=True)
                target.relative_to(root.resolve())
            except (OSError, ValueError):
                yield "BL-48", alias.relative_to(root).as_posix(), \
                    "Claude skill aliases must resolve inside the repository"
                continue
            if target.is_dir() and (target / "SKILL.md").is_file():
                native.add(alias.name)
    if not native:
        return

    for plugin in plugins:
        if not isinstance(plugin, dict) or not isinstance(plugin.get("name"), str):
            continue
        plugin_id = f"{plugin['name']}@{marketplace['name']}"
        source = plugin.get("source")
        if plugin_id not in active or not isinstance(source, str):
            continue
        source = source.removeprefix("./").rstrip("/")
        if not source or source.startswith("/") or "\\" in source or ".." in source.split("/"):
            continue
        skill_prefix = f"{source}/skills/"
        packaged = {
            path[len(skill_prefix):-len("/SKILL.md")]
            for path in files
            if path.startswith(skill_prefix) and path.endswith("/SKILL.md")
            and "/" not in path[len(skill_prefix):-len("/SKILL.md")]
        }
        for name in sorted(native & packaged):
            yield "BL-48", settings_path, \
                f"{name!r} is exposed by both {plugin_id} and .claude/skills; choose one loading mechanism"


def check_marketplace(root, files):
    """BL-48: each plugin a local Claude Code marketplace lists has a manifest with the same name and a version."""
    if MARKETPLACE not in files:
        return
    try:
        plugins = json.loads(read_text(root / MARKETPLACE)).get("plugins", [])
    except (ValueError, AttributeError):
        yield "BL-48", MARKETPLACE, "not a JSON object with a plugins list"
        return
    if not isinstance(plugins, list):
        yield "BL-48", MARKETPLACE, "plugins must be a list"
        return
    for plugin in plugins:
        if not isinstance(plugin, dict):
            yield "BL-48", MARKETPLACE, "plugin entries must be objects"
            continue
        name, source = plugin.get("name", ""), plugin.get("source")
        if not isinstance(source, str):
            continue  # a git, GitHub or URL source is fetched, not checked here
        manifest = f"{source.removeprefix('./').rstrip('/')}/.claude-plugin/plugin.json"
        if manifest not in files:
            yield "BL-48", MARKETPLACE, f"plugin {name!r} has no {manifest}"
            continue
        try:
            fields = json.loads(read_text(root / manifest))
        except ValueError:
            yield "BL-48", manifest, "not valid JSON"
            continue
        if fields.get("name") != name:
            yield "BL-48", manifest, f"name {fields.get('name')!r} does not match the marketplace entry {name!r}"
        if not fields.get("version"):
            yield "BL-48", manifest, "no version; without one, users never see an update"


def check_iac(root, files):
    """BL-35: no state or plan files in the repository, and Git module sources pinned with ?ref=."""
    for name in files:
        if IAC_STATE.search(name):
            yield "BL-35", name, "Terraform state or plan file; remove it, it can hold secrets"
        elif name.endswith((".tf", ".hcl")):
            lines = (root / name).read_text(encoding="utf-8", errors="replace").splitlines()
            for number, line in enumerate(lines, 1):
                match = IAC_SOURCE.match(line)
                if match and GIT_SOURCE.search(match.group(1)) and not PINNED_REF.search(match.group(1)):
                    yield "BL-35", f"{name}:{number}", f"Git source not pinned to a tag or commit: {match.group(1)}"


def check_data_files(root, files):
    """BL-17: no captures, recordings, database dumps, compiled output or very large files."""
    for name in files:
        if DATA_DUMPS.search(name):
            yield "BL-17", name, "capture, dump or build output; remove it from Git and publish builds as release assets"
        elif (root / name).stat().st_size > MAX_FILE_BYTES:
            yield "BL-17", name, f"larger than {MAX_FILE_BYTES // (1024 * 1024)} MB; keep large files out of Git"


def check_alt_text(root, files):
    """BL-18: Markdown images and HTML <img> tags in Markdown have alternative text."""
    for name in files:
        if not name.endswith(".md"):
            continue
        fence = None
        for number, line in enumerate(read_text(root / name).splitlines(), 1):
            marker, fence = next_fence(line, fence)
            if marker or fence:
                continue
            line = re.sub(r"`[^`]*`", "", line)
            if any(not alt.strip() for alt in MARKDOWN_IMAGE.findall(line)):
                yield "BL-18", f"{name}:{number}", "image has no alt text"
            if any(not HTML_ALT.search(tag) for tag in HTML_IMG.findall(line)):
                yield "BL-18", f"{name}:{number}", "<img> has no alt attribute"


def dockerfile_lines(text):
    """Instructions with continuation lines joined and comments dropped."""
    joined, current = [], ""
    for line in text.splitlines():
        stripped = line.strip()
        if not current and (not stripped or stripped.startswith("#")):
            continue
        if stripped.endswith("\\"):
            current += stripped[:-1] + " "
            continue
        joined.append(current + stripped)
        current = ""
    if current:
        joined.append(current)
    return joined


def check_containers(root, files):
    """BL-27: base images name a tag other than latest (or a digest), and the final stage is not root."""
    for name in files:
        if not DOCKERFILE.search(name) or name.endswith((".md", ".txt", ".dockerignore")):
            continue
        stages, stage_users, current, user = set(), {}, None, None
        for line in dockerfile_lines(read_text(root / name)):
            source = FROM_LINE.match(line)
            if source:
                image, alias = source.group(1), source.group(2)
                if current:
                    stage_users[current] = user
                # A stage built FROM an earlier stage inherits that stage's USER.
                user = stage_users.get(image.lower()) if image.lower() in stages else None
                current = alias.lower() if alias else None
                if alias:
                    stages.add(alias.lower())
                if image.lower() in stages or image == "scratch" or "$" in image:
                    continue
                if "@sha256:" in image:
                    continue
                tag = image.rsplit("/", 1)[-1].partition(":")[2]
                if not tag or tag == "latest":
                    yield "BL-27", name, f"base image {image} has no version tag; pin a tag and digest"
                continue
            run_as = USER_LINE.match(line)
            if run_as:
                user = run_as.group(1)
        if user is None or user.lower() in ROOT_USERS:
            yield "BL-27", name, "final stage runs as root; add a USER instruction for a non-root user"


def markdown_lines(text):
    """Lines outside fenced code blocks and HTML comments, with their line numbers."""
    fence, in_comment = None, False
    for number, line in enumerate(text.splitlines(), 1):
        marker, fence = next_fence(line, fence)
        if marker or fence:
            continue
        if in_comment:
            if "-->" in line:
                in_comment = False
            continue
        if "<!--" in line and "-->" not in line.split("<!--", 1)[1]:
            in_comment = True
            continue
        yield number, line


def check_readme(root, files):
    """BL-19 and BL-59: the README states its lifecycle near the top and has the required sections."""
    name = first_existing(root, "README.md")
    if not name:
        return
    lines = list(markdown_lines(read_text(root / name)))
    top = [line for number, line in lines if number <= README_TOP_LINES]
    if not any(LIFECYCLE.search(line) for line in top):
        yield "BL-19", name, (f"no '**Status:** Active|Maintained|Frozen|Archived' line in the first "
                              f"{README_TOP_LINES} lines")
    headings = [(len(m.group(1)), m.group(2)) for _, line in lines if (m := MD_HEADING.match(line))]
    if not any(level == 1 for level, _ in headings) and not any(HTML_H1.search(line) for _, line in lines):
        yield "BL-59", name, "no title (a level-1 heading or <h1>)"
    sections = [text for level, text in headings if level in (2, 3)]
    for label, pattern in README_SECTIONS.items():
        if not any(pattern.search(text) for text in sections):
            yield "BL-59", name, f"no {label}"
    total = len(read_text(root / name).splitlines())
    if total > README_TOC_THRESHOLD:
        first_section = next((n for n, line in lines if (m := MD_HEADING.match(line)) and len(m.group(1)) == 2), None)
        before = [line for n, line in lines if first_section is None or n < first_section]
        has_toc = any(TOC_HEADING.search(text) for _, text in headings) or \
            sum(len(IN_PAGE_LINK.findall(line)) for line in before) >= 3
        if not has_toc:
            yield "BL-59", name, (f"{total} lines but no table of contents (a Contents heading or three "
                                  "in-page links before the first section)")


def check_structure(root, files):
    """BL-60: each document has one source format, not X.md beside X.rst, X.txt or X.adoc."""
    seen = {}
    for name in files:
        stem, dot, ext = name.rpartition(".")
        if dot and f".{ext.lower()}" in DOC_FORMATS:
            seen.setdefault(stem.lower(), []).append(name)
    for stem, names in sorted(seen.items()):
        if len(names) > 1:
            yield "BL-60", ", ".join(sorted(names)), "the same document in more than one format; keep one source"


CHECKS = (check_documents, check_gitignore, check_secrets, check_workflows, check_workflow_conventions, check_lessons, check_config,
          check_mcp_pins, check_hidden_characters, check_skills, check_marketplace, check_iac,
          check_data_files, check_alt_text, check_containers, check_readme, check_structure)


def control_statuses(controls_file=CONTROLS_FILE):
    """Return {BL-NN: status} from controls.toml without needing tomllib, or None if unreadable."""
    try:
        text = Path(controls_file).read_text(encoding="utf-8")
    except OSError:
        return None
    statuses = {}
    for block in text.split("[[control]]")[1:]:
        found = re.search(r'^id\s*=\s*"(BL-\d{2})"', block, re.M)
        if found:
            status = re.search(r'^status\s*=\s*"([^"]*)"', block, re.M)
            statuses[found.group(1)] = status.group(1).lower() if status else ""
    return statuses


def id_problem(control, statuses):
    """Why an exception's control ID can't be excused, or None."""
    if not re.fullmatch(r"BL-\d{2}", str(control)):
        return f"{control!r} is not a control ID of the form BL-NN"
    if statuses is None:
        return None
    if control not in statuses:
        return f"{control} is not a control in this baseline"
    if statuses[control] == "retired":
        return f"{control} is retired; remove the exception"
    return None


def as_date(value):
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    try:
        return datetime.date.fromisoformat(str(value))
    except ValueError:
        return None


def load_toml_exceptions(root, name, statuses, today):
    exceptions, errors = {}, []
    if tomllib is None:
        return exceptions, [("BL-00", name, "the TOML exceptions file needs Python 3.11 or later")]
    try:
        data = tomllib.loads((root / name).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        return exceptions, [("BL-00", name, f"cannot read the exceptions file: {error}")]
    for number, record in enumerate(data.get("exception", []), 1):
        where = f"{name}:exception {number}"
        if not isinstance(record, dict):
            errors.append(("BL-00", where, "each exception is a [[exception]] table"))
            continue
        missing = [f for f in EXCEPTION_FIELDS if not str(record.get(f, "")).strip()]
        control = record.get("id", "")
        problem = (f"missing {', '.join(missing)}" if missing else id_problem(control, statuses))
        expires = as_date(record.get("expires")) if not problem else None
        if not problem and not PULL_REQUEST_URL.match(str(record["approved_in"])):
            problem = "approved_in must be the URL of the pull request that added the exception"
        elif not problem and expires is None:
            problem = "expires must be a date such as 2027-06-30"
        elif not problem and expires < today:
            problem = f"{control} expired on {expires.isoformat()}; renew it in a new pull request or fix the finding"
        compensating = record.get("compensating_controls", [])
        review = as_date(record["review"]) if "review" in record else None
        if not problem and (not isinstance(compensating, list)
                            or not all(isinstance(c, str) and c.strip() for c in compensating)):
            problem = "compensating_controls must be a list of non-empty strings"
        elif not problem and "review" in record and (review is None or review > expires):
            problem = "review must be a date on or before expires"
        if problem:
            errors.append(("BL-00", where, f"{problem}; this exception excuses nothing"))
            continue
        exceptions[control] = {"id": control, "reason": str(record["reason"]).strip(),
                               "owner": str(record["owner"]).strip(), "approved_in": record["approved_in"],
                               "expires": expires.isoformat(), "source": name,
                               "compensating_controls": [c.strip() for c in compensating],
                               "review": review.isoformat() if review else None}
    return exceptions, errors


def load_legacy_exceptions(root, name, statuses, today):
    exceptions, errors = {}, []
    if today >= LEGACY_FAILS_FROM:
        for number, line in enumerate((root / name).read_text(encoding="utf-8").splitlines(), 1):
            if line.strip() and not line.strip().startswith("#"):
                errors.append(("BL-00", f"{name}:{number}", f"legacy exception lines stopped counting on "
                               f"{LEGACY_FAILS_FROM.isoformat()}; move it to {EXCEPTIONS_TOML} with an owner, "
                               "approval and expiry. This exception excuses nothing"))
        return exceptions, errors
    for number, line in enumerate((root / name).read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        where = f"{name}:{number}"
        match = EXCEPTION_LINE.match(line)
        if not match or not match.group(2).strip():
            errors.append(("BL-00", where, "exception needs the form 'BL-NN: reason'"))
            continue
        problem = id_problem(match.group(1), statuses)
        if problem:
            errors.append(("BL-00", where, f"{problem}; this exception excuses nothing"))
            continue
        exceptions[match.group(1)] = {"id": match.group(1), "reason": match.group(2).strip(), "owner": None,
                                      "approved_in": None, "expires": None, "source": name,
                                      "compensating_controls": [], "review": None}
        errors.append((LEGACY_EXCEPTION, where, f"legacy exception without owner, approval or expiry; "
                       f"move it to {EXCEPTIONS_TOML} before {LEGACY_FAILS_FROM.isoformat()}, "
                       "when legacy lines stop counting"))
    return exceptions, errors


def load_exceptions(root, exceptions_file=EXCEPTIONS_FILE, today=None, controls_file=CONTROLS_FILE):
    """Return ({BL-NN: record}, findings). Only valid, unexpired exceptions are returned."""
    today = today or datetime.date.today()
    statuses = control_statuses(controls_file)
    exceptions, errors = {}, []
    names = [exceptions_file] if str(exceptions_file).endswith(".toml") else [EXCEPTIONS_TOML, exceptions_file]
    for name in names:
        if not (root / name).is_file():
            continue
        if name.endswith(".toml"):
            found, problems = load_toml_exceptions(root, name, statuses, today)
        else:
            found, problems = load_legacy_exceptions(root, name, statuses, today)
        for control, record in found.items():
            exceptions.setdefault(control, record)
        errors.extend(problems)
    return exceptions, errors


def findings(root, exceptions_file=EXCEPTIONS_FILE, today=None):
    """Return (results, exceptions). A check that cannot read its input adds a BLOCKED result."""
    files = repo_files(root)
    exceptions, results = load_exceptions(root, exceptions_file, today)
    for check in CHECKS:
        try:
            found = list(check(root, files))
        except (OSError, UnicodeDecodeError, ValueError) as error:
            results.append((BLOCKED, check.__name__, f"could not run, so its controls are not passed: "
                            f"{error.__class__.__name__}: {error}"))
            continue
        results.extend(f for f in found if f[0] not in exceptions)
    return results, exceptions


def repository_root(start):
    top = git(start, "rev-parse", "--show-toplevel").stdout.strip()
    return Path(top) if top else start.resolve()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a repository against the automated baseline items.")
    parser.add_argument("path", nargs="?", default=".", help="any directory inside the repository")
    parser.add_argument("--exceptions", default=EXCEPTIONS_FILE,
                        help=f"legacy text or TOML exceptions file, relative to the root ({EXCEPTIONS_TOML} is always read)")
    args = parser.parse_args(argv)
    root = repository_root(Path(args.path))
    results, exceptions = findings(root, args.exceptions)
    blocking = [r for r in results if r[0] not in REPORT_ONLY]
    for rule, where, message in results:
        note = " (report only)" if rule in REPORT_ONLY else ""
        print(f"{rule} {where}: {message}{note}")
    if exceptions:
        print(f"Documented exceptions: {', '.join(sorted(exceptions))}")
    if blocking:
        print(f"{len(blocking)} baseline finding(s); see {BASELINE_URL}")
        return 1
    if results:
        print(f"{len(results)} report-only finding(s); no blocking findings. See {BASELINE_URL}")
        return 0
    print("Automated baseline checks passed (Review and Setting items still need a person)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
