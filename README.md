# sysdesign-blueprint

**An agent skill that draws system-design blueprints: architecture overviews, data flows, delivery pipelines and roadmaps, as clean editorial figures you can drop straight into a README.**

It runs on any agent that reads the open [`SKILL.md` format](https://agentskills.io): Claude Code, OpenCode, pi, Codex, Hermes Agent and others. You describe the system, and the agent writes a self-contained generator, renders HTML and PNG, checks the figure, and revises it from your feedback.

> **Status:** early. The demo below was produced with this workflow on a real project. The skill files themselves (`SKILL.md`, references, scripts) are being extracted from that project and are not tagged yet.

---

## Demo: a face-detection MLOps platform, end to end

Every figure below was drawn by an agent following this skill, for the open-source project [**face-detection-ml-system**](https://github.com/DucLong06/face-detection-ml-system). That project is a local-first MLOps stack (single-node k3s, lakehouse, GPU training, KServe canary, drift-triggered retraining) built around a YOLO face detector.

The input was a written plan plus a few rounds of plain-language feedback from the project owner. The output is five figures that now serve as the project's final README design.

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

One vertical spine: `OPEN PR` → `RUN CI` → `SCAN IMAGE` → `PUSH IF CLEAN` → `SIGN DIGEST` → `PULL MANIFESTS` → `APPLY MANIFESTS` → `ADMIT SIGNED ONLY`. A dashed side branch shows the image pull and the signature check at admission. The same figure also ships as HTML with an animated packet travelling hop by hop, in the style of the animated architecture explainers on YouTube.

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
2. **Generate:** write one self-contained Python generator per figure that emits SVG/HTML, so a figure is always reproducible.
3. **Render:** take a headless-Chromium screenshot at 2x to PNG for the README. Animated HTML is optional and can be captured to MP4 for chat review.
4. **Check:** grep for banned content, inspect the rendered PNG, and verify geometry (no overlaps, no off-canvas text).
5. **Review loop:** hand the figure to a reviewer (a stronger model or a human). Every finding becomes a fix commit or a written decision.

---

## Built on

The visual grammar (paper-and-ink skin, hairlines, orthogonal routing, the icon set and the HTML template) comes from [**cathrynlavery/diagram-design**](https://github.com/cathrynlavery/diagram-design) (MIT). This skill does **not** copy it. It declares it as a dependency and adds the system-design layer on top: personas and RBAC panels, lane and boundary layouts for platform architectures, action-labelled flows, packet animation, and the brief → render → review loop.

## Planned layout

```
sysdesign-blueprint/
├── SKILL.md                 # router: when to use, the 6 rules, the workflow
├── references/
│   ├── style-rules.md       # the rules above, with do/don't examples
│   ├── layouts.md           # overview-with-lanes, medallion row, closed loop, delivery spine, roadmap
│   └── personas-rbac.md     # persona row + roles panel patterns
├── scripts/
│   ├── render_png.py        # HTML → PNG (headless Chromium, 2x)
│   ├── capture_mp4.py       # animated HTML → MP4 for chat review
│   └── check_figure.py      # banned-content grep + geometry checks
└── examples/face-detect-mlops/
```

Once tagged, installing will be a copy or symlink of the folder into your agent's skills directory (`~/.claude/skills`, `~/.agents/skills` for OpenCode/pi, `~/.hermes/skills`, …). Releases are scanned with [SkillSpector](https://github.com/NVIDIA/SkillSpector) before they are published.

## License

MIT. The demo figures depict the [face-detection-ml-system](https://github.com/DucLong06/face-detection-ml-system) project by the same author.
