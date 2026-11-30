# Personas and RBAC

A system-design figure that shows only boxes hides who can do what. These patterns
put people and their permissions on the figure.

## Persona

- Stroke `user` icon (36 px), bold name below, then a chip: a 13 px high rectangle with a 0.8 px accent outline (55% opacity) and the role in mono 8 px.
- Name the person by job, not by tool: `Data engineer`, `Data scientist`, `ML engineer`, `Data analyst`, `API client`, `Admin`, `Engineers`.
- The chip shows the RBAC role exactly as the identity provider spells it (`data-scientist`). When the person has no role in the IdP (engineers working through GitHub), use the channel (`GitHub PR`) with `chip: "muted"`.
- In a `canvas` spec: `{"x": 748, "y": 24, "name": "Data scientist", "role": "data-scientist"}`.

## Persona row and entry arrows

- All personas on one row at the top, each above the lane they enter. The identity provider node (logo, caption `SSO · issues roles`) sits in the same row.
- Every persona has exactly one labelled arrow into its entry point: `SCHEDULE INGEST`, `LAUNCH TRAINING`, `POST IMAGE`, `VIEW DASHBOARDS`, `APPROVE PROMOTE`.
- People who only appear in one place in the flow (the admin over VPN, the approver in a workflow) are drawn where they act, not in the top row.

## SSO boundary

- A dotted accent line (`lines[]` with `style: "boundary"`) across the lanes just under the persona row, with a short tick up to the IdP node.
- Caption on a paper chip, in accent: `KEYCLOAK SSO · THE ROLE DECIDES WHAT OPENS`.
- Every persona arrow that passes it is gated by the IdP; anything that enters without crossing the line (CI over GitHub, admin over VPN) has to be drawn that way on purpose.

## Roles panel

Under the figure, before the legend, one column per role:

```
KEYCLOAK ROLES · WHAT EACH ONE OPENS
data-scientist          (accent, mono 10 px, bold)
launch training, Optuna trials     (ink, 9.5 px)
MLflow runs, read Gold             (muted, 9.5 px)
```

- Order the columns from least to most privilege, ending with `admin` and how it is reached (`everything, only over Tailscale`).
- Line 1 says what the role can start; line 2 what it can read or approve.
- In a `canvas` spec: `"roles": {"title": "...", "x": 32, "y": 1070, "items": [["user", "inference API only", "POST /detect through the gateway"], ...]}`.

## Human gates

- A manual approval step inside an automated workflow is a persona with its role chip placed in the workflow row, with the arrows `SUSPEND FOR REVIEW` in and `APPROVE` out.
- Name the outcome on the next node: `promote or roll back`, caption `weight 100 · @champion`.

## When to leave people out

A figure about one machine-only chain (a build pipeline after the push) can start with
one persona and no roles panel. Do not add an SSO line to a figure where no identity
provider is involved.
