# Results

Generated bundles are ignored. Keep one immutable directory per run; upload completed
bundles to the configured object store only after QA passes. Each bundle contains
manifest.json, perimeters.geojson, metrics.csv and qa.json. Small synthetic fixtures
live in examples/. Large outputs belong in the lake, not Git.
