"""Verify portfolio HTML pages, screenshots, canonical GitHub URLs, OpenGraph tags, and sitemap.xml."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANONICAL = [
    "flow-desk", "agent-deck", "story-forge", "drop-link", "deploy-pilot", "game-save",
    "mod-vault", "desk-ops", "backup-guard", "stream-panel", "mockup-forge", "voice-forge",
    "subtitle-forge", "seller-pilot", "lab-forge", "doc-mind", "model-bench", "creator-desk",
]
CLASSIC = ["mihenk", "print-ready", "server-deck", "troubleshooting"]
LEGACY_REDIRECTS = [
    "backup-check", "battery-scope", "disk-lens", "file-pilot", "helpdesk-kit",
    "internet-evidence", "lan-radar", "log-lens", "netcheck", "port-finder", "win-doctor",
]


def main() -> None:
    errors: list[str] = []

    for slug in CANONICAL + CLASSIC + LEGACY_REDIRECTS:
        p = ROOT / "projects" / f"{slug}.html"
        if not p.exists():
            errors.append(f"Missing page: {p}")

    pages = [ROOT / "index.html"] + [ROOT / "projects" / f"{s}.html" for s in CANONICAL]
    checked_links = 0
    checked_imgs = 0

    for page in pages:
        txt = page.read_text(encoding="utf-8")
        if any(bad in txt for bad in ("fonts.googleapis.com", "googletagmanager", "google-analytics")):
            errors.append(f"External tracker/font found in {page.name}")
        for m in re.finditer(r'(?:src|href)="([^"]+)"', txt):
            val = m.group(1)
            if val.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = (page.parent / val.split("#")[0]).resolve()
            if val.endswith(".png"):
                checked_imgs += 1
            else:
                checked_links += 1
            if not target.exists():
                errors.append(f"Broken relative ref in {page.name}: {val}")

    for slug in CANONICAL:
        txt = (ROOT / "projects" / f"{slug}.html").read_text(encoding="utf-8")
        if f'https://github.com/zaferaltun05/{slug}"' not in txt:
            errors.append(f"Missing canonical repo link in {slug}.html")
        if f'https://github.com/zaferaltun05/{slug}/releases/latest"' not in txt:
            errors.append(f"Missing canonical release link in {slug}.html")
        for tag in ('property="og:title"', 'property="og:description"', 'property="og:image"', 'rel="canonical"'):
            if tag not in txt:
                errors.append(f"Missing SEO/OG tag {tag} in {slug}.html")

    tree = ET.parse(ROOT / "sitemap.xml")
    locs = [el.text for el in tree.getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    for slug in CANONICAL + CLASSIC:
        u = f"https://zaferaltun05.github.io/projects/{slug}.html"
        if u not in locs:
            errors.append(f"Missing in sitemap.xml: {u}")

    print(
        f"Pages checked: {len(pages)} | Classic+redirects preserved: {len(CLASSIC) + len(LEGACY_REDIRECTS)} | "
        f"Relative links: {checked_links} | Images: {checked_imgs} | Sitemap URLs: {len(locs)}"
    )
    if errors:
        for err in errors:
            print("ERROR:", err)
        raise SystemExit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
