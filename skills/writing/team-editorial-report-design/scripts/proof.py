"""Capture offline publication proofs using an installed Chromium browser."""
import argparse
import re
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    if not args.html.is_file():
        parser.error("Input HTML does not exist")
    if not args.render:
        print(f"Plan: render {args.html} into {args.out} at 1440 and 390 px, then print A4")
        return
    if args.out.exists():
        parser.error("Choose a new proof directory")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        parser.error("Install playwright and Chromium before rendering")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp, sync_playwright() as engine:
        staging = Path(temp) / "proofs"
        staging.mkdir()
        browser = engine.chromium.launch(executable_path=str(args.browser) if args.browser else None)
        page = browser.new_page(viewport={"width": 1440, "height": 960}, reduced_motion="reduce")
        page.route(re.compile(r"^https?://"), lambda route: route.abort())
        page.goto(args.html.resolve().as_uri())
        page.evaluate("document.fonts.ready")
        for width, height, name in ((1440, 960, "desktop"), (390, 844, "narrow")):
            page.set_viewport_size({"width": width, "height": height})
            page.evaluate("window.scrollTo(0,0)")
            if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
                parser.error(f"Horizontal page overflow at {width}px")
            page.screenshot(path=staging / f"{name}.png")
            if name == "desktop":
                for index, section in enumerate(page.locator("main section[id]").all(), 1):
                    section.screenshot(path=staging / f"section-{index:02}.png")
        page.set_viewport_size({"width": 1440, "height": 960})
        page.pdf(path=staging / "print.pdf", prefer_css_page_size=True, print_background=True)
        browser.close()
        staging.rename(args.out)
    print(args.out)


if __name__ == "__main__":
    main()
