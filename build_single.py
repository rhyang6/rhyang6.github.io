"""Bundle the site into one self-contained HTML file that opens without a server.

Author: Rui Heng Yang

Usage: python3 build_single.py  ->  writes Rui-Heng-Yang-Website.html
"""
from __future__ import annotations

import base64
from html import escape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "Rui-Heng-Yang-Website.html"
MIME_TYPES = {
    ".jpg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
    ".pdf": "application/pdf",
}


def data_uri(path: Path) -> str:
    mime = MIME_TYPES[path.suffix]
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def replace_once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"expected exactly one occurrence of {old!r}, found {text.count(old)}")
    return text.replace(old, new)


class Homepage(HTMLParser):
    """Rewrite only local asset tags, leaving absolute URLs in metadata intact."""

    def __init__(self, source: str) -> None:
        super().__init__()
        self.html = source
        self.feed(source)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in ("a", "img", "link"):
            return
        attributes = dict(attrs)
        key = "src" if tag == "img" else "href"
        url = attributes.get(key) or ""
        if tag == "a" and url == "hobbies.html":
            attributes[key] = "https://rhyang6.github.io/hobbies.html"
        elif url.startswith("assets/"):
            path = ROOT / url
            attributes[key] = data_uri(path)
            if tag == "a":
                # Download the CV and, when the lightbox is unavailable, the full-size figures.
                attributes.pop("target", None)
                attributes["download"] = path.name
        else:
            return

        fields = " ".join(
            name if value is None else f'{name}="{escape(value)}"'
            for name, value in attributes.items()
        )
        self.html = self.html.replace(self.get_starttag_text(), f"<{tag} {fields}>", 1)


def build() -> None:
    html = Homepage((ROOT / "index.html").read_text(encoding="utf-8")).html
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    html = replace_once(html, '<link rel="stylesheet" href="styles.css">', f"<style>\n{css}</style>")
    for script in ("theme.js", "main.js"):
        code = (ROOT / script).read_text(encoding="utf-8")
        html = replace_once(html, f'<script src="{script}"></script>', f"<script>\n{code}</script>")

    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build()
