# Burnament data commons

Shared, streaming-first data access for all twelve modeling repositories and the
analytics benchmark. Administration orchestrates, `data_supply` owns source metadata
and read adapters, model repositories own native transformations, analytics scores,
and the public dashboard presents results.

```sh
pip install -e '.[dev,streams,elmfire]'
burnament-data catalog
burnament-data requirements --model elmfire
burnament-data plan --source fired-daily --event NATIVE_EVENT_ID
burnament-data terrain --bbox -105.31 40.01 -105.30 40.02 --limit 1
pytest
mkdocs build --strict
```

The canonical catalog is packaged under `src/burnament_data/catalog/`. It includes
the twelve-model requirements, source-pinned inventory and Fire VASE/FIRED source
registrations. No source datasets are checked in or bulk-downloaded by these commands.
See [benchmark workspaces](benchmarks/README.md), [streams](docs/streams.md), [model integration](docs/integration.md),
[required data](docs/requirements.md) and [source status](docs/sources.md).

Existing `firebench` contract tools and the ELMFIRE importer are preserved as inherited
utilities; this repository does not run an engine. The model container is a legacy
baseline, not the data-commons deployment runtime. No public data service is deployed.
