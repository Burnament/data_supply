# Benchmark data workspaces

Each benchmark gets a curation folder. Models share source definitions and scenario support while choosing their own native transformations and optimization methods.

| Folder | Purpose |
| --- | --- |
| [scaling-half](scaling-half/README.md) | ½ target and common fire-size support |
| [scaling-two-thirds](scaling-two-thirds/README.md) | ⅔ target and perimeter complexity |
| [historical](historical/README.md) | Matched predictive inputs and separate observations |
| [efficiency](efficiency/README.md) | Matched workloads and data/resource accounting |
| [largest](largest/README.md) | Candidate regions with extensive connected fuel |
| [fastest](fastest/README.md) | Coherent fast-spread scenarios and motion diagnostics |

`index.json` is the machine-readable folder registry. Each `candidates.geojson` starts empty on purpose: no geographic regions, fuel suitability or scientific review have been invented. These collections are discovery records, not accepted campaign inputs or deployed streams.

## Candidate polygon convention

Copy the fields in `candidate-template.json` into a feature, replace the null geometry with a valid Polygon/MultiPolygon, and add it to the relevant collection. The null-geometry template is a drafting aid, not an approved candidate. Use WGS84 longitude/latitude GeoJSON; keep meter-based model/evaluation geometries in the run's declared projected CRS. Split antimeridian-crossing geometries appropriately. [GeoJSON specification](https://www.rfc-editor.org/rfc/rfc7946).

- Give every feature a stable `candidate_id`; retain revisions and source dates.
- `role` distinguishes model-input discovery, calibration reference and evaluation reference. Geographic overlap alone does not authorize using evaluation labels as inputs. Keep hidden test polygons outside these public collections.
- Record a scientific rationale and feature names, units, temporal support, evidence links and missing inputs. A fuel-rich region today is not established by an old fire footprint.
- `sources` references IDs in `src/burnament_data/catalog/sources.json`, plus versions, catalog/STAC or provider URIs and citations. Register new sources there before consuming them. Use unsigned, stable URLs, never keys or expiring credentials.
- Keep `rights_status`, source terms, citation, restrictions/sovereignty and review status explicit. Public access does not imply redistribution permission. `draft` or `review-pending` is not approval.
- Keep query bounding geometry and actual scenario domain separate. Record spatial/temporal windows and planned variables so adapters can make bounded COG/range/OPeNDAP/Parquet reads. Store bulky source data outside Git and record the exact consumed-subset hash at execution.
- Different benchmarks may reference the same candidate/source IDs. Do not duplicate raw datasets or build six competing catalogs. Models own their fuel codes/grids and must report transformation/version hashes.

## Handoff

Curators add evidence-backed candidates. Administration reviews and freezes candidate IDs, source hashes, scenario support, budgets and benchmark settings. Models consume bounded subsets via the existing commons interfaces, prepare native inputs and emit standard outputs. Analytics measures the benchmark; the dashboard presents the results. `index.json` describes discovery folders only and is not the model-registration registry.

Initial source gaps: a complete compatible fuel product, current fuel connectivity, subdaily/local wind and scenario/event joins are not supplied merely by creating these folders. No new network fetch, bulk download, model execution or official speed metric is introduced here.
