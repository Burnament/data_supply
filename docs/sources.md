# Sources and release status

The authoritative machine catalog is `src/burnament_data/catalog/sources.json`.
It records role, adapter, version, access mode, citation and unresolved rights.

| Source | Implemented route | Evidence and limitations |
| --- | --- | --- |
| Fire VASE | One-event column/batch reads from an existing local Parquet lake | Archive manifest and schema inspected. Local use for the requested comparison; public release rights unresolved. The v0.1 lake is not automatically the latest v2 research generation |
| FIRED daily polygons | One-event read-only GeoPackage query, projected cumulative reference export | Original daily increments retained through explicit accumulation; no ZIP download. Exact cache rights and source-date support require review |
| USGS 3DEP | Bounded STAC discovery and COG window read | Hosted collection identifies PDDL-1.0; confirm asset metadata, datum and attribution per item |
| gridMET | Lazy OPeNDAP variable/year subset | Provider documents a copyright waiver. Endpoint availability and real array reads are checked separately; no subdaily/3D forcing claim |

Original sources and required citations:

- [Fire VASE repository](https://github.com/CU-ESIIL/fire_vase) and
  [FIRED source documentation](https://cu-esiil.github.io/fire_vase/datasets/fired/).
- [Original FIRED article](https://doi.org/10.3390/rs12213498) and
  [CU Scholar dataset record](https://scholar.colorado.edu/concern/datasets/d504rm74m).
- [3DEP host collection metadata](https://planetarycomputer.microsoft.com/api/stac/v1/collections/3dep-seamless).
- [gridMET access, support, rights and citation](https://www.climatologylab.org/gridmet.html).

A historical CyVerse transfer record names a shared archive path, but it is not proof
that an anonymous HTTPS endpoint is live or that redistribution is authorized. No
public cloud mirror is declared operational without a successful bounded read and
source-specific rights evidence. Actual probe outcomes are recorded in `evidence/`.

The source manifest/file inventory hashes are retained in the packaged
`archive-provenance.json`, without absolute workstation paths. They establish which
metadata was inspected, not that all archived bytes were independently verified.

## Bounded live checks — 2026-12-05

The local and remote Fire VASE reads returned the same two-row event subset hash.
The remote read transferred 3,935,673 bytes of the 38,403,514-byte Parquet source,
without persisting the object. One FIRED event produced two cumulative snapshots.
A one-day gridMET request loaded a 5 × 5 spatial subset. A 108 × 108 terrain window
loaded from the live COG. The initial terrain request crossed a tile edge and was
rejected; a tile-contained follow-up succeeded. Both outcomes are retained in
`evidence/source-smoke-initial.json` and `evidence/terrain-smoke.json`.

These are access/adapter smoke checks on a tiny selected sample, not validation of
source accuracy, complete population coverage, model skill or public release rights.
