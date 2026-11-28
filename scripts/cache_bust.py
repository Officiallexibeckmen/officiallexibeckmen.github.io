"""Quarto post-render step: add a content hash to asset URLs in the built HTML.

GitHub Pages lets browsers cache files for about 10 minutes. Without this, a
page can load new HTML with an old CSS file or image and look broken until the
cache expires. Appending ?v=<hash> makes every changed asset a new URL.
"""

import hashlib
import os
import re
from pathlib import Path

SITE = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
ASSET_DIR = SITE / "assets"
EXTENSIONS = {".css", ".js", ".jpg", ".jpeg", ".png", ".svg", ".webp"}


def file_hashes(asset_dir: Path) -> dict:
    """Map asset file name to a short content hash."""
    return {
        p.name: hashlib.md5(p.read_bytes()).hexdigest()[:8]
        for p in asset_dir.iterdir()
        if p.is_file() and p.suffix.lower() in EXTENSIONS
    }


def bust_html(html: str, hashes: dict) -> str:
    """Append ?v=<hash> to every reference to assets/<name> (any relative prefix)."""
    def repl(m: re.Match) -> str:
        name = m.group(2)
        return f"{m.group(1)}assets/{name}?v={hashes[name]}" if name in hashes else m.group(0)
    return re.sub(r'((?:\.\./|/)*)assets/([\w.\-]+)(?![\w.\-]*\?v=)', repl, html)


def main() -> None:
    if not ASSET_DIR.is_dir():
        return
    hashes = file_hashes(ASSET_DIR)
    for page in SITE.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        new = bust_html(text, hashes)
        if new != text:
            page.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
