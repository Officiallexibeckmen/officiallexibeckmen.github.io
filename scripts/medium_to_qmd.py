"""Convert a Medium export into Quarto posts.

Usage
-----
1. Medium > Settings > Security and apps > Download your information.
2. Unzip the archive into ./medium-export/ (git-ignored).
3. Run:  python scripts/medium_to_qmd.py medium-export/posts posts --draft

Each published story becomes posts/<yyyy-mm-slug>/index.qmd with YAML front
matter, Markdown body and locally downloaded images. Medium drafts are skipped.
"""

import argparse
import re
import urllib.request
from datetime import datetime
from pathlib import Path

import yaml
from bs4 import BeautifulSoup
from markdownify import markdownify


def slugify(text: str, max_len: int = 60) -> str:
    """Lower-case, ASCII-safe slug for folder names."""
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:max_len].rstrip("-") or "post"


def parse_story(html_path: Path) -> dict:
    """Extract title, subtitle, date, canonical URL and body HTML from one Medium story."""
    soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "html.parser")
    title = soup.select_one("h1.p-name")
    subtitle = soup.select_one('section[data-field="subtitle"]')
    published = soup.select_one("time.dt-published")
    canonical = soup.select_one("a.p-canonical")
    body = soup.select_one('section[data-field="body"]')

    # Medium repeats the title and subtitle as the first elements of the body.
    if body is not None:
        for tag in body.select("h3.graf--title, h4.graf--subtitle"):
            tag.decompose()

    return {
        "title": title.get_text(strip=True) if title else html_path.stem,
        "description": subtitle.get_text(strip=True) if subtitle else "",
        "date": datetime.fromisoformat(published["datetime"].replace("Z", "+00:00")).date()
        if published else None,
        "medium_url": canonical["href"] if canonical else None,
        "body": body,
    }


def download_images(body, post_dir: Path) -> None:
    """Download images into the post folder and rewrite their src to local files."""
    for i, img in enumerate(body.find_all("img"), start=1):
        src = img.get("src", "")
        if not src.startswith("http"):
            continue
        suffix = Path(src.split("?")[0]).suffix or ".png"
        local_name = f"image-{i:02d}{suffix}"
        try:
            urllib.request.urlretrieve(src, post_dir / local_name)
            img["src"] = local_name
        except Exception as err:  # keep the remote link if download fails
            print(f"  ! image {i} not downloaded ({err}); kept remote URL")


def to_markdown(body) -> str:
    """Convert Medium body HTML to clean Markdown."""
    md = markdownify(str(body), heading_style="ATX", code_language="python", bullets="-")
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def build_front_matter(story: dict, draft: bool) -> str:
    """Render the YAML header for a Quarto post."""
    meta = {
        "title": story["title"],
        "description": story["description"],
        "date": story["date"].isoformat() if story["date"] else None,
        "categories": [],
    }
    if story["medium_url"]:
        meta["medium-url"] = story["medium_url"]
    if draft:
        meta["draft"] = True
    meta = {k: v for k, v in meta.items() if v not in (None, "")}
    return "---\n" + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False) + "---\n\n"


def convert_story(html_path: Path, out_root: Path, draft: bool, images: bool) -> Path | None:
    """Convert one exported story; return the new post folder or None if skipped."""
    if html_path.name.startswith("draft_"):
        return None
    story = parse_story(html_path)
    if story["body"] is None:
        return None

    prefix = story["date"].strftime("%Y-%m") if story["date"] else "undated"
    post_dir = out_root / f"{prefix}-{slugify(story['title'])}"
    post_dir.mkdir(parents=True, exist_ok=True)

    if images:
        download_images(story["body"], post_dir)
    text = build_front_matter(story, draft) + to_markdown(story["body"])
    (post_dir / "index.qmd").write_text(text, encoding="utf-8")
    return post_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("export_dir", type=Path, help="Folder with Medium story .html files")
    parser.add_argument("out_dir", type=Path, help="Quarto posts folder, usually ./posts")
    parser.add_argument("--draft", action="store_true", help="Mark converted posts as draft")
    parser.add_argument("--no-images", action="store_true", help="Keep remote image URLs")
    args = parser.parse_args()

    converted = [
        p for p in (
            convert_story(f, args.out_dir, args.draft, not args.no_images)
            for f in sorted(args.export_dir.glob("*.html"))
        ) if p
    ]
    print(f"Converted {len(converted)} stories into {args.out_dir}/")


if __name__ == "__main__":
    main()
