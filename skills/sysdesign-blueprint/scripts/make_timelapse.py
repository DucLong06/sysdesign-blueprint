#!/usr/bin/env python3
"""Turn a figure made by blueprint.py into a fast-forward "how it was drawn" GIF.

Build order: boundaries and lanes -> nodes and people -> arrows (solid ones draw
themselves) -> action labels -> roles and legend -> the animated packets run.
The GIF is made with ffmpeg palettegen/paletteuse.

usage: make_timelapse.py FIGURE.html -o demo.gif [--build 9] [--run 5] [--fps 10]
                         [--width 960] [--chrome PATH] [--ffmpeg PATH] [--no-sandbox]
"""
import argparse
import pathlib
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from capture_mp4 import capture_frames, find_ffmpeg  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
# section comment written by blueprint.py -> build phase (None = keeps its own SMIL animation)
PHASES = [("Boundar", 0), ("Nodes", 1), ("People", 1), ("Bar content", 1), ("Connectors", 2),
          ("labels", 3), ("Roles", 4), ("Legend", 4), ("packet", None), ("pulses", None)]
WEIGHTS = [1.5, 2.5, 2.5, 1.5, 1.0]  # share of the build time per phase
CSS = """<style>
.tl { opacity: 0; animation: tl-in .3s ease-out forwards; }
.tl-draw { opacity: 0; stroke-dasharray: 1; stroke-dashoffset: 1; animation: tl-in .1s forwards, tl-draw .45s ease-in-out forwards; }
@keyframes tl-in { to { opacity: 1; } }
@keyframes tl-draw { to { stroke-dashoffset: 0; } }
</style>
"""


def phase_of(comment):
    return next((p for key, p in PHASES if key in comment), 1)


def timelapse_html(html, build):
    head, rest = html.split('<rect width="100%" height="100%" fill="#f5f5f5"/>', 1)
    body, tail = rest.split("</svg>", 1)
    root = ET.fromstring(f'<g xmlns="{SVG_NS}">{body}</g>', ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    groups = [[] for _ in WEIGHTS]  # per phase: groups of elements revealed together
    # SMIL sections go in one group that appears when the build ends (a packet can sit visible at t=0)
    running = ET.Element(f"{{{SVG_NS}}}g", {"class": "tl", "style": f"animation-delay: {build:.2f}s"})
    out, phase = [], 1
    for el in root:
        if el.tag is ET.Comment:
            phase = phase_of(el.text)
            continue
        if phase is None:
            if not len(running):
                out.append(running)
            running.append(el)
            continue
        out.append(el)
        if el.tag != f"{{{SVG_NS}}}text" or not groups[phase]:
            groups[phase].append([])
        groups[phase][-1].append(el)
    t0 = 0.0
    for gs, weight in zip(groups, WEIGHTS):
        span = build * weight / sum(WEIGHTS)
        for i, g in enumerate(gs):
            delay = t0 + span * i / max(len(gs), 1)
            for el in g:
                solid = el.tag == f"{{{SVG_NS}}}path" and not el.get("stroke-dasharray")
                el.set("class", "tl-draw" if solid else "tl")
                if solid:
                    el.set("pathLength", "1")
                el.set("style", f"animation-delay: {delay:.2f}s")
        t0 += span
    inner = "".join(ET.tostring(el, encoding="unicode") for el in out)
    head = head.replace("</head>", CSS + "</head>", 1).replace("<svg ", f'<svg data-smil-offset="{build}" ', 1)
    return f'{head}<rect width="100%" height="100%" fill="#f5f5f5"/>{inner}</svg>{tail}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", type=pathlib.Path)
    ap.add_argument("-o", "--out", type=pathlib.Path, required=True)
    ap.add_argument("--build", type=float, default=9, help="seconds to draw the figure")
    ap.add_argument("--run", type=float, default=5, help="seconds of packets running afterwards")
    ap.add_argument("--fps", type=int, default=10)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--chrome")
    ap.add_argument("--no-sandbox", action="store_true", help="only where Chromium's sandbox cannot start")
    ap.add_argument("--ffmpeg")
    a = ap.parse_args()
    ffmpeg = find_ffmpeg(a.ffmpeg)
    n = int((a.build + a.run) * a.fps)
    page = a.html.with_name(a.html.stem + ".timelapse.html")
    page.write_text(timelapse_html(a.html.read_text(), a.build))
    with tempfile.TemporaryDirectory() as tmp:
        capture_frames(page, [i / a.fps for i in range(n)], pathlib.Path(tmp), 1, a.chrome, sandbox=not a.no_sandbox)
        scale = f"fps={a.fps},scale={a.width}:-1:flags=lanczos"
        subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-framerate", str(a.fps), "-i", f"{tmp}/frame_%04d.png",
                        "-vf", f"{scale},split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
                        str(a.out)], check=True)
    print(f"wrote {a.out} ({a.out.stat().st_size / 1e6:.2f} MB, {n} frames, {n / a.fps:.1f} s, {a.width}px wide)"
          f"; timelapse page {page}")


if __name__ == "__main__":
    main()
