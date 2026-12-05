# Plug a model into the commons

1. Pin the reviewed `Burnament/data_supply` commit in the model environment; use
   `pip install "burnament-data-supply[streams] @ git+https://github.com/Burnament/data_supply.git@FULL_REVIEWED_SHA"`.
2. Inspect `burnament-data requirements --model MODEL_ID`. Reuse the shared scenario
   and source versions instead of acquiring an independent landscape silently.
3. Register the scenario's event ID, bounds, time window, forcing availability and
   native units. Plan each source request before materializing the bounded subset.
4. Retain the canonical source URL/version, subset receipt, requested support and
   all transformation settings. Convert to the engine's native format in the model
   repository. Record nearest/categorical versus continuous resampling explicitly.
5. Patch the resulting immutable subset hashes into the model run's `inputs`.
   Administration must review the shared scenario identity and accept the output.

Keep observation labels apart from model forcing. Fire VASE final-normalized values
and future FIRED footprints belong to evaluation. Prefix forecasts must never access
future labels or normalize by final observed area. If a historical footprint is an
initialization input, freeze the cutoff and label that use explicitly.

The commons receipt is not a native file adapter, fuel crosswalk, data license or
accepted run. Some simulators require local native input files; materialize only the
approved event subset once, then reuse it by content hash. This is compatible with
streaming-first source access. Never invent native parameters or claim a template
integration executes a simulator.

All twelve model input groups are in the packaged `model-requirements.json`; detailed
requirements and source provenance are in [the inventory](requirements.md). Regional
fuel crosswalks, canopy/voxel recipes, atmospheric forcing, suppression records and
ignition uncertainty still need curation. LANDFIRE, HRRR and 3D vegetation adapters
are planned; the code does not pretend those streams already exist.
