---
name: sysdesign-blueprint
description: Draw system-design blueprints (architecture overviews with lanes and trust boundaries, data flows, delivery pipelines, closed feedback loops, roadmaps) as editorial HTML/SVG figures rendered to PNG for a README or design doc. Icon-only nodes with real tool logos, arrows labelled with the action they perform, people with their RBAC roles, honest boundaries, and an optional animated packet. Use when someone asks for an architecture diagram, system overview, platform or MLOps/data/CI-CD diagram, pipeline or flow figure, roadmap figure, or wants existing diagrams redrawn in a consistent clean style, or reviewed for crossed labels and invented content.
license: MIT
compatibility: Needs Python 3.10+ with Pillow, a headless Chromium (Chrome/Chromium) for PNG output, and the diagram-design skill (github.com/cathrynlavery/diagram-design, commit 795eec4, folder skills/diagram-design). ffmpeg only for MP4/GIF capture. Fonts load from Google Fonts at render time.
---

# sysdesign-blueprint

Turn a system plan into a set of figures that read as one design: the same paper/ink
skin, the same node and arrow grammar, the same rules on every figure. Every figure
comes from a spec or a generator script, so it can be rebuilt after any change.

Use it for: platform and service architecture, data pipelines (medallion, lakehouse),
CI/CD and supply-chain flows, ML training/serving/drift loops, request paths,
phase roadmaps. Do not use it for charts of numbers, UI mockups or org charts.

## Setup (once per machine)

1. Get the visual grammar this skill builds on. It is not bundled; pin the commit:
   ```bash
   git clone https://github.com/cathrynlavery/diagram-design
   git -C diagram-design checkout 795eec4
   DD=$PWD/diagram-design/skills/diagram-design   # pass as --diagram-design
   ```
   If the diagram-design skill is already installed for your agent, point `DD` at that folder.
2. `python3 -m pip install pillow` and make sure `google-chrome` or `chromium` is on PATH.

## The six rules

Apply them to every figure. Details, palette and spacing: [references/style-rules.md](references/style-rules.md).

1. **Icon-only nodes.** Icon, bold name, mono caption. No card behind a node; colour washes belong to lanes and zones only.
2. **Action-labelled arrows.** Each meaningful edge says what happens (`SIGN DIGEST`, `WRITE IF PASS`). No numbered badges; conditions go into the label.
3. **People are first-class.** Every actor who starts something is drawn, with a role chip. If the system has RBAC/SSO, add a roles panel.
4. **Honest boundaries.** Cluster, trust and network boundaries are dashed frames; what runs outside is drawn outside.
5. **No arrow crosses text.** Labels sit on masking chips; edges route through gutters, never through names or captions.
6. **Draw only what is real.** Nothing unbuilt, no invented numbers, no schedule estimates on a design figure.

## Workflow

1. **Brief.** Collect the plan, the components that really exist, the people and their roles, and the owner's feedback quoted verbatim. The verbatim feedback is the source of truth; restate each piece as a rule you will check.
2. **Pick a layout** per figure from [references/layouts.md](references/layouts.md): lane overview, medallion row, closed loop, delivery spine, roadmap. One idea per figure; the overview links to the detail figures.
3. **Write the spec** (JSON) for `scripts/blueprint.py`:
   - `"layout": "spine"`: a vertical chain; you list nodes, positions are computed, a packet animates the hops.
   - `"layout": "canvas"`: explicit coordinates for lanes, nodes, people, edges, labels, roles panel and legend.
   Start from `examples/face-detect-mlops/specs/` in the repository when it is available. If a figure needs something the spec cannot say, copy `blueprint.py` into a per-figure generator and extend it; keep it self-contained and committed.
4. **Generate and render.**
   ```bash
   python3 scripts/blueprint.py spec.json --diagram-design "$DD" --out out/
   python3 scripts/render_png.py out/<slug>.html -o out/<slug>.png     # 2x, animations stripped
   ```
   Optional motion review: `scripts/capture_mp4.py out/<slug>.html` (MP4) or
   `scripts/make_timelapse.py out/<slug>.html -o demo.gif` (build-up GIF). Both need ffmpeg.
5. **Check.**
   ```bash
   python3 scripts/check_figure.py out/<slug>.html out/<slug>.png --ban '\bRAG\b'
   ```
   It flags white cards, numbered badges, shadows, duration estimates, banned terms
   (`--ban` for each unbuilt component), text off canvas, text on text, and strokes through
   unmasked text. The geometry is estimated, so then open the PNG and look, zoomed in, at
   every place two things meet.
6. **Review loop.** Hand the PNG and the spec to a reviewer (a stronger model or a person) with [references/review-checklist.md](references/review-checklist.md). Every finding becomes a fix or a written decision with its reason. Re-render and re-check after each round.

## People and roles

Patterns for the persona row, role chips, the SSO boundary line and the roles panel:
[references/personas-rbac.md](references/personas-rbac.md).

## Spec cheat sheet

Common keys: `layout`, `slug` (output file name), `title`, `kicker` (eyebrow line), `description` (one sentence, becomes the SVG `<desc>`).

**spine**: `nodes[]` with `icon`, `name`, `caption`, `label` (action on the incoming edge), optional `kind` (`main`, `data`, `support`); `heading`; `frame: {from, label}` (dashed boundary around node `from` to the end); `branches[]: {from, to, out, back}` (dashed side lane that leaves node `from` and rejoins the edge into node `to`); `spine_x`, `gap`, `top`, `width`, `speed`, `dwell`.

**canvas**: `width`, `height`, then any of
`frames[] {x,y,w,h,label}` · `lanes[] {x,y,w,h,label,focal}` · `bars[] {x,y,w,h}` ·
`lines[] {d, style: boundary|bracket}` · `personas[] {x,y,name,role,chip}` ·
`nodes[] {x,y,icon,name,caption,tint,small,stroke}` · `edges[] {d, kind: main|data|loop|loop-dash|support}` ·
`labels[] {x,y,text,orient: h|v,side,color,bg: lane|paper|focal}` · `icons[] {x,y,icon,size}` ·
`texts[] {x,y,text,size,weight,font,color,anchor,spacing}` · `flows[] {color,speed,edges[]}` (animated dots) ·
`roles {title,x,y,items[[role,line1,line2]]}` · `legend {y,items[[kind,text]]}`.

Node x is the icon centre, y its top. An `h` label is centred at x and sits above a horizontal edge at y; a `v` label sits beside a vertical edge at x, centred on y. Edge paths are orthogonal `M/H/V` with `Q` corners of radius 8.

**Icons.** `icon` names a logo in `assets/icons/` (see [assets/icons/ICONS.md](assets/icons/ICONS.md)); any other name is looked up as a stroke icon in diagram-design (`user`, `server`, `bucket`, `file`, `database`, `queue`, `test`, …). Pass `--icons DIR` to use your own logo set. Logos are trademarks of their owners and are used only to identify the tool.
