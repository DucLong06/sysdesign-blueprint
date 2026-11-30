"""Each check in check_figure.py fires on a figure built to break it, and stays quiet on a clean one."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/sysdesign-blueprint/scripts"))
from check_figure import check_svg  # noqa: E402

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 200">{}</svg>'
CLEAN = ('<path d="M 20,100 H 380" stroke="#4f5d75"/>'
         '<rect x="170" y="94" width="60" height="12" fill="#f5f5f5"/>'
         '<text x="200" y="103" font-size="8" text-anchor="middle">SIGN</text>'
         '<text x="200" y="150" font-size="11" text-anchor="middle">cosign</text>')


def findings(body, **kw):
    return check_svg(SVG.format(body), kw.get("bans", []), False)


class CheckFigure(unittest.TestCase):
    def test_clean_figure_passes(self):
        self.assertEqual(findings(CLEAN), [])

    def test_stroke_through_unmasked_text(self):
        self.assertIn("crosses text", " ".join(findings('<path d="M 200,120 V 190"/>' + CLEAN)))

    def test_text_overlap_and_off_canvas(self):
        out = " ".join(findings('<text x="200" y="152" font-size="11">overlap</text><text x="390" y="20">far off</text>'
                                + CLEAN))
        self.assertIn("overlaps", out)
        self.assertIn("off canvas", out)

    def test_style_rules(self):
        out = " ".join(findings('<rect x="1" y="1" width="9" height="9" fill="#fff"/><circle cx="5" cy="5" r="3"/>'
                                '<text x="50" y="20">(2)</text><text x="50" y="60">T1 · 3d</text>', bans=[r"\bRAG\b"]))
        for needle in ("white card", "static circle", "numbered", "estimate"):
            self.assertIn(needle, out)
        self.assertTrue(findings('<text x="50" y="20">RAG</text>', bans=[r"\bRAG\b"]))


if __name__ == "__main__":
    unittest.main()
