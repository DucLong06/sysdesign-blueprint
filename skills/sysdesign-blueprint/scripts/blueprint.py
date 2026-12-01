#!/usr/bin/env python3
"""Render a system-design figure (HTML + inline SVG) from a JSON spec.

Two layouts:
  spine   one vertical chain of steps (delivery pipeline, request path). Node
          positions are computed; a travelling packet and arrival pulses animate it.
  canvas  explicit coordinates for everything (lane overviews, medallion rows,
          closed loops, roadmaps). Use it for any figure the spine cannot express.

The paper/ink skin, the HTML template and the stroke icons come from the
diagram-design skill (cathrynlavery/diagram-design, MIT), passed in with
--diagram-design. Tool logos come from --icons (default: this skill's assets/icons).

usage: blueprint.py SPEC.json --diagram-design DIR [--icons DIR] [--out DIR]
"""
import argparse
import base64
import io
import json
import pathlib
import re
import sys
from xml.sax.saxutils import escape

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
PAPER, INK, MUTED, SOFT, ACCENT, LINK = "#f5f5f5", "#2d3142", "#4f5d75", "#5a6580", "#bf4520", "#2e5aa8"
COLORS = {"paper": PAPER, "ink": INK, "muted": MUTED, "soft": SOFT, "accent": ACCENT, "link": LINK}
LABEL_BG = {"paper": PAPER, "lane": "#f1f1f2", "focal": "#f3eeec"}  # paper as seen through a lane wash
SANS, MONO = "'Geist', sans-serif", "'Geist Mono', monospace"

EDGE = {  # kind: stroke, width, marker, dash
    "main": (MUTED, "1.2", "arrow", ""),
    "data": (LINK, "1.2", "arrow-link", ""),
    "loop": (ACCENT, "1.4", "arrow-accent", ""),
    "loop-dash": (ACCENT, "1.1", "arrow-accent", ' stroke-dasharray="4,3"'),
    "support": (MUTED, "1", "arrow", ' stroke-dasharray="4,3"'),
}
LINE = {  # non-arrow strokes: stroke, opacity, dash
    "boundary": (ACCENT, "0.55", ' stroke-dasharray="2,3"'),
    "bracket": ("rgba(45,49,66,0.45)", "1", ""),
}


def col(name):
    return COLORS.get(name, name)


class Kit:
    """Icon sources plus the small SVG primitives every layout shares."""

    def __init__(self, dd_dir, icon_dir):
        self.template = (dd_dir / "assets/template.html").read_text()
        self.icons_md = (dd_dir / "references/primitive-icons.md").read_text()
        self.icon_dir = icon_dir
        self.logos = {}

    def stroke_icon(self, name):
        m = re.search(r"^### %s\n.*?```svg\n<svg[^>]*>(.*?)</svg>" % re.escape(name), self.icons_md, re.S | re.M)
        if not m:
            sys.exit(f"icon '{name}': no {name}.png in {self.icon_dir} and no stroke icon of that name in diagram-design")
        return m.group(1).strip()

    def logo(self, key, x, y, size):
        if key not in self.logos:
            im = debg(Image.open(self.icon_dir / f"{key}.png")).resize((96, 96), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, "PNG", optimize=True)
            self.logos[key] = base64.b64encode(buf.getvalue()).decode()
        return f'\n        <image x="{x:g}" y="{y:g}" width="{size}" height="{size}" href="data:image/png;base64,{self.logos[key]}"/>'

    def icon(self, key, x, y, size, tint=None, force_stroke=False):
        """A tool logo if assets/icons/<key>.png exists, otherwise a diagram-design stroke icon."""
        if not force_stroke and (self.icon_dir / f"{key}.png").exists():
            return self.logo(key, x, y, size)
        return (f'\n        <g transform="translate({x:g} {y:g}) scale({size / 24:g})" fill="none" stroke="{col(tint or "ink")}" '
                f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{self.stroke_icon(key)}</g>')

    def node(self, n):
        """Icon-only node: no card, just icon, bold name and a mono caption."""
        small = n.get("small", False)
        size = 28 if small else 36
        cx, y = n["x"], n["y"]
        s = self.icon(n["icon"], cx - size // 2, y, size, n.get("tint"), n.get("stroke", False))
        ny, cy, fs, cs = (y + 42, y + 53, 9.5, 7.5) if small else (y + 50, y + 62, 11, 8)
        s += (f'\n        <text x="{cx:g}" y="{ny:g}" fill="{INK}" font-size="{fs}" font-weight="600" '
              f'font-family="{SANS}" text-anchor="middle">{escape(n["name"])}</text>')
        if n.get("caption"):
            s += (f'\n        <text x="{cx:g}" y="{cy:g}" fill="{MUTED}" font-size="{cs}" font-family="{MONO}" '
                  f'text-anchor="middle">{escape(n["caption"])}</text>')
        return s

    def persona(self, p):
        """A person with a role chip (the RBAC role or the entry channel)."""
        cx, y, role = p["x"], p["y"], p["role"]
        chip = col(p.get("chip", "accent"))
        s = self.icon("user", cx - 18, y, 36, force_stroke=True)
        s += (f'\n        <text x="{cx:g}" y="{y + 50:g}" fill="{INK}" font-size="11" font-weight="600" font-family="{SANS}" '
              f'text-anchor="middle">{escape(p["name"])}</text>')
        w = int((len(role) * 5.0 + 14 + 3) // 4 * 4)
        s += (f'\n        <rect x="{cx - w / 2:g}" y="{y + 56:g}" width="{w}" height="13" rx="2" fill="none" '
              f'stroke="{chip}" stroke-opacity="0.55" stroke-width="0.8"/>')
        s += (f'\n        <text x="{cx:g}" y="{y + 65.5:g}" fill="{chip}" font-size="8" font-family="{MONO}" '
              f'text-anchor="middle">{escape(role)}</text>')
        return s


def debg(im):
    """Make the border-connected near-white background of a logo transparent."""
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    seen = set()
    stack = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while stack:
        x, y = stack.pop()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h):
            continue
        q = px[x, y]
        if not (q[3] > 0 and min(q[:3]) >= 240):
            continue
        seen.add((x, y))
        px[x, y] = (255, 255, 255, 0)
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return im


def edge(d, kind="main", marker=True):
    stroke, width, mk, dash = EDGE[kind]
    m = f' marker-end="url(#{mk})"' if marker else ""
    return f'\n        <path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}"{dash}{m}/>'


def label_w(text):
    return int((len(text) * 5.6 + 12 + 3) // 4 * 4)


def label(lb):
    """Action label on a masking chip. orient h: centred above a horizontal edge at
    y; orient v: beside a vertical edge at x, centred on y."""
    text, color, bg = lb["text"], col(lb.get("color", "muted")), LABEL_BG.get(lb.get("bg", "lane"), lb.get("bg"))
    w = label_w(text)
    if lb.get("orient", "v") == "h":
        x, ty = lb["x"] - w / 2, lb["y"] - 20
    else:
        x = lb["x"] + lb.get("gap", 8) if lb.get("side", "right") == "right" else lb["x"] - lb.get("gap", 8) - w
        ty = lb["y"] - 6
    return f'''
        <rect x="{x:g}" y="{ty:g}" width="{w}" height="12" rx="2" fill="{bg}"/>
        <text class="edge-label" x="{x + w / 2:g}" y="{ty + 9:g}" fill="{color}" font-size="8" font-family="{MONO}" text-anchor="middle" letter-spacing="0.08em">{escape(text)}</text>'''


def text(t):
    font = MONO if t.get("font", "sans") == "mono" else SANS
    extra = f' font-weight="{t["weight"]}"' if "weight" in t else ""
    extra += f' text-anchor="{t["anchor"]}"' if "anchor" in t else ""
    extra += f' letter-spacing="{t["spacing"]}"' if "spacing" in t else ""
    return (f'\n        <text x="{t["x"]:g}" y="{t["y"]:g}" fill="{col(t.get("color", "ink"))}" font-size="{t.get("size", 9)}" '
            f'font-family="{font}"{extra}>{escape(t["text"])}</text>')


def frame(x, y, w, h, caption):
    """Dashed boundary (cluster, trust zone, network) with its caption inside the bottom-left corner."""
    return f'''
        <rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="10" fill="none" stroke="rgba(45,49,66,0.34)" stroke-width="1" stroke-dasharray="7,5"/>
        <text x="{x + 16:g}" y="{y + h - 12:g}" fill="{SOFT}" font-size="8" font-weight="600" font-family="{MONO}" letter-spacing="0.14em">{escape(caption)}</text>'''


def lane(z):
    fill, stroke, tcol = "rgba(45,49,66,0.02)", "rgba(45,49,66,0.14)", SOFT
    if z.get("focal"):
        fill, stroke, tcol = "rgba(191,69,32,0.04)", "rgba(191,69,32,0.40)", ACCENT
    x, y, w, h = z["x"], z["y"], z["w"], z["h"]
    return f'''
        <rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="0.8"/>
        <text x="{x + 12:g}" y="{y + h - 10:g}" fill="{tcol}" font-size="8" font-weight="600" font-family="{MONO}" letter-spacing="0.14em">{escape(z["label"])}</text>'''


# ------------------------------------------------------------------ packet animation helpers
PATH_CMD = r"([MHVLQa])\s*((?:-?[\d.]+[, ]+)*-?[\d.]+)"


def path_len(d):
    """Rough length of an orthogonal path (Q curves approximated by chord * 1.08)."""
    total, cx, cy = 0.0, None, None
    for cmd, vals in re.findall(PATH_CMD, d):
        nums = [float(v) for v in re.split(r"[ ,]+", vals.strip())]
        if cmd == "M":
            cx, cy = nums[:2]
        elif cmd == "H":
            total += abs(nums[0] - cx); cx = nums[0]
        elif cmd == "V":
            total += abs(nums[0] - cy); cy = nums[0]
        elif cmd in "QL":
            total += (1.08 if cmd == "Q" else 1) * ((nums[-2] - cx) ** 2 + (nums[-1] - cy) ** 2) ** .5
            cx, cy = nums[-2], nums[-1]
        elif cmd == "a":
            total += 16; cx += nums[-2]; cy += nums[-1]
    return total


def rel_path(d):
    """animateMotion is additive to the element position, so shift the path to start at 0,0."""
    x0, y0 = (float(v) for v in re.match(r"^\s*M\s*([\d.-]+)[ ,]+([\d.-]+)", d).groups())
    out = []
    for cmd, vals in re.findall(PATH_CMD, d):
        nums = [float(v) for v in re.split(r"[ ,]+", vals.strip())]
        if cmd == "H":
            nums = [nums[0] - x0]
        elif cmd == "V":
            nums = [nums[0] - y0]
        elif cmd != "a":
            nums = [v - (y0 if i % 2 else x0) for i, v in enumerate(nums)]
        out.append(cmd + " " + " ".join(f"{v:g}" for v in nums))
    return x0, y0, " ".join(out)


def packet(d, t0, t1, T, shape):
    """shape(x, y) returns the opening tag of the moving element, e.g. '<circle ...>'."""
    x0, y0, d_rel = rel_path(d)
    timing = f'keyTimes="0;{t0:.4f};{t1:.4f}" dur="{T:.2f}s" repeatCount="indefinite"'
    motion = (f'<animateMotion calcMode="linear" keyPoints="0;0;1" {timing} path="{d_rel}"/>'
              f'<animate attributeName="opacity" calcMode="discrete" values="0;1;0" {timing}/>')
    tag = shape(x0, y0)
    name = re.match(r"<(\w+)", tag).group(1)
    return f"\n        {tag}{motion}</{name}>"


# ------------------------------------------------------------------ layouts
def build_spine(spec, kit):
    """Vertical chain: node i+1 sits `gap` below node i on x = spine_x; edge i carries node i+1's label."""
    cx, gap, top = spec.get("spine_x", 340), spec.get("gap", 130), spec.get("top", 120)
    nodes = spec["nodes"]
    ys = [top + i * gap for i in range(len(nodes))]
    W = spec.get("width", 760)
    Z, E, N, L, HALOS, PACKETS = "", "", "", "", "", ""
    if spec.get("heading"):
        Z += text({"x": cx - 204, "y": top - 20, "text": spec["heading"], "color": "soft", "size": 8,
                   "weight": 600, "font": "mono", "spacing": "0.14em"})
    H = ys[-1] + 120
    if spec.get("frame"):
        f = spec["frame"]
        fy = ys[f["from"]] - 55
        Z += frame(cx - 220, fy, 520, ys[-1] + 145 - fy, f["label"])
        H = ys[-1] + 175
    for b in spec.get("branches", []):
        bx, y0, yb = cx + 228, ys[b["from"]] + 20, ys[b["to"] - 1] + 81
        E += edge(f"M {cx + 40},{y0} H {bx - 8} Q {bx},{y0} {bx},{y0 + 8} V {yb - 8} Q {bx},{yb} {bx - 8},{yb} H {cx + 40}", "support")
        out_end = ys[spec["frame"]["from"]] - 55 if spec.get("frame") and spec["frame"]["from"] > b["from"] else yb
        if b.get("out"):
            L += label({"x": bx, "y": (y0 + out_end) / 2, "text": b["out"], "bg": "paper", "gap": 12})
        if b.get("back"):
            L += label({"x": cx + 96, "y": yb - 12, "text": b["back"], "bg": "paper", "gap": 12})
    chain = []
    for i, (n, y) in enumerate(zip(nodes, ys)):
        N += kit.node({**n, "x": cx, "y": y})
        if i:
            d = f"M {cx},{ys[i - 1] + 78} V {y - 10}"
            E += edge(d, n.get("kind", "main"))
            chain.append(d)
            if n.get("label"):
                L += label({"x": cx, "y": (ys[i - 1] + 78 + y - 10) / 2, "text": n["label"], "bg": "paper", "gap": 12})
    # one packet hops the chain and dwells in each tool; the tool pulses when it arrives
    speed, dwell = spec.get("speed", 95.0), spec.get("dwell", 0.85)
    durs = [path_len(d) / speed for d in chain]
    T = sum(durs) + dwell * len(durs) + 1.2
    t = 0.0
    for d, dur, y in zip(chain, durs, ys[1:]):
        PACKETS += packet(d, t / T, min((t + dur) / T, 0.999), T,
                          lambda x, y_: f'<rect x="{x - 5:g}" y="{y_ - 5:g}" width="10" height="10" rx="2" fill="{MUTED}" opacity="0">')
        t += dur
        a = t / T
        HALOS += f'''
        <circle cx="{cx}" cy="{y + 18}" r="25" fill="none" stroke="{ACCENT}" stroke-opacity="0" stroke-width="1.6">
            <animate attributeName="stroke-opacity" calcMode="discrete" values="0;0.55;0" keyTimes="0;{a:.4f};{min(a + 0.06, 0.9999):.4f}" dur="{T:.2f}s" repeatCount="indefinite"/>
        </circle>'''
        t += dwell
    sections = [("Boundaries", Z), ("Connectors", E), ("Nodes", N), ("Action labels", L),
                ("Arrival pulses", HALOS), ("Travelling packet", PACKETS)]
    return W, H, sections, f"{len(nodes)} nodes, cycle {T:.2f}s"


def build_canvas(spec, kit):
    W, H = spec["width"], spec["height"]
    Z = "".join(frame(f["x"], f["y"], f["w"], f["h"], f["label"]) for f in spec.get("frames", []))
    Z += "".join(lane(z) for z in spec.get("lanes", []))
    Z += "".join(f'\n        <rect x="{b["x"]:g}" y="{b["y"]:g}" width="{b["w"]:g}" height="{b["h"]:g}" rx="8" '
                 f'fill="rgba(45,49,66,0.05)" stroke="rgba(45,49,66,0.30)" stroke-width="1"/>' for b in spec.get("bars", []))
    for ln in spec.get("lines", []):
        stroke, op, dash = LINE[ln.get("style", "bracket")]
        Z += f'\n        <path d="{ln["d"]}" fill="none" stroke="{stroke}" stroke-opacity="{op}" stroke-width="1"{dash}/>'
    E = "".join(edge(e["d"], e.get("kind", "main")) for e in spec.get("edges", []))
    L = "".join(label(lb) for lb in spec.get("labels", []))
    N = "".join(kit.persona(p) for p in spec.get("personas", []))
    N += "".join(kit.node(n) for n in spec.get("nodes", []))
    B = "".join(kit.icon(i["icon"], i["x"], i["y"], i.get("size", 28)) for i in spec.get("icons", []))
    B += "".join(text(t) for t in spec.get("texts", []))
    FL = ""
    for f in spec.get("flows", []):  # a dot travels each listed edge in turn
        lens = [path_len(d) for d in f["edges"]]
        T = sum(lens) / f.get("speed", 70) + 1.4
        cum = 0.0
        for d, ln in zip(f["edges"], lens):
            dur = ln / f.get("speed", 70)
            c = col(f.get("color", "muted"))
            FL += packet(d, cum / T, min((cum + dur) / T, 0.999), T,
                         lambda x, y, c=c: f'<circle r="3" cx="{x:g}" cy="{y:g}" fill="{c}" opacity="0">')
            cum += dur
    R = ""
    if spec.get("roles"):
        r = spec["roles"]
        R += text({"x": r["x"], "y": r["y"], "text": r["title"], "color": "muted", "size": 8, "weight": 600,
                   "font": "mono", "spacing": "0.18em"})
        for i, (role, l1, l2) in enumerate(r["items"]):
            x = r["x"] + i * r.get("col_w", 256)
            R += f'\n        <line x1="{x}" y1="{r["y"] + 12}" x2="{x + r.get("col_w", 256) - 24}" y2="{r["y"] + 12}" stroke="rgba(191,69,32,0.45)" stroke-width="1"/>'
            R += text({"x": x, "y": r["y"] + 30, "text": role, "color": "accent", "size": 10, "weight": 600, "font": "mono"})
            R += text({"x": x, "y": r["y"] + 46, "text": l1, "size": 9.5})
            R += text({"x": x, "y": r["y"] + 60, "text": l2, "color": "muted", "size": 9.5})
    G = ""
    if spec.get("legend"):
        y = spec["legend"]["y"]
        G += f'\n        <line x1="32" y1="{y}" x2="{W - 32}" y2="{y}" stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>'
        G += text({"x": 32, "y": y + 16, "text": "LEGEND", "color": "muted", "size": 8, "font": "mono", "spacing": "0.18em"})
        x = 32
        for kind, txt in spec["legend"]["items"]:
            if kind in LINE:
                stroke, op, dash = LINE[kind]
                G += f'\n        <line x1="{x}" y1="{y + 38}" x2="{x + 28}" y2="{y + 38}" stroke="{stroke}" stroke-opacity="{op}" stroke-width="1"{dash}/>'
            else:
                stroke, width, mk, dash = EDGE[kind]
                G += f'\n        <line x1="{x}" y1="{y + 38}" x2="{x + 28}" y2="{y + 38}" stroke="{stroke}" stroke-width="{width}"{dash} marker-end="url(#{mk})"/>'
            G += text({"x": x + 36, "y": y + 41, "text": txt, "color": "muted"})
            x = int((x + 36 + len(txt) * 5.4 + 32 + 3) // 4 * 4)
    sections = [("Boundaries, lanes, bars", Z), ("Connectors", E), ("Action labels", L),
                ("People and tools (icon only)", N), ("Bar content", B), ("Animated packets", FL),
                ("Roles", R), ("Legend", G)]
    n_nodes = len(spec.get("nodes", [])) + len(spec.get("personas", []))
    return W, H, sections, f"{n_nodes} nodes, {len(spec.get('edges', []))} edges"


def fill_template(template, spec, W, H, sections):
    slug, title = spec["slug"], spec["title"]
    body = "".join(f"\n\n        <!-- {name} -->{markup}" for name, markup in sections if markup)
    html = template
    html = html.replace("<title>Diagram</title>", f"<title>{escape(title)}</title>")
    html = html.replace("[Type] · Diagram Design", escape(spec.get("kicker", "")))
    html = html.replace("<h1>[Diagram title]</h1>", f"<h1>{escape(title)}</h1>")
    html = html.replace("[diagram-slug]", slug)
    html = html.replace(f'<title id="{slug}-title">[Diagram title]</title>', f'<title id="{slug}-title">{escape(title)}</title>')
    html = html.replace("[One sentence describing what the diagram shows]", escape(spec["description"]))
    html = html.replace('viewBox="0 0 960 600"', f'viewBox="0 0 {W} {H}"')
    html = html.replace("min-width: 960px", f"min-width: {W}px")
    html = html.replace(".frame { max-width: 1200px; width: 100%; }", f".frame {{ max-width: {W}px; width: 100%; }}")
    html = re.sub(r"\n\s*<!-- Replace \[diagram-slug\].*?-->", "", html)
    html = re.sub(r"\n\s*<!-- OPTIONAL: dot-pattern.*?-->\s*<!--.*?-->", "", html, flags=re.S)
    html = re.sub(r"\n\s*<!-- <rect width=\"100%\" height=\"100%\" fill=\"url\(#dots\)\".*?-->", "", html)
    marker = "<!-- Draw arrows first, then nodes. Replace with your content. -->"
    if marker not in html:
        sys.exit("diagram-design template changed: content marker not found (use commit 795eec4)")
    return html.replace(marker, body.strip("\n"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=pathlib.Path)
    ap.add_argument("--diagram-design", type=pathlib.Path, required=True,
                    help="the skills/diagram-design folder of cathrynlavery/diagram-design")
    ap.add_argument("--icons", type=pathlib.Path, default=HERE.parent / "assets/icons")
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("out"))
    a = ap.parse_args()
    spec = json.loads(a.spec.read_text())
    kit = Kit(a.diagram_design, a.icons)
    build = {"spine": build_spine, "canvas": build_canvas}[spec.get("layout", "canvas")]
    W, H, sections, summary = build(spec, kit)
    a.out.mkdir(parents=True, exist_ok=True)
    dst = a.out / f"{spec['slug']}.html"
    html = fill_template(kit.template, spec, W, H, sections)
    dst.write_text(html)
    print(f"wrote {dst} {len(html) // 1024} KB, {W}x{H}, {summary}, {len(kit.logos)} logos")


if __name__ == "__main__":
    main()
