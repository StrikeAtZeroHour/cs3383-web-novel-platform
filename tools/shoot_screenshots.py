"""Regenerate the 42 UI screenshots in docs/screenshots/.

7 pages x 3 widths (375 / 768 / 1280) x 2 themes (light / dark) = 42 PNGs.
Run against a live dev server (default http://127.0.0.1:8765).

    python tools/shoot_screenshots.py

Requires Playwright + Chromium (installed in the project .venv).
"""

import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765'
OUT = Path(__file__).resolve().parents[1] / 'docs' / 'screenshots'

# (filename prefix, url). novel-detail uses The Great Gatsby (id 13),
# reader uses its first chapter (order 1).
PAGES = [
    ('home', '/'),
    ('browse', '/novels/'),
    ('novel-detail', '/novels/13/'),
    ('reader', '/novels/13/chapters/1/'),
    ('rankings', '/rankings/'),
    ('login', '/accounts/login/'),
    ('register', '/accounts/register/'),
]
WIDTHS = [375, 768, 1280]
HEIGHTS = {375: 812, 768: 900, 1280: 900}
THEMES = ['light', 'dark']


def wait_for_server(url, timeout=40):
    start = time.time()
    while time.time() - start < timeout:
        try:
            urllib.request.urlopen(url + '/', timeout=2)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if not wait_for_server(BASE):
        print('Server not reachable at', BASE)
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        made = 0
        for theme in THEMES:
            for width in WIDTHS:
                height = HEIGHTS[width]
                ctx = browser.new_context(
                    viewport={'width': width, 'height': height},
                    device_scale_factor=1,
                )
                # Seed the theme into localStorage before any page loads.
                page = ctx.new_page()
                page.goto(BASE + '/', wait_until='domcontentloaded')
                page.evaluate(
                    "t => localStorage.setItem('inkwell-theme', t)", theme)
                for prefix, url in PAGES:
                    page.goto(BASE + url, wait_until='networkidle')
                    # Make sure the theme attribute is applied.
                    page.evaluate(
                        "t => document.documentElement.setAttribute('data-theme', t)",
                        theme)
                    page.wait_for_timeout(250)
                    fname = f'{prefix}-{width}-{theme}.png'
                    page.screenshot(path=str(OUT / fname), full_page=True)
                    made += 1
                    print('saved', fname)
                ctx.close()
        browser.close()
    print(f'Done: {made} screenshots -> {OUT}')


if __name__ == '__main__':
    main()
