"""Check local targets of inline Markdown links, including the outer link of an image link.

Not checked: reference-style definitions and HTML href attributes.

Links to this repository's own files on GitHub (blob or tree URLs on the
default branch, for example from the docs site to scripts/ or templates/) are
checked against the working tree too. The repository is read from the
`origin` remote.
"""

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit


LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))")
# The outer link of an image link: [![alt](img.png)](target.md)
OUTER_LINK = re.compile(r"\)\]\(\s*(?:<([^>\n]+)>|([^\s)]+))")
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d{1,9}[.)])\s")
INLINE_CODE = re.compile(r"(`+).*?\1")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


SELF_REMOTE = re.compile(r"github\.com[/:]([^/\s]+)/([^/\s]+?)(?:\.git)?/?$")


def self_url_pattern(remote_url):
    """Return a pattern for blob/tree URLs of the repository at remote_url, or None."""
    match = SELF_REMOTE.search(remote_url.strip())
    if not match:
        return None
    owner, name = (re.escape(part) for part in match.groups())
    return re.compile(rf"^https://github\.com/{owner}/{name}/(?:blob|tree)/(?:main|master|HEAD)/([^#?]+)", re.IGNORECASE)


def missing_links(file: Path, root: Path = None, self_url=None):
    fence = None
    in_list = False
    for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
        match = FENCE.match(line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        # Indented lines are code, except as continuations of a list item.
        if LIST_ITEM.match(line):
            in_list = True
        elif line.strip() and not line.startswith((" ", "\t")):
            in_list = False
        elif line.startswith(("    ", "\t")) and line.strip() and not in_list:
            continue
        line = INLINE_CODE.sub("", line)
        for match in [*LINK.finditer(line), *OUTER_LINK.finditer(line)]:
            target = match.group(1) or match.group(2)
            own = self_url.match(target) if self_url and root else None
            if own:
                if not (root / unquote(own.group(1))).exists():
                    yield number, target
                continue
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith("/"):
                continue
            if not (file.parent / unquote(parsed.path)).exists():
                yield number, target


def main():
    root = Path(subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"], text=True
    ).strip())
    output = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    )
    paths = sorted({Path(p.decode("utf-8")) for p in output.split(b"\0") if p})
    remote = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, text=True)
    self_url = self_url_pattern(remote.stdout) if remote.returncode == 0 else None
    errors = 0
    for path in paths:
        file = root / path
        if file.suffix.lower() != ".md" or not file.is_file():
            continue
        for line, target in missing_links(file, root, self_url):
            print(f"{path}:{line}: missing {target}")
            errors += 1
    if errors:
        print(f"{errors} missing local link(s)")
        return 1
    print("Local Markdown link targets found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
