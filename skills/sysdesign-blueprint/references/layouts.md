# Layouts

Five layouts cover most system-design figures. Coordinates are in SVG user units
(the PNG is rendered at 2x). Each layout lists the canvas size that worked, where
things go, and what to watch for. Spec keys refer to `scripts/blueprint.py`.

## Lane overview (`canvas`, about 1600 x 1230)

The whole system on one page: who uses it, which planes exist, how they connect.

- **Persona row** at y≈24: people with role chips, plus the identity provider node between them. Their action arrows drop straight into the lanes (`OPEN PR`, `LAUNCH TRAINING`).
- **SSO boundary** at y≈106: dotted accent `line` with its caption on a paper chip.
- **Lanes** from y≈136, about 550 tall: one per plane, left to right in the order work flows (delivery, data, train, serve, observe). 240 to 320 wide, 16 px apart. The focal lane (the loop the system exists for) is `focal: true`.
- **Cluster frame** around the lanes that run inside the cluster; the delivery lane stays outside if CI is hosted.
- **Orchestration bar** under the lanes (y≈732, 64 tall): logo, name, one line on what it drives, one line with the workflow steps. Dashed `support` edges up into the lanes, labelled with what it triggers.
- **Platform row** under the bar: GitOps, admission, secrets, telemetry; a bracket line above it captioned `EVERY WORKLOAD IN THE CLUSTER`.
- **Admin entry** bottom-left: admin persona → VPN → GitOps.
- **Roles panel** then **legend** at the bottom (see [personas-rbac.md](personas-rbac.md)).
- Watch for: long return edges (alerts, queries) need their own vertical gutter at the right edge, 16 px apart; a label on such an edge sits on the paper colour, not the lane colour.

## Medallion row (`canvas`, about 1500 x 850)

A data platform read left to right: source → raw → refined → curated → consumers.

- One row at y≈300: source file, version control for data, then `bucket` icons for each layer tinted bronze `#8c6d3f`, `soft`, gold `#b8860b`.
- The transform engine and its quality gate sit between two layers as one node (`DuckDB job · GX #1`, caption `validate + dedupe`); arrows `WRITE IF PASS`.
- The scheduler sits above the row with dashed arrows down to each job.
- Storage services (object store, catalog, catalog DB) go in a second lane below, labelled `DATA PLATFORM · ALWAYS ON`, with dashed arrows up.
- Consumers stack in a column on the right, fed by one bus from the last layer (`PIN SNAPSHOT`, `DRIFT REF`, `TIME TRAVEL`).
- People: the data engineer at the source end, data scientist and analyst at the consumer end.

## Closed loop (`canvas`, about 1500 x 890)

A feedback loop such as drift → retrain → canary.

- Left lane: the live path (gateway, stable and candidate with their traffic split in the captions).
- Top lane (`focal`): detection, a single row of left-to-right steps ending in the trigger (`FIRE AFTER 10M`).
- Workflow lane below: two rows of single-icon steps, the first row left to right, the second right to left, so the loop turns once. Each arrow names its step result (`IF BETTER`, `REGISTER @CHALLENGER`, `ROLL OUT 5%`).
- The human gate is a persona inside the workflow row (`SUSPEND FOR REVIEW`, `APPROVE`).
- The loop closes with one long accent edge back to the live path. Up to three long edges may cross, never over text.

## Delivery spine (`spine`, 760 wide)

One vertical story, such as push to running workload or a request path.

- Node centres on x=340, 130 apart, edges `M x,y+78 V next-10`, labels to the right of the spine.
- `frame` boxes the in-cluster tail of the chain; `heading` captions the whole spine.
- `branches` adds one dashed side lane on the right (artefact pull, signature check) that rejoins the spine at the step it feeds.
- The HTML animates one packet hop by hop with a pulse on arrival; the PNG is the still.
- Keep it under about 10 nodes. More steps belong in two figures.

## Roadmap (`canvas`, about 1536 x 490)

Phases as icons in one row, each arrow labelled with the hand-off the phase delivers (`CLUSTER UP`, `GOLD READY`, `MODEL SIGNED`, `LOOP CLOSED`).

- Core path lane on top, about 210 tall; optional exercises in a dashed lane below, hanging off their phase on dashed `OPT IN` arrows.
- Phase id as the node name (`T1`), what it builds as the caption.
- No durations, no calendar axis, no week numbers: the figure is the design, the schedule lives elsewhere.
- Leave out phases that are cut from the plan rather than greying them.

## Sizing for a README

GitHub renders images at most about 880 px wide. A 1600 px figure shrinks to 55%,
so 8 px labels become about 4.5 px: still a map, not a reading surface. Keep the
overview as the map and put the details in the narrower spine, medallion and loop figures.
