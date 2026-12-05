# Model data curation inventory

Audit date: 2026-12-05. All twelve model repositories were inspected: their model
guides, onboarding, data policies and source/adapter file inventories. The
[machine-readable inventory](data/model-input-inventory.json) records exact source
commits, guide hashes, dirty status, documented inputs and curation groups.
The canonical planning map is `src/burnament_data/catalog/model-requirements.json`.
This inventory began in administration; its dated source snapshot is preserved here.
Admin retains the inventory inspection utility. Changes to native requirements belong here.

All twelve currently contain contract tooling and synthetic fixtures, with no native
engine runner. ELMFIRE has an arrival-raster importer; its copies elsewhere are
inherited utilities, not native adapters. This list covers every documented input
category and the additional curation products needed by the benchmark. Exact variable
names, units, accepted file versions and conditional options require confirmation
against each selected engine release. It is not a claim of complete native schemas.

## Curate once for the shared scenarios

| Group | What must be curated | Acceptance information |
| --- | --- | --- |
| Event registry | Stable event IDs, aliases/merges, location, ignition/start/end, timezone, region/biome, size, selection reason, split | Dates available to the model, independent-event grouping, split freeze and observation support |
| Terrain | DEM plus derived slope/aspect, horizontal/vertical datum, domain and buffers | Cell size, pixel alignment, units, nodata, derivation recipe, uncertainty and acquisition date |
| Ignition | Point/line/polygon, start time, geometry uncertainty; timed ignition sequences where applicable | Distinguish observed ignition from fitted initialization; hash the initial burned footprint |
| Weather | Wind speed/direction and measurement height, temperature, humidity, precipitation, pressure as needed; observation/forecast cycle and valid time | UTC, wind conventions, height adjustments, missingness, station QC, forecast issue time and extraction weights |
| Moisture | Dead/live fuel moisture, class/time-lag definitions, curing and drought/index state as required | Fraction versus percent, initialization/spinup, spatial support, source and model derivation |
| Observations | Dated cumulative polygons or burn-date rasters, interval growth, final extent and independent validation observations | Observation versus burn time, date uncertainty, gaps/clouds, unburned islands, mapping method/resolution and confidence |
| Measurement protocol | Projected comparison CRS/grid, area/time window, perimeter/holes rule, connectivity, patch/simplification thresholds | Same operator for simulated and observed outputs; sensitivity campaigns for resolution and uncertainty |
| Provenance | Immutable URIs, exact subsets and parent checksums, acquisition/version, license, citation, access/redistribution limits | Approved rights and scientific review, transformation hashes, scenario identity, engine/executable/container/config/seed |

## Model-specific additions

Each model also needs the common groups above. The linked local model guides are
the audited source; the JSON snapshot pins those guides to exact commits.

| Model | Additional data and configuration to curate | Native packaging/output issue to settle |
| --- | --- | --- |
| [ELMFIRE](https://burnament.github.io/elmfire/model/) | Aligned surface fuel classes, canopy cover/height/base height/bulk density as enabled; spread, crown and spotting settings | Versioned aligned raster/namelist requirements; arrival units/nodata and cell-edge extraction |
| [FARSITE](https://burnament.github.io/farsite/model/) | Landscape fuel/canopy/terrain layers, custom fuel definitions, weather/wind streams, moisture initialization, burn periods, spotting/crown options | Selected landscape format and unit conversions; simulation calendar, burn intervals and timestamped vectors |
| [FlamMap / MTT](https://burnament.github.io/flammap-mtt/model/) | Landscape layers, fixed wind and moisture, ignition, calculation resolution, maximum duration and spotting | Fixed-forcing scenario class; travel-time output versus ensemble burn probability. Probability is not an individual fire perimeter |
| [W.I.S.E.](https://burnament.github.io/wise/model/) | Canadian FBP fuel types and validated recoding; weather streams, moisture/index state, prior-burn masks, burn duration | Engine-version fuel/index requirements and scenario format; retain weather clock and burn interval |
| [Spark](https://burnament.github.io/spark/model/) | Region-specific fuel classes/parameters, fuel mapping and explicit spread equations, numerical resolution/cadence | Selected research/operational release, equation package and native grid/configuration schema |
| [PHOENIX RapidFire](https://burnament.github.io/phoenix-rapidfire/model/) | Regional fuel relationships and fire history; suppression actions/resources and assets for enabled modules | Access terms and version-specific schema; separate no-suppression baseline from intervention and asset experiments |
| [Cell2Fire](https://burnament.github.io/cell2fire/model/) | Cell landscape/fuel instance, weather/moisture, ignition, spread factors, time step and stochastic seeds | Cell IDs, row/column order, connectivity, dimensions/origin/CRS; selected fuel formulation rather than assuming universal FBP |
| [WRF-SFIRE](https://burnament.github.io/wrf-sfire/model/) | 3D atmospheric initial/lateral boundaries, land use/soil/surface state, nested atmospheric/fire grids, fuels/moisture, ignition, coupling settings | WPS/WRF forcing/preprocessing, vertical coordinates, domain nesting/spinup and fire-grid geolocation/time |
| [CAWFE](https://burnament.github.io/cawfe/model/) | 3D atmospheric state/boundaries, nested terrain/fuels/moisture, ignition, land surface and coupling/grid settings | Custodian-supported atmospheric initialization, grid and time formats; version-specific burned-area definition |
| [QUIC-Fire](https://burnament.github.io/quic-fire/model/) | 3D fuel density/moisture/geometry, terrain, ambient wind profile/forcing, timed ignition, grid and physics settings | Voxel conventions, vertical layers and domain boundaries; fuel-consumption threshold and vertical aggregation |
| [FIRETEC](https://burnament.github.io/firetec/model/) | 3D vegetation and fuel properties/moisture, terrain, atmospheric flow/boundaries and ignition; particle/thermal properties as required | Custodian-confirmed HIGRAD/FIRETEC schema, grid/spinup; explicit ground projection and combustion/consumption criterion |
| [WFDS](https://burnament.github.io/wfds/model/) | 3D mesh, vegetation geometry/load/moisture and thermal properties, wind/boundaries, ignition, combustion/radiation/solver settings | Selected WFDS/FDS vegetation formulation, mesh/obstruction materials; consumed/thermal threshold and 2D projection |

Detailed thermal-property requirements (density, surface-area-to-volume, heat capacity,
conductivity, heat of combustion and degradation parameters) must be taken from the
chosen 3D engine's schema. They cannot be inferred reliably from a standard 2D fuel
class. Likewise, LANDFIRE fuel classes are not an automatic FBP or Australian fuel
crosswalk. Store reviewed crosswalks and uncertainty separately from source maps.

## Candidate sources and access plans

These are discovery candidates, not adopted or downloaded datasets. Verify the exact
asset license, citation and permissible use before acceptance; software licensing does
not license upstream data. Prefer bounded cloud/range reads, STAC discovery where
available, and lazy xarray/rasterio access. Preserve parent and consumed-subset hashes.

| Candidate / purpose | Access and expected format | Rights/citation and limits |
| --- | --- | --- |
| [USGS 3DEP](https://www.usgs.gov/3d-elevation-program/) terrain and lidar | National Map metadata; bounded elevation GeoTIFF/COG windows and lidar subsets where available | USGS states 3DEP products have no use restrictions; retain product metadata, acquisition, datum and USGS credit |
| [LANDFIRE fuels](https://landfire.gov/fuel) surface/canopy landscape | Product service / bounded event-area raster extracts; record product/version and delivered format | Retain product citation and asset terms; review applicability and pre-fire vintage; not direct voxel fuel truth |
| [NOAA HRRR](https://rapidrefresh.noaa.gov/hrrr/) weather and atmospheric initialization candidates | Cloud archive, indexed GRIB2 fields/time/domain subsets; derived NetCDF or engine-native staging | Retain NOAA/model-cycle attribution and archive terms; issue/valid time and version changes; compatibility with each atmospheric engine needs testing |
| [gridMET](https://www.climatologylab.org/gridmet.html) climate context | Daily gridded NetCDF/remote subsets, lazy event-window reads | Retain dataset citation and current terms; daily support does not resolve subdaily wind or supply full 3D boundaries |
| [MTBS](https://www.mtbs.gov/faqs) final extent / severity | Event vector boundaries and raster products via published data access | Product metadata/citation/terms required; final extent is not daily growth. MTBS boundaries do not delineate unburned islands, so cannot silently serve as the same perimeter operator |
| [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/usfs/active_fire/) detection context | Time/area-bounded API or archive CSV/vector; secure credentials outside manifests if required | Cite sensor/version and FIRMS terms; thermal detection pixels are not fully burned footprints and cloud non-detection is not zero growth |
| [Fire VASE / FIRED lineage](https://github.com/CU-ESIIL/fire_vase) developmental references | Reviewed native date/increment records and versioned Parquet/GeoParquet lake subsets | Resolve original FIRED asset/version/rights and citation; upstream code publication does not grant lake redistribution; preserve support/gaps and count differences |
| [ESIIL AI-ready datasets](https://github.com/CU-ESIIL/AI_ready_datasets) representation methods | Versioned recipe, masks, train/test IDs, exact native references and bounded approved representations | Keep exact-native and cached baselines; no independent polygon-encoder validity implied by scalar-state utility tests |
| [Satellite Embedding V1](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL) optional landscape context | Earth Engine or documented cloud COG access; bounded annual embedding windows | CC-BY-4.0 and required Google/DeepMind attribution per catalog. Annual summaries can contain post-fire information: use only a demonstrably available pre-cutoff vintage in forecasts |
| Agency incident progression, stations, suppression logs, regional fuel maps and field/lidar plots | Event-specific provider metadata/API/approved extracts; GeoPackage/GeoParquet, CSV, LAS/LAZ or voxel arrays as appropriate | Source not yet selected. Negotiate privacy, redistribution, Indigenous data governance and spatial disclosure rules; do not assume open reuse |

Pre-fire imagery/embeddings and post-fire burn observations must be stored in separate
feature and label roles. Do not normalize prefix inputs by a completed fire's final
area or use same-year annual embeddings containing the fire as pre-ignition predictors.
Regional datasets outside the US require a new provider/rights review; US products do
not supply global coverage or regional fuel equivalence.

## Curation order and ownership

1. **Admin + analytics:** freeze event IDs, cohort selection/splits, observation operator,
   rights inventory and candidate-source manifests. Start with a small independently
   reviewed historical cohort with contiguous dated observations, not just final perimeters.
2. **Data stewards:** curate common terrain, fuels, ignition, weather, moisture and
   observation subsets for those same events. Check vintages, UTC and units; validate
   crosswalks. Version an immutable scenario manifest before dispatch.
3. **Model owners:** confirm native schemas/access and upstream reference cases; build
   transformations from the common scenario, retaining all model-specific settings.
   Begin with empirical/2D adapters, then add coupled-atmosphere and 3D-fuel cases with
   suitable field/atmospheric evidence and compute support.
4. **Admin:** dispatch pinned engines, accept verified bundles and retain durable
   evidence. **Analytics:** score matched cells, paired improvements and uncertainty.
   **Dashboard:** publish imported scores with missingness and evidence limits.
5. **Research extension:** add approved VASE trajectory descriptors and independent
   embedding tests only after the native observation and baseline paths are reproducible.

No source dataset has been ingested, no engine executed and no new scientific score
created by this audit. Model repositories remain unchanged.
