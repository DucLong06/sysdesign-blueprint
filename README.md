**English** · [Tiếng Việt](README.vi.md)

# sysdesign-blueprint

**An agent skill that draws system-design blueprints: architecture overviews, data flows, delivery pipelines and roadmaps, as clean editorial figures you can drop straight into a README.**

It runs on any agent that reads the open [`SKILL.md` format](https://agentskills.io): Claude Code, OpenCode, pi, Codex, Hermes Agent and others. You describe the system; the agent writes a spec or a small generator, renders HTML and PNG, checks the figure, and revises it from your feedback.

![Timelapse: the system overview drawn lane by lane, then nodes, arrows, labels and running packets](examples/demo.gif)

> **Status:** 0.1, the first release. Install from GitHub (clone or release zip). The npm package is prepared but not published yet.

---

## Demo: a face-detection MLOps platform, end to end

Every figure below was drawn by an agent following this skill, for the public project [**face-detection-ml-system**](https://github.com/DucLong06/face-detection-ml-system). They show that project's v3 plan: a local-first MLOps stack (single-node k3s, lakehouse, GPU training, KServe canary, drift-triggered retraining) built around a YOLO face detector.

The input was a written plan plus a few rounds of plain-language feedback from the project owner. The output is five figures, the design set for that plan. Figures 1 and 4 can be rebuilt from the specs in [`examples/face-detect-mlops/specs`](examples/face-detect-mlops/specs) with the skill's own generator; the animation above is made from figure 1 by `make_timelapse.py`.

### 1. System overview: people, roles and the closed loop

![System overview](examples/face-detect-mlops/01-system-overview.png)

Five lanes. Delivery CI/CD sits outside the cluster. Data lakehouse, Train (GPU), Serving (CPU) and Observe + drift loop sit inside a dashed *single-node k3s cluster* boundary. A persona row across the top gives each person a role chip and an action arrow into their entry point (`OPEN PR`, `SCHEDULE INGEST`, `LAUNCH TRAINING`, `POST IMAGE`, `VIEW DASHBOARDS`, `APPROVE PROMOTE`). One orchestration bar shows what Argo Workflows actually drives. The **Keycloak roles** panel at the bottom makes the permission model explicit.

### 2. Data medallion: Bronze → Silver → Gold, versioned and gated

![Data medallion](examples/face-detect-mlops/02-data-medallion.png)

A single left-to-right row. The quality gates sit on the transforms themselves (`WRITE IF PASS`), so the reader sees *where* data is validated, not just that it is. Gold fans out on one bus to its three consumers: training, the drift reference and SQL time-travel.

### 3. Drift → retrain → canary: a closed loop with a human gate

![Drift, retrain, canary](examples/face-detect-mlops/03-drift-retrain-canary.png)

The most complex figure of the set. It shows traffic split 95/5 between stable and candidate, an hourly drift job, and an alert that fires a retrain workflow. Retraining runs as two rows of single-icon steps, each arrow named by what it does (`IF BETTER`, `REGISTER @CHALLENGER`, `ROLL OUT 5%`). The promotion step is a **person** (`SUSPEND FOR REVIEW`, `APPROVE`), not a box.

### 4. Delivery flow: from push to a signed workload

![Delivery flow](examples/face-detect-mlops/04-delivery-flow.png)

One vertical spine: `OPEN PR` → `RUN CI` → `SCAN IMAGE` → `PUSH IF CLEAN` → `SIGN DIGEST` → `PULL MANIFESTS` → `APPLY MANIFESTS` → `ADMIT SIGNED ONLY`. A dashed side branch shows the image pull and the signature check at admission. The HTML version animates a packet travelling hop by hop, with a pulse on each tool it reaches.

### 5. Roadmap: nine phases to a closed loop

![Roadmap](examples/face-detect-mlops/05-roadmap.png)

Phases as icons. Each arrow is labelled with the hand-off the phase delivers (`CLUSTER UP`, `GOLD READY`, `MODEL SIGNED`, `LOOP CLOSED`), and optional exercises hang below on dashed `OPT IN` arrows. The figure deliberately shows **no day estimates**, because it is meant to be the permanent design and not a schedule.

### The prompt behind it

The agent started from the project plan and this kind of request (paraphrased from the real feedback rounds):

> Draw the system overview for this plan. Cards should be transparent, icon only. Connect components clearly and write the *action* on each arrow instead of step numbers. It is not only developers: data scientists start training, so show every person and their Keycloak role. Leave RAG out, since it is not built. Arrows must never cross text.

The skill turns feedback like this into hard rules and applies them to every later figure, so the five drawings stay one consistent set.

---

## What the skill encodes

**Style rules** (checked before every render):

1. **Icon-only nodes.** No card backgrounds behind icons, just icon, bold name and a mono caption. Background colour is allowed only on zones and lanes.
2. **Action-labelled arrows.** Every meaningful edge says what happens (`SIGN DIGEST`, `WRITE IF PASS`). There are no numbered badges, and conditions go in the label.
3. **People are first-class.** Personas carry role chips. If the system has RBAC/SSO, a roles panel says who can do what.
4. **Boundaries are honest.** Cluster, trust and network boundaries are dashed frames, and things outside them are drawn outside.
5. **No arrow crosses text.** Labels sit on masking backgrounds and edges route through gutters, never through captions or node names.
6. **Draw only what is real.** Unbuilt components and invented numbers stay off the figure. The figure is a design, not a sales slide.

**Workflow:**

1. **Brief:** collect the plan, the components, the people and their roles, plus the owner's verbatim feedback as the source of truth.
2. **Generate:** write a JSON spec for `blueprint.py` (or a self-contained generator for unusual figures), so a figure is always reproducible.
3. **Render:** take a headless-Chromium screenshot at 2x to PNG for the README. Animated HTML is optional and can be captured to MP4 or a GIF.
4. **Check:** `check_figure.py` greps for banned content and estimates geometry (text off canvas, text on text, lines through text); then the PNG is inspected zoomed in.
5. **Review loop:** hand the figure to a reviewer (a stronger model or a human) with the review checklist. Every finding becomes a fix or a written decision.

---

## Install

The skill is the folder [`skills/sysdesign-blueprint`](skills/sysdesign-blueprint). Put it (copy or symlink) into the skills folder of your agent:

| Agent | Skills folder |
|---|---|
| Claude Code | `~/.claude/skills/` (or `.claude/skills/` inside a project) |
| OpenCode | `~/.agents/skills/` (OpenCode also reads `~/.config/opencode/skills/`) |
| pi | `~/.agents/skills/` |
| Codex | `~/.agents/skills/` (older Codex versions read `~/.codex/skills/`) |
| Hermes Agent | `~/.hermes/skills/` |

### From a clone

```bash
git clone https://github.com/DucLong06/sysdesign-blueprint
mkdir -p ~/.claude/skills
ln -s "$PWD/sysdesign-blueprint/skills/sysdesign-blueprint" ~/.claude/skills/sysdesign-blueprint
```

Swap `~/.claude/skills` for the folder of your agent from the table.

### From a GitHub Release zip

Each release has `sysdesign-blueprint-<tag>.zip` and `SHA256SUMS`:

```bash
TAG=v0.1.0
curl -LO https://github.com/DucLong06/sysdesign-blueprint/releases/download/$TAG/sysdesign-blueprint-$TAG.zip
curl -LO https://github.com/DucLong06/sysdesign-blueprint/releases/download/$TAG/SHA256SUMS
sha256sum -c SHA256SUMS
unzip sysdesign-blueprint-$TAG.zip -d ~/.claude/skills    # creates ~/.claude/skills/sysdesign-blueprint
```

### With npm (after the package is published)

The repository is laid out as an npm skill package (one skill under `skills/<name>/`, keyword `agent-skill`), but it is **not on npm yet**. Once it is published:

```bash
npm install --prefix "$HOME/.cache/sysdesign-blueprint" sysdesign-blueprint
cp -r "$HOME/.cache/sysdesign-blueprint/node_modules/sysdesign-blueprint/skills/sysdesign-blueprint" ~/.claude/skills/
```

### Requirements

- Python 3.10+ with Pillow (`python3 -m pip install pillow`)
- Google Chrome or Chromium on `PATH` (headless, for PNG)
- The [diagram-design](https://github.com/cathrynlavery/diagram-design) skill at commit `795eec4` (see [Built on](#built-on))
- ffmpeg, only for MP4 and GIF capture

## Usage

Ask your agent for a figure, for example: *"Use sysdesign-blueprint to draw the system overview of this repo's architecture, with every user role."* The agent follows [`SKILL.md`](skills/sysdesign-blueprint/SKILL.md).

You can also run the scripts yourself. To rebuild the demo figures:

```bash
git clone https://github.com/cathrynlavery/diagram-design
git -C diagram-design checkout 795eec4
DD=diagram-design/skills/diagram-design
S=skills/sysdesign-blueprint/scripts

python3 $S/blueprint.py examples/face-detect-mlops/specs/04-delivery-flow.json --diagram-design $DD --out out
python3 $S/render_png.py out/delivery-flow.html                 # out/delivery-flow.png, 2x
python3 $S/check_figure.py out/delivery-flow.html out/delivery-flow.png

python3 $S/blueprint.py examples/face-detect-mlops/specs/01-system-overview.json --diagram-design $DD --out out
python3 $S/make_timelapse.py out/system-overview.html -o out/demo.gif   # needs ffmpeg
```

| Script | What it does |
|---|---|
| `blueprint.py` | JSON spec → HTML with inline SVG. Layouts: `spine` (computed vertical chain with an animated packet) and `canvas` (explicit coordinates). |
| `render_png.py` | HTML → PNG with headless Chromium at 2x; animations are stripped so the still has no frozen packets. |
| `check_figure.py` | Banned terms (`--ban`), white cards, numbered badges, shadows, duration estimates, text off canvas, overlapping text, lines through text. Exit 1 on any finding. |
| `capture_mp4.py` | Animated HTML → MP4, frame by frame, for reviewing motion in chat. |
| `make_timelapse.py` | A `blueprint.py` figure → a GIF that builds it up: lanes, nodes, arrows, labels, then packets. |

## Repository layout

```
sysdesign-blueprint/
├── skills/sysdesign-blueprint/      # the skill (this is what you install)
│   ├── SKILL.md                     # router: when to use, the 6 rules, workflow, spec cheat sheet
│   ├── references/
│   │   ├── style-rules.md           # the rules with do/don't, palette, spacing
│   │   ├── layouts.md               # lane overview, medallion row, closed loop, delivery spine, roadmap
│   │   ├── personas-rbac.md         # persona row, role chips, SSO line, roles panel
│   │   └── review-checklist.md      # what a review round checks, and ideas that were declined
│   ├── scripts/                     # blueprint, render_png, check_figure, capture_mp4, make_timelapse
│   └── assets/icons/                # 41 tool logos + ICONS.md
├── examples/
│   ├── demo.gif
│   └── face-detect-mlops/           # the five figures + specs/
├── tests/                           # unit tests for check_figure.py
├── docs/RELEASING.md
├── package.json                     # npm skill package metadata (version lives here only)
└── CHANGELOG.md
```

## Icons

[`assets/icons`](skills/sysdesign-blueprint/assets/icons) holds 41 tool logos (Argo, Kubernetes, MLflow, Prometheus, …), listed in [ICONS.md](skills/sysdesign-blueprint/assets/icons/ICONS.md). Each logo is a trademark of its owner and is used here only to identify the tool a node stands for; the logos are not covered by this repository's MIT license. Concept icons (people, servers, buckets) come from diagram-design. Use `--icons DIR` to draw with your own logo set.

## Built on

The visual grammar (paper-and-ink skin, hairlines, orthogonal routing, the stroke icon set and the HTML template) comes from [**cathrynlavery/diagram-design**](https://github.com/cathrynlavery/diagram-design) (MIT). This skill does **not** copy it. It declares it as a dependency (commit `795eec4`, folder `skills/diagram-design`, passed as `--diagram-design`) and adds the system-design layer on top: personas and RBAC panels, lane and boundary layouts for platform architectures, action-labelled flows, packet animation, figure checks, and the brief → render → review loop.

## Releasing

Tags `v*` build a release zip with checksums; npm publishing is opt-in. Every release is scanned before it is tagged (see [Security scan](#security-scan)). Steps: [docs/RELEASING.md](docs/RELEASING.md). Changes: [CHANGELOG.md](CHANGELOG.md).

## Security scan

Every release is scanned with two tools before it is tagged, and the table below is updated each time:

- [NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector), static mode: `skillspector scan skills/sysdesign-blueprint --no-llm --format json`
- `skill-scan`, the author's own audit script: hidden Unicode (zero-width, bidi, tag characters), unexpected foreign scripts, prompt-injection and exfiltration patterns. It is not published.

Results for 0.1.0, scanned on 2026-11-30 at commit `3edb6be` (folder `skills/sysdesign-blueprint`):

| Tool | Version | Result | Findings |
|---|---|---|---|
| SkillSpector (`--no-llm`) | 2.13.7 | risk score 46, severity MEDIUM, recommendation CAUTION | 7: CRITICAL 0, HIGH 0, MEDIUM 7, LOW 0 (0 suppressed) |
| skill-scan | no version flag; script sha256 `fdcabc78b869…` | 11 text files scanned, 0 with findings (the 41 PNG icons are not text and are skipped) | 0 |

The seven SkillSpector findings, all MEDIUM and all left as they are:

| Rule | Where | Why it stays |
|---|---|---|
| LP3 least privilege | `SKILL.md:1` | Correct: the frontmatter declares no permissions or allowed tools. The scripts need a shell, a local Chromium and, for MP4/GIF, ffmpeg. |
| TM3 unsafe default | `scripts/capture_mp4.py:81`, `scripts/make_timelapse.py:96` | False positive. The flagged argument is `sandbox=not a.no_sandbox`: the Chromium sandbox is on by default and `--no-sandbox` is opt-in (since commit `a13c49a`). |
| AST4 subprocess | `scripts/capture_mp4.py:82-84`, `scripts/make_timelapse.py:98-100` | `ffmpeg` run with an argument list, no `shell=True`. The binary is found locally or set by the user (`--ffmpeg` / `FFMPEG`). |
| TT2 data flow | `scripts/capture_mp4.py:82-84` | The same call. The flagged flow is the `FFMPEG` environment variable choosing which binary runs. That is intended: it is how you point the script at your own ffmpeg, so the script runs whatever that variable names. Nothing passes through a shell. |
| AST4 subprocess | `scripts/render_png.py:37-40` | Headless Chrome screenshot, argument list, no shell, 120 s timeout. |

Both scans are static checks. They do not replace reading the skill yourself before you install it: `SKILL.md`, the references and the scripts are short enough to read in one sitting.

## License

MIT, see [LICENSE](LICENSE). Tool logos stay under their owners' terms (see [Icons](#icons)). The demo figures depict the [face-detection-ml-system](https://github.com/DucLong06/face-detection-ml-system) project by the same author.
