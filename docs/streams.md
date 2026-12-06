# Streaming interfaces

Install `burnament-data-supply[streams]` from a reviewed pinned commit. Discovery and
planning return metadata; array reads occur only when explicitly requested. None of
the adapters automatically retrieves a FIRED ZIP, annual weather file or full lake.

## Existing Fire VASE and FIRED lake

Set `BURNAMENT_FIRE_VASE_LAKE` locally to the existing `fire-vase-data-lake-v0.1`
directory. Do not commit absolute workstation paths or credentials. Both sources
reference the same files in that mount; no copy is made into this repository.

```python
from burnament_data import vase_rows, fired_sequence

vase = vase_rows("EXACT_NATIVE_FIRE_VASE_ID", batch_size=128, limit=1000)
reference = fired_sequence("EXACT_NUMERIC_FIRED_ID", epsg=32613, max_rows=1000)
collection = reference["collection"]
provenance = reference["receipt"]
```

The IDs above are placeholders. Fire VASE and FIRED native IDs are not assumed to
match; a reviewed versioned crosswalk is required before joining them. Dates and
missingness are preserved. FIRED daily polygons encode burned increments; the adapter
unions records by date, then accumulates them. Elapsed time starts at the first
observed date, not an asserted physical ignition. It never fills unobserved days.
Geometry is explicitly reprojected to a metre CRS, never silently repaired/smoothed.

`vase_rows` uses Arrow predicate and column pushdown and small batches. The existing
slice file has a single large row group, so event filtering may still scan the
selected column chunks. FIRED has no event index in the inspected cache, so SQLite
may scan that local file; reads are bounded in returned rows/memory, with a 20-second
query budget. Streaming does not guarantee a tiny physical read. Do not describe
these legacy layouts as a globally deployed low-latency query service.

For repeat workloads, prepare a rights-reviewed, immutable event/year-partitioned
GeoParquet/Parquet mirror once, with original hashes, a source-to-event index and
support metadata. That shared publication is future work; no cloud upload or
repartitioning happens implicitly. Remote ZIP/GPKG is not treated as a query API.

The local binding checks declared file size. Whole-asset hashes are taken from the
upstream manifest and explicitly marked **not independently rehashed**. Receipts
hash the consumed subset/derived geometry. Do not confuse subset identity with
verified source identity or scientific approval. Local stat checks detect changes
during a read; an immutable mount is recommended. Code/publication rights and original
FIRED dataset rights must be resolved separately before public data release.

To explicitly export one small reference for analytics, choose a fresh directory:

```sh
burnament-data fired --event EXACT_NUMERIC_ID --epsg 32613 --output results/event-reference-001
```

This writes cumulative `perimeters.geojson` and a subset `receipt.json`. Analytics
still needs its own approved reference manifest and exact schedule; this receipt is
not administration acceptance of a model prediction. Preserve gappy/short histories
as distinct cohorts. A three-date sequence is not automatically a qualifying fire.

## Terrain

```python
from burnament_data import discover_terrain, read_terrain
items = discover_terrain([-105.31, 40.01, -105.30, 40.02], limit=1)
array, receipt = read_terrain(items[0], [-105.31, 40.01, -105.30, 40.02], max_pixels=16384)
```

Discovery follows no pagination. Reads are native-grid windows with explicit tile
bounds and pixel caps. Azure SAS signing is in memory; only canonical URLs enter
receipts. The adapter does not mosaic, resample or derive slope/aspect. Confirm
vertical datum and units against the selected asset before native model conversion.
COG blocks may transfer more bytes than the returned pixel window.

## Weather

```python
from burnament_data import open_weather
with open_weather("vs", "2020-08-01", "2020-08-03",
                  [-105.4, 39.9, -105.2, 40.1], max_cells=10000) as weather:
    # Only this subset is loaded when requested, with provider units/calibration.
    values = weather.load()
```

Requests must stay within one year, 31 days and the configured cell cap. Bounding
boxes use WGS84 and cannot exceed four square degrees. Provider coordinates may be
ascending or descending. Native units and support are preserved; daily gridMET is
climate context, not a substitute for subdaily winds or full atmospheric boundary
conditions. A failed provider request fails visibly instead of downloading NetCDF.

Primary API references: [Arrow scanners](https://arrow.apache.org/docs/python/generated/pyarrow.dataset.Scanner.html),
[xarray I/O](https://docs.xarray.dev/en/stable/user-guide/io.html),
[rasterio windows](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html).

## Remote Fire VASE access

`vase_rows(NATIVE_ID, remote=True)` and `burnament-data vase --event NATIVE_ID --remote`
read the registered CyVerse Parquet object through HTTPS byte ranges. A strong ETag
pins each request; exact 206/Content-Range responses are required. The total transfer
budget is 16 MiB. A host ignoring ranges or changing object identity fails instead of
downloading the object. The legacy single row group still requires scanning selected
column chunks; future event-partitioned publication would reduce physical reads.

## LANDFIRE bounded numeric windows

`burnament_data.landfire.fetch_window(layer, bounds, epsg, resolution=30)` requests an aligned projected window of at most one million pixels from official image services, with a 16 MB response cap. Supported layers are FBFM40, CC, CH, CBH, CBD (LF2016) and Elev, SlpD, Asp (LF2020 terrain). Rendering is disabled so returned values are numeric classes, not map colors. Arrays, original GeoTIFF bytes and a source/subset receipt are returned; persistence is explicit and event-bounded. No email/job submission or national ZIP is needed.

Treat the circa-2016 fuel vintage, actual publication cutoff and LF2020 terrain epoch separately. Availability does not approve historical use or data redistribution. [Official LANDFIRE landscape documentation](https://www.landfire.gov/fuel/landscape) and [image-service access](https://www.landfire.gov/data/lf_image_service) describe the source.
