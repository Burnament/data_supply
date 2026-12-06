# Data organized by benchmark

The [benchmark workspace](https://github.com/Burnament/data_supply/tree/main/benchmarks) contains one folder per competition, each with a curation guide and an empty candidate polygon collection.

| Benchmark | Candidate data workspace |
| --- | --- |
| Scaling toward ½ | [scaling-half](https://github.com/Burnament/data_supply/tree/main/benchmarks/scaling-half) |
| Scaling toward ⅔ | [scaling-two-thirds](https://github.com/Burnament/data_supply/tree/main/benchmarks/scaling-two-thirds) |
| Historical fire prediction | [historical](https://github.com/Burnament/data_supply/tree/main/benchmarks/historical) |
| Simplicity and resource efficiency | [efficiency](https://github.com/Burnament/data_supply/tree/main/benchmarks/efficiency) |
| Largest simulated fire | [largest](https://github.com/Burnament/data_supply/tree/main/benchmarks/largest) |
| Fastest simulated spread | [fastest](https://github.com/Burnament/data_supply/tree/main/benchmarks/fastest) |

The folders share the canonical source catalog and streaming adapters. They provide places to add reviewed region polygons, feature rationales, source references, rights, temporal support and missing-input notes; they do not bundle fuel/weather rasters or approve new scenarios. Known historical fire footprints must be checked against dated fuel continuity before being described as suitable large-fire domains.

The fastest workspace includes a [transport and vector-quantile methods design](https://github.com/Burnament/data_supply/blob/main/benchmarks/fastest/speed-methods.md). These are proposed diagnostics, not implemented analytics scores. Current equivalent-radius scoring remains in place.

[Source catalog](sources.md) · [Streaming access](streams.md) · [Model integration](integration.md)
