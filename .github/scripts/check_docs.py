#!/usr/bin/env python3
"""README.md and README.vi.md stay in step: same number of headings at each level,
the same set of images, and every relative link or anchor in the Markdown files resolves."""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
FENCE = re.compile(r"^```.*?^```", re.S | re.M)


def prose(md):
    return FENCE.sub("", md)


def headings(md):
    return re.findall(r"^(#{1,6}) (.+)$", prose(md), re.M)


def slug(title):
    """GitHub heading anchor: lower case, punctuation dropped, spaces to dashes."""
    title = re.sub(r"[`*_]", "", title).strip().lower()
    return re.sub(r"[^\w\- ]", "", title).replace(" ", "-")


def links(md):
    return re.findall(r"!?\[[^\]]*\]\(([^)\s]+)\)", prose(md))


def main():
    errors = []
    en, vi = (ROOT / "README.md").read_text(), (ROOT / "README.vi.md").read_text()
    he, hv = headings(en), headings(vi)
    for level in sorted({h for h, _ in he + hv}):
        ne, nv = sum(h == level for h, _ in he), sum(h == level for h, _ in hv)
        if ne != nv:
            errors.append(f"heading level {len(level)}: README.md has {ne}, README.vi.md has {nv}")
    ie = sorted(u for u in links(en) if re.search(r"\.(png|gif|jpe?g|svg)$", u))
    iv = sorted(u for u in links(vi) if re.search(r"\.(png|gif|jpe?g|svg)$", u))
    if ie != iv:
        errors.append(f"image sets differ: only EN {sorted(set(ie) - set(iv))}, only VI {sorted(set(iv) - set(ie))}")
    files = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "node_modules" not in p.parts]
    for md in files:
        text = md.read_text()
        anchors = {slug(t) for _, t in headings(text)}
        for url in links(text):
            if re.match(r"[a-z]+:", url):
                continue
            path, _, anchor = url.partition("#")
            target = (md.parent / path).resolve() if path else md
            if not target.exists():
                errors.append(f"{md.relative_to(ROOT)}: broken link {url}")
            elif anchor and target.suffix == ".md":
                if anchor not in {slug(t) for _, t in headings(target.read_text())} if path else anchor not in anchors:
                    errors.append(f"{md.relative_to(ROOT)}: missing anchor {url}")
    print(f"headings EN {len(he)} / VI {len(hv)}, images {len(ie)}, markdown files {len(files)}")
    for e in errors:
        print("ERROR", e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
