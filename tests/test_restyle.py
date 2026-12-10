"""Tests for the colour roles that tools/excalidraw/restyle.py reads from Mermaid classes."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "excalidraw"))

import restyle  # noqa: E402

SOURCE = """flowchart LR
    A["Enterprise model<br/>(CALM profile)"] --> B{"Owner<br/>accepts?"}
    B --> C(["Checks passed"])
    classDef step fill:#E3EEF5,stroke:#2B6A8F
    classDef person fill:#FBE3CF,stroke:#C2621A
    classDef ok fill:#E2F2EA,stroke:#2E7D5B
    class A step
    class B person
    class C ok
"""


class MermaidRolesTest(unittest.TestCase):
    def test_hues_map_to_roles(self):
        self.assertEqual(restyle.hue_role("#2B6A8F"), "subject")
        self.assertEqual(restyle.hue_role("#2E7D5B"), "verified")
        self.assertEqual(restyle.hue_role("#C2621A"), "human")
        self.assertIsNone(restyle.hue_role("#777777"))

    def test_quoted_labels_with_brackets_keep_their_class(self):
        roles = restyle.mermaid_roles(SOURCE)
        self.assertEqual(roles["enterprise model (calm profile)"], "subject")
        self.assertEqual(roles["owner accepts?"], "human")
        self.assertEqual(roles["checks passed"], "verified")


if __name__ == "__main__":
    unittest.main()
