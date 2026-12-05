# Data, cloud and maintenance

## Inputs and lake

Use `data/` for ignored local staging; retain small provenance manifests in Git.
Prefer STAC discovery and window/range reads through suitable tools such as rasterio,
xarray or GDAL. Record asset versions, subset extent, transformations, access method,
format, licenses and required citations. No downloader or external data ingestion runs
implicitly in this template. Keep credentials and expiring signed URLs out of manifests.

`infra/README.md` defines provider-neutral execution and immutable lake conventions.
A lake bundle links every perimeter to inputs, parameters, code, runtime and hardware.
Use a completion marker after upload/checksum verification; the aggregator should ignore
partial runs, deduplicate keys and reject unknown schema versions. Retain original bundles
when creating Parquet/GeoParquet catalogs. Catalog publication and storage infrastructure
are integration work, not running services supplied by this template.

## CI and delivery

Pull requests and manual checks use the administration-owned quality workflow. Main-branch Pages builds run the repository tests, prompt-log validation and rule-copy checks before deployment. These are complementary gates rather than two full push-triggered test runs. Model contract containers use the shared smoke definition; analytics/dashboard container checks are manual. Container smoke is not native engine validation.

Require the CI checks in branch protection. Enable dependency review/security alerts,
restrict Actions permissions, and choose release/image signing and vulnerability scanning
policies for the organization. The template does not assert regulatory compliance or
license clearance. Review engine and dataset terms before redistribution.

Keep production dependencies and image digests locked for each experiment. Current
bounded dependency ranges ease template maintenance; they are not an environment lock.
Before a campaign, archive an exact dependency lock, image digest and engine configuration.
Use repository environments and OIDC for cloud publication; never expose credentials to
untrusted pull request code. Registry publication is deliberately not configured until
an organization registry and release policy are selected.

## Testing without excess machinery

Shared tests cover manifest rejection, geometry validity, metre CRS, time keys,
known square/hole metrics, bundle preservation and CLI execution. Model repositories add
small adapter unit tests and one tiny deterministic engine smoke test when licensing and
runtime permit. Keep expensive full ensembles outside PR CI; retain run logs and compare
selected regression cases on release or scheduled cloud jobs.

No live cloud, upload, engine or observed-fire accuracy tests are included. Document each
adapter's coverage and known gaps on its project site. A high shared-tool coverage number
does not describe simulator coverage.

## Updating derived repositories

Review upstream changes on a branch and open a normal tested PR. Do not automatically
merge unrelated template histories or overwrite model configuration. The inherited
fetch-template workflow now prints this guidance instead of pushing merges. Record
adopted template/contract versions and meaningful deviations in the changelog.

## Website

Run `mkdocs serve` locally and `mkdocs build --strict` before merging. Enable GitHub
Pages once (Settings → Pages → GitHub Actions). Set site identity in `mkdocs.yml` for
each model. The visual system uses strong typography, dark ink and a warm fire accent;
exact Impact Media Lab brand assets/type specifications have not been supplied. Existing
OASIS assets remain in history but are not presented as tournament branding.

## Tournament authority

Experiment direction and returned-bundle acceptance belong in the independent admin
repository. This worker receives pinned versioned requests and returns named artifacts;
see [coordination](coordination.md). Do not make this repository's schema edits the
unreviewed organization default. The historical arrival importer is documented
[separately](elmfire-import.md); existing proposal files remain the provenance source.
