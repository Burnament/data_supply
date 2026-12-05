# Cloud execution boundary

The template does not provision billable resources. Choose a provider per model and
record VM image, machine type, CPU/GPU, memory, region and orchestrator job ID in the
run execution metadata. Prefer batch/container jobs; use a VM for software requiring it.

Build containers/model/Dockerfile, publish to your organization's registry, and record
the resolved sha256 image digest before a run. Mount inputs read-only and a writable
results volume; use a non-root runtime. Use workload identity/OIDC, least-privilege
object prefixes, budgets, timeouts and teardown on completion. Never commit credentials.

Suggested immutable layout:
`<lake>/contract=1/model=<model_id>/scenario=<scenario_id>/run=<run_id>/`.
Upload to a staging prefix, verify checksums and QA, then create a completion marker
last. Consumers read only completed runs. Retain logs and failed-run manifests separately.
Partition a derived Parquet/GeoParquet catalog by model/scenario; preserve native CRS
geometry bundles and provenance. Set lifecycle, retention and access policy explicitly.
