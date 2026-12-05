# Input data

Commit small manifests, not source rasters or sensitive data. Each run lists immutable
input URIs, SHA-256 checksums, license and citation. Use STAC asset URLs or cloud object
URIs where available. Model adapters should use range/window reads and stage only the
required subset. Record the checksum of the exact consumed subset and its parent source.
Do not put signed URLs or credentials into manifests. No external data is bundled.
