"""Installation and dashboard regression fixtures; not Codex host execution."""
import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.render_dashboard import render

ROOT = Path(__file__).resolve().parents[1]


class DistributionTests(unittest.TestCase):
    def test_minimal_skill_install_relative_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "spec-to-proof"
            root.mkdir()
            shutil.copy2(ROOT / "SKILL.md", root / "SKILL.md")
            shutil.copytree(ROOT / "references", root / "references")
            for path in root.rglob("*.md"):
                for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                    if ":" in link or link.startswith("#"):
                        continue
                    target = (path.parent / link.split("#", 1)[0]).resolve()
                    with self.subTest(path=path.name, link=link):
                        self.assertTrue(target.is_relative_to(root))
                        self.assertTrue(target.exists(), str(target))

    def test_dashboard_snapshot_reproducible_and_valid_xml(self):
        data = json.loads((ROOT / "docs/dashboard/status.json").read_text(encoding="utf-8"))
        for name, value in render(data).items():
            with self.subTest(asset=name):
                ET.fromstring(value)
                self.assertEqual(value, (ROOT / "docs/dashboard" / name).read_text(encoding="utf-8"))

    def test_dashboard_scales_past_original_ceiling(self):
        data = json.loads((ROOT / "docs/dashboard/status.json").read_text(encoding="utf-8"))
        data["tests"]["passed"] = 200
        data["history"].append({"label": "Future", "passed": 200, "run": data["tests"]["run"]})
        chart = ET.fromstring(render(data)["test-growth.svg"])
        ns = {"s": "http://www.w3.org/2000/svg"}
        labels = [t.text for t in chart.findall(".//s:text", ns)]
        self.assertIn("200", labels)
        self.assertIn("Future", labels)
        self.assertNotIn("Structural", labels)
        for bar in chart.findall(".//s:rect", ns):
            if bar.get("width") == "44":
                self.assertGreaterEqual(int(bar.get("y")), 80)

    def test_dashboard_refuses_release_claim(self):
        data = json.loads((ROOT / "docs/dashboard/status.json").read_text(encoding="utf-8"))
        data["components"][-1]["reference"] = "implemented"
        with self.assertRaises(ValueError):
            render(data)
