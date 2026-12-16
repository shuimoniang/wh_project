import tempfile
import unittest
from pathlib import Path

from scripts.check_replay88 import normalized


class SVGChecks(unittest.TestCase):
    def test_only_generated_metadata_changes(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "plot.svg"
            svg = ('<svg xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:date>2026</dc:date>'
                   '<g id="p1234567890"/><path clip-path="url(#p1234567890)" d="M1 2"/>'
                   '<image id="imageabcdef0000" href="data:abc"/></svg>')
            path.write_text(svg)
            first = normalized(path)
            path.write_text(svg.replace("2026", "2027").replace("1234567890", "0011223344")
                            .replace("abcdef0000", "abcdef2222"))
            self.assertEqual(first, normalized(path))
            for before, after in [("M1 2", "M1 3"), ("data:abc", "data:def")]:
                path.write_text(svg.replace(before, after))
                self.assertNotEqual(first, normalized(path))
