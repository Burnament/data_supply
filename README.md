# Burnament · fire model repository template

A shared foundation for a tournament of fire models: different engines and inputs,
one reproducible run manifest and one perimeter-through-time comparison table.
This checkout provides working contract tools and synthetic fixtures. It does **not**
include ELMFIRE or any other fire simulator, real fire data, or deployed cloud resources.

```sh
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev,elmfire]'
firebench validate examples/run.json
firebench normalize examples/run.json examples/perimeters.geojson results/demo
pytest
mkdocs serve
```

`results/demo` contains polygons, metrics, the original manifest and QA. Use a fresh
output directory for every run. The example uses placeholder provenance and is not
eligible for tournament analysis.

| Location | Purpose |
| --- | --- |
| `src/firebench/` | Shared validation, normalization CLI and packaged JSON Schema |
| `src/elmfire_adapter/` | Optional model-specific historical raster importer |
| `examples/` | Small synthetic inputs; no external data |
| `tests/` | Contract, geometry, metrics and CLI checks; 90% coverage floor |
| `data/` | Local staged inputs (ignored); manifests carry provenance |
| `results/` | Local immutable run bundles (ignored) |
| `containers/model/` | Non-root baseline container; customize for the engine |
| `infra/` | Cloud execution and data lake conventions |
| `docs/` | Human-readable website source |

Start with [the model onboarding guide](docs/getting-started.md), then implement the
[adapter and comparison contract](docs/contract.md). See [operations](docs/operations.md)
for CI, cloud, security and template maintenance. Decisions are in [CHANGELOG.md](CHANGELOG.md).

For each derived repository, change `model_id`, model setup instructions, container
runtime and MkDocs identity. Keep the contract version consistent across repositories.
Enable GitHub Pages under Settings → Pages → Source: GitHub Actions. Deployments run
from `main`; no separate Sites hosting is required. Use branch protection to require
CI before merging and configure dependency/security alerts in repository settings.

Tournament direction comes from the separate
[administration repository](https://github.com/Burnament/administration-). See
[request/return coordination](docs/coordination.md) and the
[historical ELMFIRE importer](docs/elmfire-import.md).
