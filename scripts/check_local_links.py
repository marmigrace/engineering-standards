"""Check local targets of inline Markdown links."""

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit


LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))")
INLINE_CODE = re.compile(r"(`+).*?\1")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


def missing_links(file: Path):
    fence = None
    for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
        match = FENCE.match(line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        if fence is not None or line.startswith(("    ", "\t")):
            continue
        line = INLINE_CODE.sub("", line)
        for match in LINK.finditer(line):
            target = match.group(1) or match.group(2)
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
    errors = 0
    for path in paths:
        file = root / path
        if file.suffix.lower() != ".md" or not file.is_file():
            continue
        for line, target in missing_links(file):
            print(f"{path}:{line}: missing {target}")
            errors += 1
    if errors:
        print(f"{errors} missing local link(s)")
        return 1
    print("Local Markdown link targets found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
