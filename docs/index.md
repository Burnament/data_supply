<div class="eyebrow">BURNAMENT / MODEL REPOSITORY TEMPLATE</div>

# Different fire models.<br>Shared evidence.

Compare how simulated fires grow, one perimeter at a time. This repository connects
model-specific computation to a common record of inputs, geometry and reproducibility.

[Run the example](getting-started.md){ .md-button .md-button--primary }
[Read the contract](contract.md){ .md-button }

!!! info "Template status · synthetic demonstration"
    No fire simulator or real observations are bundled. Example polygons demonstrate
    the pipeline; they do not measure model skill. Cloud execution and lake uploads
    require configuration in each model repository.

## From inputs to comparison

<div class="grid cards" markdown>

- **Discover & record**

    Stream or subset input assets. Preserve sources, licenses, citations and exact checksums.

- **Run & reproduce**

    Capture parameters, seed, code commit, container digest and execution environment.

- **Measure & inspect**

    Validate polygon snapshots, calculate area and perimeter, and retain QA with each run.

- **Connect & compare**

    Publish immutable bundles to a shared lake. Join standardized rows across model repositories.

</div>

## A visible chain of evidence

The demonstration grows a square from 100 to 300 metres on a side. Its area increases
from 10,000 to 90,000 m² while its perimeter increases from 400 to 1,200 m.

![Synthetic perimeter versus area: three square snapshots with increasing area and perimeter.](assets/perimeter-area.svg)

[Inspect the example and QA](examples.md)

## What every model contributes

A model adapter supplies elapsed-time polygon snapshots in a declared projected CRS.
The shared layer produces comparable metrics and a provenance-preserving bundle.
The tournament analysis must also match scenario, observation time, resolution and
measurement conventions before drawing conclusions.

[Set up a model repository](getting-started.md) · [Data lake and operations](operations.md)
