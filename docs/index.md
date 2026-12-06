# A common source for model data

One catalog and a consistent, bounded access layer for Burnament's modeling and
comparison repositories. Prefer provider-hosted COG/OPeNDAP reads and existing
read-only lake mounts over separate downloads by every model.

| Responsibility | Owner |
| --- | --- |
| Sources, requirements, read adapters and subset provenance | data_supply |
| Scenario approval, dispatch, acceptance and shared CI/CD | administration- |
| Native fuel conversions, grids and engine inputs | Each model repository |
| Reference comparison, statistical methods and uncertainty | analytics |
| Public interpretation and scoreboards | public_dashboard |

Start with [benchmark data workspaces](benchmarks.md), [the required inputs](requirements.md), [registered sources](sources.md)
and [streaming interfaces](streams.md). Source registration is not scientific approval
or permission to redistribute data. Existing observations can be used locally for the
requested comparison; public release rights remain separate.

## Implemented access paths

- Single-event Fire VASE Parquet reads, using projected columns and bounded batches.
- Read-only FIRED GeoPackage selection and explicit daily-increment accumulation.
- Bounded 3DEP STAC discovery and native-resolution COG window reads.
- Lazy, bounded gridMET OPeNDAP subsets with no annual-file download fallback.

The old lake is versioned `fire-vase-data-lake-v0.1`; it must not silently stand in
for the latest corrected Fire VASE research generation. Reference geometry and
comparison labels stay separate from predictive inputs. See [model integration](integration.md).
