# Review checklist

Give this list, the PNG and the spec or generator to the reviewer. Every finding ends as
a fix or a written decision with its reason. These items come from a real review round
of a five-figure set; each one caught an actual defect.

## Before the reviewer sees it

- [ ] `check_figure.py` passes on the HTML and the PNG, with `--ban` for every component that is not built.
- [ ] The PNG was rendered from the still (animations stripped), not screenshotted mid-animation.
- [ ] The generator or spec that produced the PNG is committed next to it and reruns cleanly. Patching the rendered HTML by hand is a last resort and must be ported back to the generator in the same change.

## Per figure

**Rules**
- [ ] No card or white rectangle behind any node.
- [ ] Every meaningful arrow has an action label; no numbers or badges; conditions are inside labels.
- [ ] Every person who starts something is drawn, with a role chip; the roles panel matches the IdP.
- [ ] Boundaries are where the system really draws them; outside things are outside.
- [ ] Zoom to 200% on every place where a line meets text: frame edges vs captions, return edges vs node names, pulses vs names. A frame line that grazes a caption is a defect.
- [ ] Nothing unbuilt, no invented numbers, no durations on a design figure.

**Content**
- [ ] Each node and label matches the plan or source spec it was drawn from. List deliberate omissions in the review.
- [ ] Labels a figure promises are actually drawn (a label variable reset before it is emitted once dropped two labels silently).
- [ ] Logos are readable on the paper colour. A dark-theme logo with white lettering loses its letters on `#f5f5f5`: recolour the white parts to ink and keep the original file aside.
- [ ] The same thing looks the same in every figure (the Gold layer is the same tinted bucket everywhere, not a wordmark in one figure and a bucket in another).
- [ ] Static PNGs show no frozen packet dots or pulse rings.

**Set**
- [ ] Text that describes the figures (README, design doc) matches what is drawn: lane counts, which figures have a legend or roles panel, which labels exist.
- [ ] Relative links and anchors in the docs resolve.
- [ ] No leftover space: the viewBox ends shortly after the last element.

## Ideas that were tried and declined

A review weighed four techniques from popular explainer carousels against this style
and declined all four. Do not add them unless the owner asks:

- **Payload blocks** (literal JSON or requests in mono next to arrows). They work on a slide with 3 to 6 elements. On a 20 to 45 node map the text ends up about 5 px tall at README width, eats the gutters that keep arrows off text, and for unbuilt parts the payload would be invented. Literal identifiers the design really fixes already fit in captions.
- **Decision diamonds.** The condition already lives in the action label (`PUSH IF CLEAN`, `IF BETTER`, `ADMIT SIGNED ONLY`). A diamond is a bordered shape (breaks rule 1) and pulls a "no" branch looping back across a busy figure.
- **Window chrome and 3D hardware renders.** Break rules 1 and 6 and add no information; owners ask for the plain stroke `server` icon instead.
- **State example boxes** (`None → Staging → Production`). Wrong when the registry uses aliases instead of stages; the state that matters already sits in captions (`@challenger 5%`).

## Not verified

End every review with what was not checked: animation not watched in a browser, fonts
checked only by eye, rendering on the actual README width, parts of the diff outside
the figures. A review without this section reads as more complete than it is.
