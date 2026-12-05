# Bring a model to the tournament

## Run the shared example

```sh
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev,elmfire]'
firebench validate examples/run.json
firebench normalize examples/run.json examples/perimeters.geojson results/demo
pytest
mkdocs serve
```

The example needs no credentials, model executable or external download. It writes
four files in `results/demo`; pick a new output directory when rerunning.

## Customize a derived repository

1. Set the site title in `mkdocs.yml`; optionally add your repository URL and Pages URL.
2. Document the engine version, installation, software license and supported hardware.
3. Extend `containers/model/Dockerfile` with the engine and its dependencies. Pin the
   production runtime and record the built image digest; the baseline only runs shared tools.
4. Add model-specific code in a separate package under `src/` (or standard `R/` for R).
   Keep `firebench` as the shared interchange layer.
5. Create scenario manifests for the tournament's agreed fire size classes, forcing,
   ignition, grid resolution, duration and snapshot cadence. Put realized settings in
   `parameters`, with units in parameter names or nested unit/value fields.
6. Implement and test the adapter described in [the contract](contract.md). Never
   silently repair geometries, change units or drop missing times.
7. Configure cloud execution and storage following [operations](operations.md), then
   replace synthetic website examples with reviewed outputs and their provenance.

## Container smoke test

```sh
docker build -f containers/model/Dockerfile -t burnament-model .
docker run --rm burnament-model
```

The default command validates the example manifest. To normalize into a host volume,
ensure it is writable by UID 10001 and mount it at `/results`, then run:

```sh
docker run --rm -v "$PWD/results:/results" burnament-model \
  normalize examples/run.json examples/perimeters.geojson /results/demo
```

Real engine installation, input acquisition, simulator execution and lake publication
are adapter responsibilities. The template does not claim to execute a fire simulation.
