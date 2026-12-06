# Historical fire prediction

Curation status: **empty candidate collection; no approved scenarios**.

## Useful features

- Event-linked ignition time/location and initial burned footprint
- Time-aligned fuels, weather, topography and declared suppression context
- Dated cumulative reference perimeters, observation uncertainty and event joins
- Geographic/time-separated calibration, development and hidden evaluation splits

## Add a candidate

Add a sourced Polygon or MultiPolygon to `candidates.geojson` using the shared [candidate template](../candidate-template.json) and [curation convention](../README.md). Small discovery polygons live here; rasters, weather cubes and observation archives remain provider-hosted. Record bounded access through the canonical catalog, source versions, rights, citation and a consumed-subset receipt.

Native conversions and optimization remain model-owned; administration locks scenarios and budgets; analytics judges. This folder does not run models or confer tournament eligibility.

## Staged development event

[FIRED 427976](events/fired-427976.json) has six dated reference snapshots, eight daily weather variables and eight numeric landscape layers staged through the commons for FARSITE development. This is a source/access manifest, not a hosted data bundle or approval. First-observation geometry is a disclosed assimilated initial state, not a known ignition. Use the same adapters for bounded subsets; raw data remains local pending rights/durable-storage review.

## Long-duration development

[FIRED 429894: 60-day preparation](events/fired-429894-60d.json) supplies a larger development target: 65 observed calendar days with 61 available reference snapshots, a fixed 90 km domain, 61 daily weather dates and nine bounded windows per landscape layer. Observation gaps remain explicit. Actual 60-day native execution is pending JS2; short runs do not satisfy that requirement.
