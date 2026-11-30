# Style rules

The six rules, what each one means on the canvas, and the palette and spacing that
`scripts/blueprint.py` already applies. When you write your own generator, keep these
values so every figure in a set matches.

## 1. Icon-only nodes

- A node is: icon (36 px, 28 px when `small`), bold name in Geist 11 px below it, a mono caption in Geist Mono 8 px under the name.
- No rectangle, shadow or border behind a node. White cards are what makes a figure look like a slide.
- Colour washes are only for lanes and zones (`rgba(45,49,66,0.02)` fill, 0.14 stroke; the focal lane is tinted with the accent).
- Real tool logos for real tools; diagram-design stroke icons for concepts (people, server, bucket, file, queue). A server is the thin stroke `server` icon, never a 3D render.
- Data layers are storage shapes (the `bucket` stroke icon with a tint), and the engine that transforms them sits on the arrow between them, not as a layer of its own.
- Do: `node(GitHub, caption "monorepo")`. Don't: a white rounded rectangle containing a logo, a title and a description paragraph.

## 2. Action-labelled arrows

- Labels are uppercase Geist Mono 8 px, letter-spacing 0.08em, on a 12 px high chip filled with the colour underneath (paper, lane wash or focal wash) so the line disappears behind the text.
- Write the verb the edge performs: `OPEN PR`, `RUN CI`, `PUSH IF CLEAN`, `REGISTER @CHALLENGER`, `FIRE AFTER 10M`.
- A condition goes into the label (`IF BETTER`, `ADMIT SIGNED ONLY`, `WRITE IF PASS`). No decision diamonds.
- No step numbers, no `(1)(2)(3)` badges: the arrows already show the order, and the verb says more than a number.
- Edge kinds: `main` control/action (blue-slate `#4f5d75`), `data` (link blue `#2e5aa8`), `loop` the feedback loop the figure is about (accent `#bf4520`, `loop-dash` for its soft parts), `support` dashed for pulls, queries, triggers and file hand-offs.
- Drop crumb labels (read, write, uses) that add nothing; keep the ones that tell the story.

## 3. People are first-class

- Draw every actor who starts something: engineers push, data scientists launch training, analysts read dashboards, clients call the API, an approver promotes.
- Each person carries a chip: the RBAC role (`data-scientist`, `ml-engineer`) in accent, or the channel (`GitHub PR`) in muted when there is no role.
- Their action arrow goes into the exact entry point and is labelled (`LAUNCH TRAINING`, `APPROVE PROMOTE`).
- A human gate in a workflow is a person, not a box. See [personas-rbac.md](personas-rbac.md).

## 4. Honest boundaries

- Cluster, trust and network boundaries are dashed frames (`7,5` dash, `rgba(45,49,66,0.34)`), captioned bottom-left in mono caps (`SINGLE-NODE K3S CLUSTER · ISTIO AMBIENT MTLS`).
- If CI runs on a hosted service, its lane is outside the cluster frame. If admins come in over a VPN, the VPN sits on the frame edge.
- The SSO boundary is a dotted accent line under the persona row with a caption such as `KEYCLOAK SSO · THE ROLE DECIDES WHAT OPENS`.

## 5. No arrow crosses text

- Leave at least 130 px between node centres in a row; route vertical edges in the gutters between rows and horizontal ones between columns.
- Each edge label chip masks its own line; no other line may pass through a chip, a name or a caption.
- A dashed frame edge must not run through a caption either: move the frame, not the text.
- Long edges that must cross each other may do so, but never on top of text, and use a hop arc (`a 8,8 0 0,1 16,0`) when the crossing is ambiguous.
- Do not place a node on the straight line of an unrelated edge.
- PNG stills are rendered with animations removed: a pulse or packet frozen over a label is still a crossing.

## 6. Draw only what is real

- Leave out components that are not built (pass each as `--ban` to `check_figure.py`).
- No invented metrics, sample payloads, commit ids or psi values. Real identifiers the design fixes (alias names, metric names, rule names, `POST /detect`) are welcome in captions.
- No day or week estimates on a figure meant to be the permanent design; a roadmap shows phases and the hand-off each one delivers.
- Use the vocabulary of the actual architecture (aliases if the registry uses aliases, not stages it does not use).

## Palette and type

| Token | Value | Use |
|---|---|---|
| paper | `#f5f5f5` | background, label chips outside lanes |
| ink | `#2d3142` | names, stroke icons |
| muted | `#4f5d75` | captions, main edges, labels |
| soft | `#5a6580` | lane and frame captions |
| accent | `#bf4520` | the focal loop, role chips, SSO line |
| link | `#2e5aa8` | data flow |
| lane wash label bg | `#f1f1f2` | chip under a label inside a lane |
| focal wash label bg | `#f3eeec` | chip inside the focal lane |

Fonts: Geist (names, body), Geist Mono (captions, labels, lane captions), Instrument Serif (page title, from the template).

## Recurring patterns

- **Gate on the transform**: a quality check sits on the arrow between two layers (`DUCKDB JOB · GX #1`), so the reader sees where data is validated.
- **Distribution bus**: one trunk out of a hub (Gold) that branches to its consumers, instead of N separate arrows.
- **Sidecar**: a low-latency path that skips the batch layers is drawn around the outside, not through them.
- **Orchestration bar**: one bar that says what the orchestrator actually drives, with dashed arrows to the lanes it triggers.
- **Packet animation** (HTML only): one small square or dot travels hop by hop, the node it reaches pulses. The packet pauses inside each tool (`dwell`) so the order is readable.
