#!/usr/bin/env python3
"""Screenshot a figure HTML to PNG with headless Chromium at 2x.

The PNG is a still: SMIL <animate>/<animateMotion> elements are stripped first,
so no packet or pulse is frozen on top of a label (packets start at opacity 0).

usage: render_png.py FIGURE.html [-o OUT.png] [--scale 2] [--chrome PATH] [--no-sandbox]
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

CHROMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome")


def find_chrome(explicit=None):
    path = explicit or next((p for p in map(shutil.which, CHROMES) if p), None)
    if not path:
        sys.exit("no Chromium found: install Chrome/Chromium or pass --chrome")
    return path


def viewbox(html):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', html)
    if not m:
        sys.exit("no <svg viewBox> found")
    return float(m.group(1)), float(m.group(2))


def screenshot(chrome, html_path, png, width, height, scale, sandbox=True):
    # Chromium's sandbox stays on unless asked: some containers and CI runners cannot start it
    flags = [] if sandbox else ["--no-sandbox"]
    r = subprocess.run([chrome, "--headless=new", *flags, "--hide-scrollbars", "--disable-gpu",
                        f"--force-device-scale-factor={scale}", f"--window-size={width},{height}",
                        "--virtual-time-budget=10000", f"--screenshot={png}", html_path.resolve().as_uri()],
                       capture_output=True, text=True, timeout=120)
    if r.returncode or not png.exists():
        sys.exit(f"chromium failed ({r.returncode}):\n{r.stderr[-2000:]}")
    return r


def page_size(w, h):
    """Window that fits the template page: 2rem side padding, 3rem top/bottom, eyebrow + h1 above the svg."""
    return int(w + 64), int(h + 150)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", type=pathlib.Path)
    ap.add_argument("-o", "--out", type=pathlib.Path)
    ap.add_argument("--scale", type=float, default=2)
    ap.add_argument("--chrome")
    ap.add_argument("--no-sandbox", action="store_true", help="only where Chromium's sandbox cannot start (containers)")
    a = ap.parse_args()
    html = a.html.read_text()
    still = re.sub(r"<animate(?:Motion|Transform)?\b[^>]*?/>|<animate(?:Motion|Transform)?\b.*?</animate(?:Motion|Transform)?>",
                   "", html, flags=re.S)
    out = a.out or a.html.with_suffix(".png")
    w, h = page_size(*viewbox(html))
    # the still copy sits next to the source so relative asset paths keep working
    with tempfile.NamedTemporaryFile("w", suffix=".html", dir=a.html.parent, delete=False) as tmp:
        tmp.write(still)
    try:
        screenshot(find_chrome(a.chrome), pathlib.Path(tmp.name), out, w, h, a.scale, not a.no_sandbox)
    finally:
        pathlib.Path(tmp.name).unlink()
    print(f"wrote {out} ({out.stat().st_size // 1024} KB, {int(w * a.scale)}x{int(h * a.scale)})")


if __name__ == "__main__":
    main()
