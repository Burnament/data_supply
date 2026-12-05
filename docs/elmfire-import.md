# Import existing ELMFIRE arrival outputs

Historical cases live in the separate
[on_growth_and_form repository](https://github.com/CU-ESIIL/on_growth_and_form), under
`simulations/fire_poc/outputs/extreme_panel/scenarios/`. The directory inventory includes
`baseline`, `downburst`, `directional_gusts`, `light_dry_fuels` and `compound_blowup`,
as well as earlier variants. Preserve their existing context rather than replacing it.

## Current inspection limit

On 2026-12-04, the proposal workflow documentation and directory inventory were readable.
The baseline arrival header/manifest, panel status and runner/plotting code timed out
when read from OneDrive, including an expanded-access retry. The archived simulation
values, time units, CRS and provenance have not been independently verified here.
No historical model outputs have been copied or relabeled as verified tournament runs.

## Stage polygons once files are available offline

Install the optional raster dependency:

```sh
pip install -e '.[elmfire]'
python -m elmfire_adapter --help
```

Select an exact arrival raster and its sidecars, inspect its metadata and original run
configuration, then supply **verified** arrival units and desired elapsed seconds. For
example, only if the archive confirms that arrival values are seconds:

```sh
python -m elmfire_adapter /absolute/path/to/time_of_arrival.bil results/historical-stage \
  --arrival-units seconds --times-s 3600 7200 10800
```

This command stages `perimeters.geojson` and `import-report.json` in a new directory.
The importer uses rasterio's affine transform and CRS, masks nodata and negative values,
thresholds arrival times explicitly, and polygonizes cell edges with 4-connectivity.
It preserves holes and disconnected regions without smoothing. Snapshots with no burned
cells are rejected instead of silently dropped. Domain-edge contact is flagged for review.
The full selected raster is read into memory; this import adapter is intended for the
existing local cases, not a streaming service for arbitrarily large rasters.

The report records source/sidecar hashes, grid shape/transform, time units, extraction
method and boundary checks. It is not a replacement for engine/input provenance. Negative
values are assumed unburned; verify that convention and any positive sentinel values in
the archive before use. No unit or nodata convention is inferred from file names.

Record original engine version, input assets, forcing, parameter values, seed, code,
measurement CRS and software/data rights. A native historical run may lack a container
digest: retain that gap honestly; do not invent one. Stage it for historical review or
rerun reproducibly before normalizing it into the strict tournament contract.

The extraction follows the documented [rasterio polygonization API](https://rasterio.readthedocs.io/en/stable/topics/features.html).
