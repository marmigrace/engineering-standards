import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_diagrams import problems

SCENE = '{"type": "excalidraw", "version": 2, "elements": []}'
SVG = "<svg><metadata><!-- payload-start -->abc<!-- payload-end --></metadata></svg>"


class DiagramCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_mermaid_block_is_reported_unless_marked(self):
        self.write("README.md", "# A\n\n```mermaid\nflowchart LR\n```\n")
        self.write("docs/old.md", "<!-- mermaid-allowed: examples -->\n```mermaid\nflowchart LR\n```\n")
        self.assertEqual([p.split(":")[0:2] for p in problems(self.root)], [["README.md", "3"]])

    def test_complete_excalidraw_set_passes(self):
        self.write("docs/diagrams/flow.excalidraw", SCENE)
        self.write("docs/diagrams/flow-light.excalidraw.svg", SVG)
        self.write("docs/diagrams/flow-dark.excalidraw.svg", SVG)
        self.assertEqual(problems(self.root), [])

    def test_missing_partner_source_and_scene_are_reported(self):
        self.write("d/flow-light.excalidraw.svg", "<svg></svg>")
        found = " ".join(problems(self.root))
        self.assertIn("missing its dark partner", found)
        self.assertIn("missing its source", found)
        self.assertIn("not embedded", found)

    def test_bad_scene_and_compressed_drawio_are_reported(self):
        self.write("a.excalidraw", "{}")
        self.write("b.drawio", '<mxfile><diagram id="x">7VhNb9sw</diagram></mxfile>')
        self.write("c.drawio", '<mxfile><diagram id="y"><mxGraphModel/></diagram></mxfile>')
        found = problems(self.root)
        self.assertEqual(len(found), 2)
        self.assertTrue(found[0].startswith("a.excalidraw"))
        self.assertTrue(found[1].startswith("b.drawio:1:"))

    def test_each_compressed_page_is_reported_with_its_line(self):
        mixed = ('<mxfile>\n  <diagram id="a" name="One">\n    <mxGraphModel><root/></mxGraphModel>\n  </diagram>\n'
                 '  <diagram id="b" name="Two">7VhNb9sw</diagram>\n</mxfile>\n')
        self.write("docs/mixed.drawio", mixed)
        self.assertEqual(problems(self.root), ["docs/mixed.drawio:5: page is compressed; save it uncompressed "
                                               "(docs/architecture/drawio.md#files)"])

    def test_uncompressed_pages_and_bare_models_pass(self):
        self.write("a.drawio", '<mxfile>\n<diagram id="a">\n<mxGraphModel/>\n</diagram>\n<diagram id="b"/>\n</mxfile>\n')
        self.write("b.drawio", "<mxGraphModel><root/></mxGraphModel>\n")
        self.assertEqual(problems(self.root), [])

    def test_a_file_that_is_not_draw_io_is_reported(self):
        self.write("x.drawio", "hello\n")
        self.assertEqual([p.split(":")[0:2] for p in problems(self.root)], [["x.drawio", "1"]])


if __name__ == "__main__":
    unittest.main()
