"""Print a page to PDF with a headless browser already on the computer, using the page's own print stylesheet.

`holon.py doc-page --pdf <page>.html` writes `<page>.pdf` beside it and says how many pages it has. Nothing is
installed or downloaded: it uses Chrome, Chromium, Edge or Brave if one is there (IMAGINEERING_BROWSER names
another), and says so plainly when none is.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MAC_APPS = ("Google Chrome.app/Contents/MacOS/Google Chrome", "Chromium.app/Contents/MacOS/Chromium",
            "Microsoft Edge.app/Contents/MacOS/Microsoft Edge", "Brave Browser.app/Contents/MacOS/Brave Browser")
COMMANDS = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser",
            "chrome", "msedge")
WINDOWS = (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe")
PAGE = re.compile(rb"/Type\s*/Page(?![a-zA-Z])")


class NoBrowser(Exception):
    pass


def find_browser(env=None, platform=None, home=None):
    """The path of a Chromium-family browser that can print headless, or None."""
    env = os.environ if env is None else env
    platform = platform or sys.platform
    named = env.get("IMAGINEERING_BROWSER")
    if named:
        return named if Path(named).exists() or shutil.which(named) else None
    places = []
    if platform == "darwin":
        for folder in (Path("/Applications"), Path(home or Path.home()) / "Applications"):
            places += [folder / app for app in MAC_APPS]
    elif platform.startswith("win"):
        for base in (env.get("PROGRAMFILES"), env.get("PROGRAMFILES(X86)"), env.get("LOCALAPPDATA")):
            if base:
                places += [Path(base) / exe for exe in WINDOWS]
    found = next((str(p) for p in places if p.exists()), None)
    if found:
        return found
    return next((shutil.which(c) for c in COMMANDS if shutil.which(c)), None)


def count_pages(pdf_bytes):
    return len(PAGE.findall(pdf_bytes))


def command(browser, page, out, profile):
    return [browser, "--headless", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
            f"--user-data-dir={profile}", "--no-pdf-header-footer", "--print-to-pdf-no-header",
            "--virtual-time-budget=3000", f"--print-to-pdf={out}", Path(page).resolve().as_uri()]


def print_pdf(page, out=None, browser=None, timeout=120):
    """Print page (an HTML file) to out (default: beside it, .pdf). Returns (path, pages, browser)."""
    page = Path(page)
    if not page.is_file() or page.suffix.lower() not in (".html", ".htm"):
        raise FileNotFoundError(f"{page} isn't an HTML page")
    browser = browser or find_browser()
    if not browser:
        raise NoBrowser("No Chrome, Chromium, Edge or Brave was found to print the PDF. Install one, or name it "
                        "with IMAGINEERING_BROWSER=<path>; or open the page and use the browser's Print, Save as "
                        "PDF, with headers and footers off.")
    out = Path(out) if out else page.with_suffix(".pdf")
    if out.exists():
        out.unlink()
    with tempfile.TemporaryDirectory(prefix="imagineering-pdf-") as profile:
        result = subprocess.run(command(browser, page, out.resolve(), profile), capture_output=True, text=True,
                                timeout=timeout)
    if not out.is_file():
        raise RuntimeError(f"{Path(browser).name} didn't write the PDF: {(result.stderr or result.stdout).strip()[-400:]}")
    return out, count_pages(out.read_bytes()), browser
