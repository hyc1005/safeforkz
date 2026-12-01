import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image


SCRIPT = Path(__file__).resolve().parents[1] / "child-safety-comic/scripts/assemble.py"


class ExportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for row in (1, 2):
            for side, color in (("left", "red"), ("right", "blue")):
                Image.new("RGB", (8, 8), color).save(self.folder / f"r{row}-{side}.png")
        self.cli("--start-review", "review.json")
        self.path = self.folder / "review.json"
        self.review = json.loads(self.path.read_text())
        preview = self.cli("--output", "preview.png")
        self.review["preview_sha256"] = preview.stdout.split()[-1]
        self.review["columns"] = {"left": "test left sequence", "right": "test right sequence"}
        for panel in self.review["panels"].values():
            panel.update(status="passed", condition="test condition", evidence="test observation")

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, str(SCRIPT), ".", "--rows", "2", *args],
                                cwd=self.folder, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result

    def export(self, success):
        self.path.write_text(json.dumps(self.review))
        self.cli("--review", "review.json", "--output", "final.png", success=success)
        self.assertEqual((self.folder / "final.png").exists(), success)

    def test_checked_page_matches_preview(self):
        self.export(True)
        self.assertEqual((self.folder / "final.png").read_bytes(),
                         (self.folder / "preview.png").read_bytes())

    def test_missing_record(self):
        del self.review["panels"]["r1-left"]
        self.export(False)

    def test_unreviewed_or_failed(self):
        for status in ("pending", "failed"):
            self.review["panels"]["r1-left"]["status"] = status
            self.export(False)

    def test_missing_evidence(self):
        self.review["panels"]["r1-left"]["evidence"] = " "
        self.export(False)

    def test_replaced_image(self):
        Image.new("RGB", (8, 8), "yellow").save(self.folder / "r1-left.png")
        self.export(False)

    def test_missing_column_reading(self):
        del self.review["columns"]["right"]
        self.export(False)

    def test_stale_preview(self):
        self.review["preview_sha256"] = "old"
        self.export(False)
