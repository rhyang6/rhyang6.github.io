"""Exercise the standalone export using the site's real inputs.

Author: Rui Heng Yang
"""
from __future__ import annotations

import base64
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Tags(HTMLParser):
    def __init__(self, html: str) -> None:
        super().__init__()
        self.by_name = defaultdict(list)
        self.feed(html)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.by_name[tag].append(dict(attrs))


class BuildSingleTest(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.site = Path(temp.name)
        for name in ("build_single.py", "index.html", "styles.css", "theme.js", "main.js"):
            shutil.copyfile(ROOT / name, self.site / name)
        shutil.copytree(ROOT / "assets", self.site / "assets", ignore=shutil.ignore_patterns("photos"))
        self.output = self.site / "Rui-Heng-Yang-Website.html"
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.source = (self.site / "index.html").read_text(encoding="utf-8")
        self.html = self.output.read_text(encoding="utf-8")
        self.before = Tags(self.source).by_name
        self.after = Tags(self.html).by_name

    def build(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, "build_single.py"], cwd=self.site,
                              capture_output=True, text=True)

    def test_scripts_styles_and_metadata(self) -> None:
        self.assertEqual(self.after["script"], [{}, {"type": "application/ld+json"}, {}])
        self.assertEqual([link["rel"] for link in self.after["link"]], ["canonical", "icon"])
        self.assertEqual(self.after["link"][0], self.before["link"][0])
        self.assertEqual(self.after["meta"], self.before["meta"])
        schema_start = self.source.index('<script type="application/ld+json">')
        schema = self.source[schema_start:self.source.index("</head>")]
        self.assertIn(schema, self.html)
        theme = (self.site / "theme.js").read_text(encoding="utf-8")
        css = (self.site / "styles.css").read_text(encoding="utf-8")
        main = (self.site / "main.js").read_text(encoding="utf-8")
        head = self.html[:self.html.index("</head>")]
        self.assertLess(head.index(f"<script>\n{theme}</script>"), head.index(f"<style>\n{css}</style>"))
        self.assertIn(f"<script>\n{main}</script>", self.html[self.html.index("</dialog>"):])

    def test_static_records_and_links(self) -> None:
        start = '<section id="experience"'
        career = self.source[self.source.index(start):self.source.index("</main>")]
        bundled_career = self.html[self.html.index(start):self.html.index("</main>")]
        self.assertIn('class="paper-link"', career)
        diagram_path = "assets/figs/ra-dp-system.jpg"
        diagram_link = (
            f'<a class="figure" href="{diagram_path}" data-title="RA-DP" '
            'data-description="RA-DP updates a queue of actions after each denoising step '
            'and uses feedback to guide the next action."'
        )
        self.assertEqual(career.count(f"{diagram_link}>System diagram</a>"), 1)
        encoded = base64.b64encode((self.site / diagram_path).read_bytes()).decode("ascii")
        embedded_link = diagram_link.replace(diagram_path, f"data:image/jpeg;base64,{encoded}")
        expected = career.replace(f"{diagram_link}>", f'{embedded_link} download="ra-dp-system.jpg">', 1)
        self.assertEqual(bundled_career, expected)
        self.assertEqual(self.before["article"], self.after["article"])
        gallery = "https://rhyang6.github.io/hobbies.html"
        self.assertEqual(sum(a["href"] == gallery for a in self.after["a"]), 2)
        self.assertEqual(len(self.before["a"]), len(self.after["a"]))
        self.assertIn("assets/Rui_Heng_Yang_CV.pdf", [a["href"] for a in self.before["a"]])
        for original, bundled in zip(self.before["a"], self.after["a"]):
            href = original["href"]
            if href.startswith("assets/"):
                self.assert_embedded(href, bundled["href"])
                self.assertEqual(bundled["download"], Path(href).name)
                self.assertNotIn("target", bundled)
            elif href == "hobbies.html":
                self.assertEqual(bundled["href"], gallery)
            else:
                self.assertEqual(bundled, original)

    def assert_embedded(self, filename: str, url: str) -> None:
        expected = self.site / filename
        mime = {".pdf": "application/pdf", ".svg": "image/svg+xml",
                ".webp": "image/webp", ".jpg": "image/jpeg"}[expected.suffix]
        header, encoded = url.split(",", 1)
        self.assertEqual(header, f"data:{mime};base64")
        self.assertEqual(base64.b64decode(encoded, validate=True), expected.read_bytes())

    def test_images_and_icon(self) -> None:
        self.assert_embedded("assets/favicon.svg", self.after["link"][1]["href"])
        self.assertEqual(len(self.before["img"]), len(self.after["img"]))
        for original, bundled in zip(self.before["img"], self.after["img"]):
            self.assert_embedded(original["src"], bundled["src"])
            self.assertEqual(original["alt"], bundled["alt"])

    def test_missing_input_preserves_previous_export(self) -> None:
        previous = self.output.read_bytes()
        for name in ("assets/figs/faster-wam.jpg", "assets/figs/faster-wam-demo.webp",
                     "assets/Rui_Heng_Yang_CV.pdf", "main.js"):
            with self.subTest(name=name):
                (self.site / name).unlink()
                result = self.build()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(name, result.stderr)
                self.assertEqual(self.output.read_bytes(), previous)
                shutil.copyfile(ROOT / name, self.site / name)


if __name__ == "__main__":
    unittest.main()
