# Shared run and perimeter contract

Contract version **1.0.0**. Administration owns the canonical contracts. This repository vendors
`src/firebench/schemas/run.schema.json` in the Python package; see [coordination](coordination.md)
for ownership and update rules.
`firebench validate <manifest>` validates schema, unique input IDs and a real
EPSG projected coordinate system with metre axes.

## Run manifest

Use `examples/run.json` as a starting point. Every run requires:

| Field | Meaning |
| --- | --- |
| `schema_version`, `run_id` | Contract version and globally unique immutable run identifier |
| `model_id`, `scenario_id`, `replicate` | Model, agreed experiment and zero-based replicate |
| `seed` | Realized random seed; deterministic engines still record a fixed value |
| `created_at` | Timestamp with timezone |
| `git_commit`, `container_image` | Full commit and image reference with SHA-256 digest |
| `measurement_crs` | EPSG authority/code, projected kind and metre units |
| `parameters` | All realized parameters, units, ignition, cadence and engine version |
| `execution` | Engine and hardware; also record software, VM/job details and logs |
| `inputs` | Unique input IDs, immutable URIs, SHA-256, format, license and citation |

JSON parameters must describe the complete effective configuration, including defaults.
A checksum identifies exact consumed bytes; it does not by itself prove data access
rights. Document uncertainty and restricted or Indigenous data permissions before use.
Schema validation cannot verify remote content, image availability or truthful provenance.
Example zero-filled hashes are placeholders, never production evidence.

## Adapter boundary

Each engine adapter discovers/stages inputs, executes the simulator and exports a
nonempty FeatureCollection. Each feature has a Polygon or MultiPolygon geometry and
`properties.time_s`: finite nonnegative elapsed seconds since the shared ignition epoch.
One feature represents the entire fire at one time; dissolve overlapping components
before export. Times must be unique. Preserve unburned islands as interior rings.

The collection requires `coordinate_reference_system` equal to the manifest's
`measurement_crs`. Coordinates must already be transformed into that CRS. The shared
layer does not reproject or infer CRS. These `.geojson` files are **internal projected
GeoJSON-like interchange**, not RFC 7946 longitude/latitude GeoJSON. Convert separately
for web maps and label transformed artifacts explicitly. Avoid antimeridian or global
comparisons without an agreed measurement strategy.

## Result bundle and dataframe

`firebench normalize <manifest> <perimeters> <new-output-directory>` writes:

| Artifact | Contract |
| --- | --- |
| `manifest.json` | Byte-preserved input manifest |
| `perimeters.geojson` | Valid geometries ordered by time, with run IDs and native CRS |
| `metrics.csv` | One row per snapshot; stable columns below |
| `qa.json` | Passed checks and number of snapshots; only emitted on successful validation |

| Column | Type / units |
| --- | --- |
| `schema_version` | String `1.0.0` |
| `run_id`, `model_id`, `scenario_id` | Strings |
| `replicate` | Nonnegative integer |
| `time_s` | Elapsed seconds |
| `area_m2` | Planar polygon area, subtracting holes |
| `perimeter_m` | Planar total boundary length, including holes and all components |
| `perimeter_area_ratio_m_inv` | `perimeter_m / area_m2`, units m⁻¹ |
| `geometry_uri` | Bundle-relative `perimeters.geojson`; snapshot selected by run/time |
| `geometry_sha256` | SHA-256 of the complete geometry artifact |
| `manifest_sha256` | SHA-256 of exact manifest bytes |

Read CSV with explicit string ID types and numeric metric types. `(run_id, time_s)`
is the unique row key. Resolve relative URIs against the bundle location; retain bundle
location when concatenating tables. Join the manifest for parameters, input provenance,
CRS and execution metadata. Do not aggregate incompatible contract versions silently.
For large analysis, derive a typed Parquet table from these rows and preserve hashes.

## Scientific comparability and QA limits

A projected metre CRS is necessary but projection distortion still matters. Agree on
local measurement projections and quantify distortion before comparing fires. Grid
resolution, polygon extraction, simplification and snapshot cadence affect perimeter;
record these and apply a tournament-wide policy. The adapter must test against known
engine outputs, expected times, units and complete scenario coverage.

Shared QA rejects invalid/empty geometry, nonpositive area, repeated or invalid times
and CRS disagreement. It never silently fixes polygons. Monotonic area is not enforced:
retractions can indicate corrections or engine behavior and require scientific review.
Missing snapshots, physical plausibility, data checksums and simulator correctness are
not yet validated. A passed bundle is structurally usable, not a scientific endorsement.

Additive metadata changes should be reviewed across repositories. Breaking measurement
or table changes require a new contract version and explicit migration in the aggregator.
