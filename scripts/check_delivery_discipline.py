"""Audit the shared instruction block and local client entry points; no runtime claims."""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = "<!-- delivery-discipline:1:start -->"
END = "<!-- delivery-discipline:1:end -->"


def read(root, relative):
    path = root
    for part in Path(relative).parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"{relative}: symbolic link is not a reviewed local file")
    if not path.is_file():
        raise ValueError(f"{relative}: missing instruction file")
    return path.read_text(encoding="utf-8")


def block(text):
    lines = text.splitlines()
    if lines.count(START) != 1 or lines.count(END) != 1:
        raise ValueError("AGENTS.md: expected exactly one discipline block")
    visible = list(plain_lines(text))
    if visible.count(START) != 1 or visible.count(END) != 1:
        raise ValueError("AGENTS.md: discipline markers must be outside examples and comments")
    start, end = lines.index(START), lines.index(END)
    if end <= start + 1:
        raise ValueError("AGENTS.md: empty or reversed discipline block")
    return lines[start + 1:end]


def plain_lines(text):
    """Ignore ordinary comments and fenced examples; this is not a client parser."""
    fence = None
    comment = False
    for line in text.splitlines():
        if not comment:
            match = re.match(r" {0,3}(`{3,}|~{3,})(.*)$", line)
            if match:
                marker, rest = match.groups()
                if fence is None:
                    fence = marker
                    continue
                if marker[0] == fence[0] and len(marker) >= len(fence) and not rest.strip():
                    fence = None
                    continue
            if fence is not None:
                continue
            if line in (START, END):
                yield line
                continue
        remaining = line
        visible = ""
        while remaining:
            if comment:
                _, close, remaining = remaining.partition("-->")
                if not close:
                    break
                comment = False
            else:
                before, opening, remaining = remaining.partition("<!--")
                visible += before
                if not opening:
                    break
                comment = True
        yield visible


def check(root, expected):
    problems = []
    try:
        if block(read(root, "AGENTS.md")) != expected:
            problems.append("AGENTS.md: discipline block differs from selected standard")
    except (OSError, UnicodeError, ValueError) as exc:
        problems.append(str(exc))
    for file in ("CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"):
        try:
            lines = [line.strip() for line in plain_lines(read(root, file))]
            if file == ".github/copilot-instructions.md":
                present = any(line.startswith("Read and follow") and "`AGENTS.md`" in line for line in lines)
            else:
                present = any(line in ("@AGENTS.md", "@./AGENTS.md") for line in lines)
            if not present:
                problems.append(f"{file}: missing explicit local AGENTS.md entry point")
        except (OSError, UnicodeError, ValueError) as exc:
            problems.append(str(exc))
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, help="audit an explicitly selected consumer checkout")
    args = parser.parse_args(argv)
    try:
        expected = block(read(ROOT, "AGENTS.md"))
        roots = [args.repo] if args.repo is not None else [ROOT, ROOT / "templates/repo"]
        problems = [f"{root}: {problem}" for root in roots for problem in check(root, expected)]
    except (OSError, UnicodeError, ValueError) as exc:
        problems = [str(exc)]
    for problem in problems:
        print(f"FAIL: {problem}")
    print("Instruction file audit: " + ("FAIL" if problems else "PASS"))
    print("Runtime discovery and behavioural compliance: NOT RUN")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
