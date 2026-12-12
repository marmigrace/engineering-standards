"""Check diagram sources and exports.

    python3 scripts/check_diagrams.py [ROOT]

- No new Mermaid: a Markdown file may hold a ```mermaid block only if it carries the
  marker <!-- mermaid-allowed: reason -->. New diagrams are Excalidraw or draw.io.
- Excalidraw: every .excalidraw file is a scene; every name-light/-dark.excalidraw.svg
  has its partner and its name.excalidraw source beside it, and embeds the scene.
- draw.io: every .drawio file is XML, and every page (<diagram>) in it holds an
  uncompressed <mxGraphModel>, so the diff shows what changed. Findings name the
  file and the line of the page.

This is a local check that each repository runs from its own check command; it is
not a baseline control.

See docs/architecture/diagrams-and-drawings.md.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SKIP = {".git", "node_modules", ".venv", "venv", "site", "__pycache__"}
FENCE = re.compile(r"^[ \t]{0,3}(```|~~~)[ \t]*mermaid\b", re.M)
MARKER = "<!-- mermaid-allowed"
DIAGRAM = re.compile(r"<diagram\b[^>]*?(?:/>|>(.*?)</diagram>)", re.S)
EXPORT = re.compile(r"^(?P<base>.+)-(?P<mode>light|dark)\.excalidraw\.svg$")


def files(root: Path, pattern: str):
    for path in sorted(root.rglob(pattern)):
        if not SKIP.intersection(path.relative_to(root).parts):
            yield path


def problems(root: Path) -> list[str]:
    found = []
    for md in files(root, "*.md"):
        text = md.read_text(encoding="utf-8", errors="replace")
        if MARKER in text:
            continue
        for m in FENCE.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            found.append(f"{md.relative_to(root)}:{line}: Mermaid block; draw it in Excalidraw or draw.io "
                         f"(docs/architecture/excalidraw.md#convert-from-mermaid)")
    for scene in files(root, "*.excalidraw"):
        try:
            data = json.loads(scene.read_text(encoding="utf-8"))
            ok = data.get("type") == "excalidraw" and isinstance(data.get("elements"), list)
        except (ValueError, UnicodeDecodeError):
            ok = False
        if not ok:
            found.append(f"{scene.relative_to(root)}: not an Excalidraw scene (type \"excalidraw\" with elements)")
    for svg in files(root, "*.excalidraw.svg"):
        rel = svg.relative_to(root)
        m = EXPORT.match(svg.name)
        if m:
            other = "dark" if m["mode"] == "light" else "light"
            if not svg.with_name(f"{m['base']}-{other}.excalidraw.svg").is_file():
                found.append(f"{rel}: missing its {other} partner {m['base']}-{other}.excalidraw.svg")
            if not svg.with_name(f"{m['base']}.excalidraw").is_file():
                found.append(f"{rel}: missing its source {m['base']}.excalidraw")
        if "payload-start" not in svg.read_text(encoding="utf-8", errors="replace"):
            found.append(f"{rel}: the scene is not embedded; export with Embed scene on")
    for drawio in files(root, "*.drawio"):
        found.extend(drawio_problems(drawio.relative_to(root), drawio.read_text(encoding="utf-8", errors="replace")))
    return found


def drawio_problems(rel, text: str) -> list[str]:
    """Each compressed page of a draw.io file, by the line its <diagram> starts on."""
    if "<mxfile" not in text and "<mxGraphModel" not in text:
        return [f"{rel}:1: not a draw.io file (no <mxfile> or <mxGraphModel>)"]
    found = []
    for page in DIAGRAM.finditer(text):
        body = (page.group(1) or "").strip()
        if body and not body.startswith("<"):
            line = text.count("\n", 0, page.start()) + 1
            found.append(f"{rel}:{line}: page is compressed; save it uncompressed "
                         f"(docs/architecture/drawio.md#files)")
    return found


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0] if argv else Path(__file__).resolve().parents[1]).resolve()
    found = problems(root)
    for line in found:
        print(line)
    if found:
        print(f"{len(found)} diagram problem(s)")
        return 1
    print("Diagrams OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
