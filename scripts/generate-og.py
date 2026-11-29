#!/usr/bin/env python3
"""
Generate Open Graph share cards for muscatazzopardi.com.

Renders 1200x630 PNGs to public/og/:
  - default-v2.png     - the home headline (used for Home, Work with me, Growth Levers and the rest)
  - <slug>-v2.png      - one per published entry in content/essays and content/playbooks,
                         title pulled from frontmatter
  - research/<slug>-v2.png - one per published entry in content/research
  - tools/<slug>-v2.png - one per owner tool, from the `og-title` line of its master in content/pages/tools
                         (index.md is the /tools page)

Design: yellow ground (#FEDE23), ink headline in Archivo at width 62% (the site's variable
font from public/fonts), the ten-stroke tally from src/data/tally.json, and
"Richard Muscat Azzopardi, Fractional Chief Growth Officer" in the label face.
No mono, no black ground, no border-radius, no shadows.

Filenames carry a version suffix (-v2). LinkedIn and others cache a card by URL, so a changed card needs
a new name: bump OG_VERSION here, in BaseLayout.astro and in the two [...slug].astro pages together.
Stale PNGs from earlier versions are deleted on each run.

Usage:
    python scripts/generate-og.py
"""

import base64
import html as htmllib
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
# embedded as a data URI: set_content pages are about:blank and cannot load file:// fonts
FONT = "data:font/woff2;base64," + base64.b64encode((ROOT / "public" / "fonts" / "archivo-var.woff2").read_bytes()).decode()
TALLY = json.loads((ROOT / "src" / "data" / "tally.json").read_text(encoding="utf-8"))
OG_DIR = ROOT / "public" / "og"
CONTENT_DIRS = [ROOT / "content" / "essays", ROOT / "content" / "playbooks", ROOT / "content" / "research"]
TOOLS_DIR = ROOT / "content" / "pages" / "tools"

WIDTH, HEIGHT = 1200, 630
YELLOW = "#FEDE23"
INK = "#0D0F15"
DEFAULT_TITLE = "Marketing is only one of ten ways to grow."
LABEL = "Richard Muscat Azzopardi, Fractional Chief Growth Officer"


def title_size(title: str) -> int:
    n = len(title)
    if n <= 44:
        return 136
    if n <= 70:
        return 112
    if n <= 100:
        return 92
    return 78


def tally_svg() -> str:
    frame = TALLY["big"]
    paths = "".join(f'<path d="{d}"/>' for d in TALLY["paths"])
    return (
        f'<svg viewBox="{frame["viewBox"]}" xmlns="http://www.w3.org/2000/svg" '
        f'fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" '
        f'style="overflow:visible">{paths}</svg>'
    )


def build_html(title: str | None) -> str:
    text = htmllib.escape(title or DEFAULT_TITLE, quote=False)
    size = title_size(title or DEFAULT_TITLE)
    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @font-face {{
    font-family: 'Archivo';
    src: url('{FONT}') format('woff2');
    font-weight: 100 900;
    font-stretch: 62% 125%;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: {WIDTH}px; height: {HEIGHT}px; background: {YELLOW}; color: {INK}; overflow: hidden; }}
  .tally {{ position: absolute; left: 72px; top: 64px; width: 230px; }}
  .tally svg {{ display: block; width: 100%; height: auto; }}
  .title {{
    position: absolute; left: 72px; right: 72px; top: 196px;
    font-family: 'Archivo', Arial, sans-serif; font-weight: 800; font-stretch: 62%;
    font-size: {size}px; line-height: 0.92; letter-spacing: -0.01em; word-spacing: 0.06em;
    text-wrap: balance;
  }}
  .label {{
    position: absolute; left: 72px; right: 72px; bottom: 52px;
    font-family: 'Archivo', Arial, sans-serif; font-weight: 500; font-stretch: 100%;
    font-size: 28px; line-height: 1.2;
  }}
</style>
</head>
<body>
  <div class="tally">{tally_svg()}</div>
  <div class="title">{text}</div>
  <div class="label">{LABEL}</div>
</body>
</html>"""


def slugify_frontmatter_title(md_text: str) -> str | None:
    match = re.search(r'^title:\s*"(.*)"\s*$', md_text, re.MULTILINE)
    if match:
        return match.group(1)
    match = re.search(r"^title:\s*(.+)\s*$", md_text, re.MULTILINE)
    return match.group(1).strip().strip('"') if match else None


def is_draft(md_text: str) -> bool:
    match = re.search(r"^draft:\s*(true|false)\b", md_text, re.MULTILINE)  # \b not $: tolerate trailing comments
    return bool(match and match.group(1) == "true")


def main() -> None:
    OG_DIR.mkdir(parents=True, exist_ok=True)
    for old in OG_DIR.rglob("*.png"):  # earlier versions: their URLs are cached elsewhere, the site no longer links them
        if not old.stem.endswith("-v2"):
            old.unlink()
            print(f"removed stale {old.relative_to(ROOT)}")

    jobs: list[tuple[str, str | None]] = [("default", None)]

    for content_dir in CONTENT_DIRS:
        if not content_dir.exists():
            continue
        # rglob + relative slug: content collections load **/*.md, and the
        # [...slug] routes reference /og/<entry.id>.png, where an entry in a
        # subfolder has an id like "series/post". Mirror that here.
        for md_file in sorted(content_dir.rglob("*.md")):
            text = md_file.read_text(encoding="utf-8")
            if is_draft(text):
                print(f"skip (draft): {md_file.relative_to(ROOT)}")
                continue
            title = slugify_frontmatter_title(text)
            if not title:
                print(f"skip (no title found): {md_file.relative_to(ROOT)}")
                continue
            slug = md_file.relative_to(content_dir).with_suffix("").as_posix()
            if content_dir.name == "research":
                slug = f"research/{slug}"
            jobs.append((slug, title))

    # the owner tools: their masters are pages, not collection entries, so the card's words are their og-title line
    for md_file in sorted(TOOLS_DIR.glob("*.md")) if TOOLS_DIR.exists() else []:
        match = re.search(r"^og-title:\s*(.+?)\s*$", md_file.read_text(encoding="utf-8"), re.MULTILINE)
        if not match:
            print(f"skip (no og-title found): {md_file.relative_to(ROOT)}")
            continue
        jobs.append((f"tools/{md_file.stem}", match.group(1).strip('"')))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        for slug, title in jobs:
            html = build_html(title)
            page.set_content(html, wait_until="load")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(100)  # let @font-face settle
            out_path = OG_DIR / f"{slug}-v2.png"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(out_path))
            print(f"wrote {out_path.relative_to(ROOT)}")
        browser.close()


if __name__ == "__main__":
    sys.exit(main())
