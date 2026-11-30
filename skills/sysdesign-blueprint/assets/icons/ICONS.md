# Icons

41 logo files, 192 x 192 PNG (MLflow and Iceberg come in two variants). Use the file name
without `.png` as the `icon` of a node. The exception is `iceberg_wide`, a 552 x 136
wordmark: `blueprint.py` draws every logo square, so do not use it as a node icon.
`blueprint.py` removes the near-white background around each logo when it embeds it.

| icon | tool |
|---|---|
| `argo` | Argo Workflows / Argo Events |
| `argocd` | Argo CD |
| `certmanager` | cert-manager |
| `cnpg` | CloudNativePG |
| `colab` | Google Colab |
| `cosign` | Sigstore cosign |
| `duckdb` | DuckDB |
| `evidently` | Evidently AI |
| `fastapi` | FastAPI |
| `github` | GitHub (also GHCR) |
| `githubactions` | GitHub Actions |
| `grafana` | Grafana |
| `greatexpectations` | Great Expectations |
| `grype` | Anchore Grype |
| `iceberg` | Apache Iceberg |
| `iceberg_wide` | Apache Iceberg (wide wordmark) |
| `istio` | Istio |
| `jaeger` | Jaeger |
| `k3s` | K3s |
| `keycloak` | Keycloak |
| `kserve` | KServe |
| `kubernetes` | Kubernetes |
| `kyverno` | Kyverno |
| `lakefs` | lakeFS |
| `lakekeeper` | Lakekeeper |
| `loki` | Grafana Loki |
| `mlflow` | MLflow (recoloured for light paper) |
| `mlflow_white_orig` | MLflow (original dark-theme colours) |
| `nvidia` | NVIDIA (GPU) |
| `ollama` | Ollama |
| `onnx` | ONNX |
| `opentelemetry` | OpenTelemetry |
| `optuna` | Optuna |
| `prometheus` | Prometheus (also Pushgateway, Alertmanager) |
| `pytorch` | PyTorch |
| `qdrant` | Qdrant |
| `restic` | restic |
| `sealedsecrets` | Sealed Secrets |
| `seaweedfs` | SeaweedFS |
| `tailscale` | Tailscale |
| `yolo` | Ultralytics YOLO |

Concepts without a logo (people, servers, buckets, files, queues, tests) come from the
stroke icon set of diagram-design (`user`, `server`, `bucket`, `file`, `queue`, `test`, …).

## Trademarks and sources

Every logo here is a trademark or registered trademark of its owner. The logos are
included only to identify the tool a node stands for, in the way a diagram names a
product; their inclusion implies no endorsement by, or affiliation with, the owners.
They are not covered by this repository's MIT license; each stays under its owner's
brand terms.

The files were collected from the projects' public brand assets and from open icon
collections (Simple Icons, the CNCF artwork repository, the icon set of the `diagrams`
Python package), then resized and padded to a common square. The source of each
individual file was not recorded. `mlflow.png` has its white `ml` lettering recoloured
to ink so it reads on the paper background; `mlflow_white_orig.png` is the unmodified file.

If you own one of these marks and want it changed or removed, open an issue.
