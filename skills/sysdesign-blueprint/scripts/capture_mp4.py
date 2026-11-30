#!/usr/bin/env python3
"""Capture an animated figure HTML to MP4 (optional; for reviewing motion in chat).

Headless Chromium cannot record video, so each frame is a separate screenshot of
the page with every animation paused and seeked to time t: CSS animations via
document.getAnimations(), SVG SMIL via svg.setCurrentTime(). An <svg
data-smil-offset="S"> starts its SMIL clock S seconds late (make_timelapse.py
uses this so packets start after the build). Frames are joined with ffmpeg.

usage: capture_mp4.py FIGURE.html [-o OUT.mp4] [--seconds 10] [--fps 12] [--scale 1]
                      [--chrome PATH] [--ffmpeg PATH] [--no-sandbox]
"""
import argparse
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from render_png import find_chrome, page_size, screenshot, viewbox  # noqa: E402

SEEK = """<script>
window.addEventListener('load', () => {
  const t = %f;
  for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; }
  for (const s of document.querySelectorAll('svg')) {
    s.pauseAnimations(); s.setCurrentTime(Math.max(0, t - (+s.dataset.smilOffset || 0)));
  }
});
</script>
"""


def find_ffmpeg(explicit=None):
    path = explicit or os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not path:
        sys.exit("no ffmpeg found: install it, set FFMPEG or pass --ffmpeg")
    return path


def capture_frames(html_path, times, frame_dir, scale=1.0, chrome=None, workers=4, sandbox=True):
    """Write frame_0000.png ... for each time in `times`; returns the frame paths."""
    html = html_path.read_text()
    chrome = find_chrome(chrome)
    w, h = page_size(*viewbox(html))
    frame_dir.mkdir(parents=True, exist_ok=True)

    def one(i_t):
        i, t = i_t
        page = html_path.parent / f".frame_{os.getpid()}_{i:04d}.html"
        page.write_text(html.replace("</body>", SEEK % t + "</body>", 1))
        try:
            png = frame_dir / f"frame_{i:04d}.png"
            screenshot(chrome, page, png, w, h, scale, sandbox)
            return png
        finally:
            page.unlink()

    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(one, enumerate(times)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", type=pathlib.Path)
    ap.add_argument("-o", "--out", type=pathlib.Path)
    ap.add_argument("--seconds", type=float, default=10)
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--scale", type=float, default=1)
    ap.add_argument("--chrome")
    ap.add_argument("--no-sandbox", action="store_true", help="only where Chromium's sandbox cannot start")
    ap.add_argument("--ffmpeg")
    a = ap.parse_args()
    out = a.out or a.html.with_suffix(".mp4")
    ffmpeg = find_ffmpeg(a.ffmpeg)
    n = int(a.seconds * a.fps)
    with tempfile.TemporaryDirectory() as tmp:
        capture_frames(a.html, [i / a.fps for i in range(n)], pathlib.Path(tmp), a.scale, a.chrome, sandbox=not a.no_sandbox)
        subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-framerate", str(a.fps), "-i", f"{tmp}/frame_%04d.png",
                        "-vf", "crop=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out)],
                       check=True)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB, {n} frames at {a.fps} fps)")


if __name__ == "__main__":
    main()
