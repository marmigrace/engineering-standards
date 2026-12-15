"""Check local targets of inline Markdown links, including the outer link of an image link.

A `#fragment` on a link to a Markdown file, or on an in-page link, must match a
heading in that file (GitHub-style slug, with -1, -2 for repeats), an explicit
`{#id}` attribute or an HTML `id` or `name` attribute.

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
QUOTE = re.compile(r"^(?:\s{0,3}>\s?)+")

# Used by all_link_targets, for skill packages: every link form, including ones wrapped over lines.
TARGET = r"(?:<([^>\n]+)>|((?:[^\s()]|\([^\s()]*\))+))"
ANY_LINK = (
    re.compile(r"(?<!\\)\]\(\s*" + TARGET),  # inline, image and outer link of an image link
    re.compile(r"^[ \t]{0,3}\[(?!\^)[^\]\n]+\]:[ \t]*\n?[ \t]*(?:<([^>\n]+)>|(\S+))", re.MULTILINE),  # definition
    re.compile(r"<(?:a|img|source)\b[^<>]*?\s(?:href|src|srcset)\s*=\s*[\"']()([^\"'\s]+)", re.IGNORECASE),
)
# A code span or HTML comment; neither crosses a blank line or holds a link.
NOT_PROSE = re.compile(r"(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)\1(?!`)|<!--.*?-->", re.DOTALL)


HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")
ATTR_ID = re.compile(r"\{[^}]*#([\w-]+)[^}]*\}")
HTML_ID = re.compile(r"<[a-zA-Z][^>]*\s(?:id|name)=[\"']([^\"']+)[\"']")


def slug(text):
    """GitHub-style heading slug: lower case, punctuation dropped, spaces to hyphens."""
    text = ATTR_ID.sub("", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "").strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


_ANCHORS = {}


def anchors(file: Path):
    """Every fragment that a link may use for file."""
    key = file.resolve()
    if key in _ANCHORS:
        return _ANCHORS[key]
    found, seen, fence = set(), {}, None
    for line in file.read_text(encoding="utf-8", errors="replace").splitlines():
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
        found.update(HTML_ID.findall(line))
        heading = HEADING.match(line)
        if heading:
            found.update(ATTR_ID.findall(heading.group(1)))
            base = slug(heading.group(1))
            count = seen.get(base, 0)
            seen[base] = count + 1
            found.add(base if count == 0 else f"{base}-{count}")
    _ANCHORS[key] = found
    return found


SELF_REMOTE = re.compile(r"github\.com[/:]([^/\s]+)/([^/\s]+?)(?:\.git)?/?$")


def self_url_pattern(remote_url):
    """Return a pattern for blob/tree URLs of the repository at remote_url, or None."""
    match = SELF_REMOTE.search(remote_url.strip())
    if not match:
        return None
    owner, name = (re.escape(part) for part in match.groups())
    return re.compile(rf"^https://github\.com/{owner}/{name}/(?:blob|tree)/(?:main|master|HEAD)/([^#?]+)", re.IGNORECASE)


def prose_lines(text):
    """(number, line) for each line outside fenced and indented code blocks."""
    fence = None
    in_list = False
    for number, line in enumerate(text.splitlines(), 1):
        match = FENCE.match(QUOTE.sub("", line))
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
        yield number, line


def all_link_targets(text):
    """(line number, target) of every Markdown or HTML link outside code and comments."""
    kept = [""] * len(text.splitlines())
    for number, line in prose_lines(text):
        kept[number - 1] = line
    body = NOT_PROSE.sub(lambda match: "\n" * match.group().count("\n"), "\n".join(kept))
    body = re.sub(r"\\\[([^\[\]\n]*)\]", r"\1", body)  # \[not a link](x)
    for pattern in ANY_LINK:
        for match in pattern.finditer(body):
            group = 1 if match.group(1) else 2
            yield body.count("\n", 0, match.start(group)) + 1, match.group(group)


def missing_links(file: Path, root: Path = None, self_url=None):
    for number, line in prose_lines(file.read_text(encoding="utf-8")):
        line = INLINE_CODE.sub("", line)
        for match in [*LINK.finditer(line), *OUTER_LINK.finditer(line)]:
            target = match.group(1) or match.group(2)
            own = self_url.match(target) if self_url and root else None
            if own:
                if not (root / unquote(own.group(1))).exists():
                    yield number, target
                continue
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or parsed.path.startswith("/"):
                continue
            if not parsed.path:
                if parsed.fragment and unquote(parsed.fragment) not in anchors(file):
                    yield number, target
                continue
            linked = file.parent / unquote(parsed.path)
            if not linked.exists():
                yield number, target
            elif parsed.fragment and linked.suffix.lower() == ".md" and linked.is_file() \
                    and unquote(parsed.fragment) not in anchors(linked):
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
