import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_brand_contrast import contrast_ratio


class BrandContrastTests(unittest.TestCase):
    def test_black_on_white_passes(self):
        self.assertGreaterEqual(contrast_ratio("#000000", "#FFFFFF"), 4.5)

    def test_dark_brand_text_is_not_passed_by_minimum_boundary_only(self):
        self.assertGreater(contrast_ratio("#E6EDF3", "#0F1923"), 10)
