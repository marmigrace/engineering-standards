#!/usr/bin/env python3
"""Restyle an Excalidraw scene into the house look: hand-drawn but tidy, one colour role per box.

    python3 restyle.py scene.excalidraw [--mermaid source.mmd] [--palette palette.json]

Rewrites the scene in place. Roles follow docs/architecture/diagrams-and-drawings.md:
most boxes are neutral, a box styled green in the Mermaid source becomes "verified", a blue
one becomes "subject", and a box whose label says a person approves or signs becomes
"human" (at most one per figure). Subgraphs become plain labelled boundaries. Every colour
written is in the palette, so render.mjs can make the dark copy by swapping colours.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HUMAN = re.compile(
    r"\b(named person|person approves|approves release|person merges|person signs|signs off|"
    r"human approval|human approves|manual review|reviews the pr|product owner)\b",
    re.I,
)


def hue_role(hex_colour: str | None) -> str | None:
    """Map a colour to a role by hue: green is verified, blue is subject, orange is human."""
    if not hex_colour or not hex_colour.startswith("#") or len(hex_colour) not in (4, 7):
        return None
    h = hex_colour[1:]
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    if sat < 0.15 or max(r, g, b) - min(r, g, b) < 0.1:
        return None
    deg = hue * 360
    if 15 <= deg < 50:
        return "human"
    if 80 <= deg < 170:
        return "verified"
    if 170 <= deg < 260:
        return "subject"
    return None


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<br\s*/?>", " ", text)).strip().lower()


def mermaid_roles(source: str) -> dict[str, str]:
    """Return {label text: role} from classDef and class statements in a Mermaid flowchart."""
    defs, members, labels = {}, {}, {}
    for line in source.splitlines():
        line = line.strip()
        m = re.match(r"classDef\s+(\S+)\s+(.*)", line)
        if m:
            props = dict(p.split(":", 1) for p in m.group(2).rstrip(";").split(",") if ":" in p)
            defs[m.group(1)] = hue_role(props.get("stroke")) or hue_role(props.get("fill"))
            continue
        m = re.match(r"class\s+([\w,\s]+?)\s+(\S+)$", line)
        if m:
            for node in m.group(1).split(","):
                members[node.strip()] = m.group(2)
            continue
        for node, quoted, bare, cls in re.findall(
            r"(\w+)\s*[\[\(\{>]+(?:\"([^\"]+)\"|([^\"\]\)\}]+))[\]\)\}]+(?::::(\w+))?", line
        ):
            text = quoted or bare
            labels[node] = norm(text)
            if cls:
                members[node] = cls
    return {labels[n]: defs.get(c) for n, c in members.items() if n in labels and defs.get(c)}


def restyle(scene: dict, roles_by_label: dict[str, str], roles: dict) -> dict:
    els = [e for e in scene["elements"] if not e.get("isDeleted")]
    by_id = {e["id"]: e for e in els}
    label_of = {e["containerId"]: e for e in els if e["type"] == "text" and e.get("containerId")}
    ink, muted = roles["neutral"]["text"], roles["neutral"]["stroke"]
    human_used = False

    def paint(e, role, width=2):
        r = roles[role]
        e.update(strokeColor=r["stroke"], backgroundColor=r["fill"], fillStyle="solid", strokeWidth=width,
                 strokeStyle="solid", roughness=1)
        t = label_of.get(e["id"])
        if t:
            t["strokeColor"] = r["text"]

    for e in els:
        kind = e["type"]
        if kind in ("rectangle", "ellipse", "diamond"):
            label = label_of.get(e["id"])
            text = norm(label["text"]) if label else ""
            is_boundary = e.get("strokeStyle") == "dashed" or (e.get("strokeColor") == "transparent" and label)
            if is_boundary:
                b = roles["boundary"]
                e.update(strokeColor=b["stroke"] if e.get("strokeColor") != "transparent" else "transparent",
                         backgroundColor=b["fill"], fillStyle="solid", strokeStyle="solid", strokeWidth=1.5, roughness=1)
                if label:
                    label["strokeColor"] = b["text"]
                continue
            if not label and e.get("strokeColor") == "transparent":
                e.update(backgroundColor=roles["neutral"]["fill"], fillStyle="solid")  # lane bands
                continue
            if e.get("backgroundColor") in ("#000000", "#000"):  # start and end dots
                e.update(strokeColor=ink, backgroundColor=ink)
                continue
            role = "neutral"
            if label is None and kind == "diamond":
                role = "subject"  # milestones
            if text in roles_by_label:
                role = roles_by_label[text]
                human_used = human_used or role == "human"
            if not human_used and HUMAN.search(text):
                role, human_used = "human", True
            paint(e, role)
            if kind == "rectangle":
                e["roundness"] = {"type": 3}
        elif kind in ("arrow", "line"):
            e.update(strokeColor=muted, roughness=1)
            if kind == "arrow":
                e["strokeWidth"] = 2
            t = label_of.get(e["id"])
            if t:
                t["strokeColor"] = muted
        elif kind == "text" and not e.get("containerId"):
            e["strokeColor"] = muted if e.get("strokeColor") not in ("#1e1e1e", "#000", "#000000") else ink
        if kind == "text":
            e.setdefault("fontFamily", 5)
    for e in els:
        if e["type"] == "text" and e.get("containerId") and e["containerId"] in by_id:
            c = by_id[e["containerId"]]
            if c["type"] == "arrow":
                e["strokeColor"] = muted
    scene["elements"] = els
    scene.setdefault("appState", {})["viewBackgroundColor"] = roles["background"]
    return scene


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("scene", type=Path)
    ap.add_argument("--mermaid", type=Path, help="the Mermaid source, to keep its colour classes")
    ap.add_argument("--palette", type=Path, default=HERE / "palette.json")
    a = ap.parse_args(argv)
    palette = json.loads(a.palette.read_text())
    scene = json.loads(a.scene.read_text())
    roles_by_label = mermaid_roles(a.mermaid.read_text()) if a.mermaid else {}
    restyle(scene, roles_by_label, palette["roles"] | {"background": palette["light_bg"]})
    a.scene.write_text(json.dumps(scene, indent=2) + "\n")
    used = {e.get(k) for e in scene["elements"] for k in ("strokeColor", "backgroundColor")}
    missing = sorted(c for c in used if c and c != "transparent" and c.upper() not in palette["map"])
    if missing:
        print(f"{a.scene}: colours with no dark partner: {', '.join(missing)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
