# Speed by transport and vector quantiles

Status: **measurement design requested; not implemented or ranked**. Current analytics ranks equivalent-radius expansion. These proposed additions need admin methods review and analytics implementation; none silently replaces the existing scoreboard.

## Required inputs and common support

Provide timestamped cumulative burned polygons and, where available, arrival-time fields and resolved active-front masks. Include ignition footprint/time, missing values, pixel size, CRS/units, fixed snapshot interval and holes/spotting/merger semantics. Preserve model-native evidence and a common, versioned resampling operator. Record uncertainty in reference timestamps and geometry; report unsupported cases as unavailable, never zero speed.

## Optimal-transport diagnostic

A proposed diagnostic is spatial Wasserstein-1 distance between consecutive normalized burned-area measures, divided by elapsed simulation seconds. Use a common metric grid and Euclidean ground cost in meters; report m/s and the burned-area change separately. A normalized measure has unit mass at each time: it describes redistribution of spatial shape and **is not a physical flame-front velocity**. New burning creates mass, so transporting unnormalized burned area with an ordinary balanced solver is not defined for unequal masses. An alternative unbalanced formulation needs a locked mass-creation penalty and separate interpretation, not an interchangeable value.

Lock support (cumulative area versus active front), mass weights, solver, tolerance, regularization, spatial resolution, time interval, zero-area policy and uncertainty method before comparing entries. Retain coupling/diagnostic hashes, marginal-error and convergence reports. Empty support, clipping, ignition changes or solver failure cannot yield a ranked speed. Source: [POT optimal-transport guide](https://pythonot.github.io/quickstart.html).

## Quantiles of displacement vectors

For a second proposed diagnostic, construct matched front displacements under one published correspondence rule. Record start/end points, dx/dy in meters, elapsed seconds, speed magnitude, direction, weight and quality flags. Prefer an area/arc-length or transport-mass weighting fixed in advance over raw vertex counts, which depend on polygon tessellation. Do not conflate shortest-boundary distance, head-fire speed, arrival-time-gradient velocity and OT barycentric displacement.

Report weighted P50/P90/P95/P99 of **vector magnitudes divided by elapsed seconds**, plus direction-sector summaries. This is a scalar quantile of vector speeds, not a uniquely defined multivariate vector quantile. If vectors come from an OT coupling, distinguish coupling-distance quantiles from barycentric-vector magnitudes: averaging opposing directions can suppress speed. Keep the coupling, weighting and quantile interpolation rule explicit.

A provisional robust fast-spread summary could be P95, accompanied by P50 and P99 and spatial support; the primary quantile remains an admin campaign decision. Lock minimum support, treatment of new spot ignitions/mergers and maximum allowed geometric error relative to displacement. Benchmark synthetic controls should include stationary shapes, known translation, radial growth, empty support and spot-ignition cases before scientific use.

Both diagnostics require matched temporal/spatial support across models. Expose them separately from equivalent-radius growth; never label one a validated operational spread speed merely because its units are m/s. The data commons stores the required inputs and provenance; analytics owns formulas, numerical verification and scoring.
