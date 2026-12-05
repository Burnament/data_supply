# Synthetic example and QA

The bundled example contains square snapshots at 0, 60 and 120 seconds in EPSG:32613.
It is generated geometry, with no real input data and no simulation claim.

![Perimeter versus area for synthetic square snapshots.](assets/perimeter-area.svg)

| Time (s) | Area (m²) | Perimeter (m) | P/A (m⁻¹) |
| --- | --- | --- | --- |
| 0 | 10,000 | 400 | 0.0400 |
| 60 | 40,000 | 800 | 0.0200 |
| 120 | 90,000 | 1,200 | 0.0133 |

```sh
firebench normalize examples/run.json examples/perimeters.geojson results/example
```

The generated QA report passes manifest validation, CRS matching, unique elapsed times,
valid polygons and positive area for all three snapshots. Run the command to generate a
fresh report; this page describes the fixture rather than live tournament results.

The test suite verifies these exact area/perimeter values, hole boundaries, MultiPolygon
support and rejection cases. Add a real engine example here only with input provenance,
run identity, QA status and a clear explanation of scientific limitations.
