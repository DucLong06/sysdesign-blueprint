#!/usr/bin/env python3
"""Check a figure before it ships.

HTML/SVG input:
  content   banned patterns (--ban REGEX, repeatable), white cards behind icons,
            numbered step badges, drop-shadow filters, day/week estimates
  geometry  text outside the canvas, text overlapping text, edges or lines
            running through text that is not sitting on a masking chip
PNG input:
  the file opens, is at least --min-width wide and is not blank

Text extents are estimated from font size and character count, so treat a
geometry finding as "look here", then confirm on the rendered PNG.

usage: check_figure.py FILE [FILE ...] [--ban REGEX ...] [--allow-estimates]
exit 1 if any finding.
"""
import argparse
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

NUMBERED = re.compile(r"^\(?\d{1,2}[a-z]?\)?$")
ESTIMATE = re.compile(r"\b\d+(\.\d+)?\s?(d|days?|wk|weeks?|working days)\b", re.I)
WHITE = {"#fff", "#ffffff", "white", "rgb(255,255,255)"}


def tag(el):
    return el.tag.rsplit("}", 1)[-1]


def num(v, default=0.0):
    try:
        return float(re.match(r"-?[\d.]+", str(v)).group(0))
    except (AttributeError, ValueError):
        return default


def text_box(el):
    """Estimated (x0, y0, x1, y1) of an SVG <text> from its anchor, size and length."""
    s = "".join(el.itertext())
    fs = num(el.get("font-size"), 10)
    mono = "mono" in (el.get("font-family") or "").lower()
    spacing = el.get("letter-spacing") or "0"
    sp = num(spacing) * (fs if spacing.endswith("em") else 1)
    w = len(s) * (fs * (0.6 if mono else 0.56) + sp)
    x, y = num(el.get("x")), num(el.get("y"))
    anchor = el.get("text-anchor", "start")
    x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
    return (x0, y - 0.72 * fs, x0 + w, y + 0.18 * fs), s


def segments(d):
    """Straight segments of an M/H/V/L/Q/a path (curves reduced to their chord)."""
    out, cx, cy = [], 0.0, 0.0
    for cmd, vals in re.findall(r"([MmHhVvLlQqAa])\s*([^MmHhVvLlQqAaZz]*)", d):
        n = [float(v) for v in re.findall(r"-?[\d.]+", vals)]
        if cmd in "Mm":
            cx, cy = (n[0], n[1]) if cmd == "M" else (cx + n[0], cy + n[1])
            continue
        if cmd == "H": nx, ny = n[-1], cy
        elif cmd == "h": nx, ny = cx + n[-1], cy
        elif cmd == "V": nx, ny = cx, n[-1]
        elif cmd == "v": nx, ny = cx, cy + n[-1]
        elif cmd in "LQA": nx, ny = n[-2], n[-1]
        else: nx, ny = cx + n[-2], cy + n[-1]
        out.append((cx, cy, nx, ny))
        cx, cy = nx, ny
    return out


def hits(seg, box, pad=1.0):
    """Does a segment pass through the box (shrunk by pad)? Liang-Barsky clip."""
    x0, y0, x1, y1 = box[0] + pad, box[1] + pad, box[2] - pad, box[3] - pad
    ax, ay, bx, by = seg
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, ax - x0), (dx, x1 - ax), (-dy, ay - y0), (dy, y1 - ay)):
        if p == 0:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return True


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def check_svg(svg_text, bans, allow_estimates):
    found = []
    raw = re.sub(r'href="data:[^"]*"', 'href=""', svg_text)  # base64 logos can't match anything useful
    for b in bans:
        for m in re.finditer(b, raw, re.I):
            found.append(f"banned /{b}/: ...{raw[max(0, m.start() - 30):m.end() + 30]}...")
    root = ET.fromstring(svg_text)
    vb = [float(v) for v in root.get("viewBox", "0 0 0 0").split()]
    W, H = vb[2], vb[3]
    parent = {c: p for p in root.iter() for c in p}

    def in_icon(el):  # strokes drawn inside a stroke icon are not edges
        while el in parent:
            el = parent[el]
            if el.get("aria-hidden") == "true":
                return True
        return False

    texts, strokes = [], []
    for p in root.iter():
        kids = list(p)
        for i, el in enumerate(kids):
            t = tag(el)
            if t == "rect" and (el.get("fill") or "").replace(" ", "").lower() in WHITE \
                    and el.get("width") not in ("100%",):
                found.append(f"white card rect at {el.get('x')},{el.get('y')} (rule 1: icon-only nodes)")
            if el.get("filter") or t == "filter":
                found.append("filter/drop shadow found (flat editorial style has none)")
            if t == "circle" and not in_icon(el) and not any(tag(c).startswith("animate") for c in el.iter()):
                found.append(f"static circle at {el.get('cx')},{el.get('cy')} (numbered badge? rule 2)")
            if t == "text":
                box, s = text_box(el)
                if NUMBERED.match(s.strip()):
                    found.append(f"numbered step text '{s}' (rule 2: write the action instead)")
                if not allow_estimates and ESTIMATE.search(s):
                    found.append(f"duration estimate '{s}' (rule 6: no invented numbers)")
                prev = kids[i - 1] if i else None
                masked = (prev is not None and tag(prev) == "rect" and (prev.get("fill") or "none") != "none"
                          and overlap(box, (num(prev.get("x")), num(prev.get("y")),
                                            num(prev.get("x")) + num(prev.get("width")),
                                            num(prev.get("y")) + num(prev.get("height")))))
                texts.append((box, s, masked))
            if t in ("path", "line") and not in_icon(el):
                d = el.get("d") or f"M {el.get('x1')},{el.get('y1')} L {el.get('x2')},{el.get('y2')}"
                strokes.append((segments(d), d))
    for box, s, _ in texts:
        if box[0] < -1 or box[1] < -1 or box[2] > W + 1 or box[3] > H + 1:
            found.append(f"text off canvas: '{s}' {tuple(round(v) for v in box)} vs {W:g}x{H:g}")
    for i, (a, sa, _) in enumerate(texts):
        for b, sb, _ in texts[i + 1:]:
            if overlap(a, b):
                found.append(f"text overlaps text: '{sa}' / '{sb}'")
    for segs, d in strokes:
        for box, s, masked in texts:
            if not masked and any(hits(sg, box) for sg in segs):
                found.append(f"stroke crosses text '{s}': {d[:60]}")
    return found


def check_png(path, min_width):
    from PIL import Image, ImageStat
    im = Image.open(path)
    im.load()
    found = []
    if im.width < min_width:
        found.append(f"{im.width}px wide, below --min-width {min_width}")
    if max(ImageStat.Stat(im.convert("L")).stddev) < 2:
        found.append("image is blank")
    return found, f"{im.width}x{im.height}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=pathlib.Path)
    ap.add_argument("--ban", action="append", default=[], help="regex that must not appear (e.g. an unbuilt component)")
    ap.add_argument("--allow-estimates", action="store_true", help="allow day/week numbers (a dated schedule)")
    ap.add_argument("--min-width", type=int, default=1200, help="PNG: minimum width in px (2x render)")
    a = ap.parse_args()
    bad = 0
    for f in a.files:
        if f.suffix.lower() == ".png":
            found, info = check_png(f, a.min_width)
        else:
            m = re.search(r"<svg\b.*?</svg>", f.read_text(), re.S)
            if not m:
                found, info = ["no <svg> element"], ""
            else:
                found = check_svg(m.group(0), a.ban, a.allow_estimates)
                info = f"{len(re.findall(r'<text', m.group(0)))} texts"
        bad += bool(found)
        print(f"{'FAIL' if found else 'ok  '} {f} {info}" + "".join(f"\n     - {x}" for x in found))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
