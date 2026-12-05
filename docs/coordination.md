# Administration directs; models return evidence

The tournament authority is the independent
[Burnament/administration- repository](https://github.com/Burnament/administration-).
It owns the model registry, reviewed experiment requests and canonical shared contracts.
This model repository owns its engine, input adapters, execution and output generation.
The proposal repository is historical evidence, not a runtime dependency.

## Request and return

The admin coordinator dispatches `.github/workflows/tournament.yml` with a versioned
request and a unique transport correlation ID. The worker checks the exact repository
and execution commit, input paths, run/model/scenario identity and expected snapshot times.
It returns the four-file run bundle plus a receipt as a named Actions artifact. Admin
pulls it back and verifies the hashes and recalculated polygon metrics before intake.
A failed worker cannot produce an accepted return.

`examples/request.json` shows the shared schema. Its zero commit is a fixture, deliberately
ineligible for admin dispatch. After committing/publishing this worker, administration
must pin its real reviewed SHA and a branch/tag resolving to that SHA. No live workflow
has been dispatched by this setup work.

The first supported action is `normalize`, which operates on prepared manifest/polygon
files already present in the worker checkout. It does **not** run ELMFIRE or fetch data.
A future `simulate` action must explicitly implement model-specific inputs, cloud runtime,
cancellation, output validation and failure handling before being added to the schema.

For a local transport-free fixture check:

```sh
python -m firebench.exchange examples/request.json results/local-return \
  --repository Burnament/elmfire --commit 0000000000000000000000000000000000000000
```

This validates the wiring with synthetic data. An artifact receipt is an integrity record;
GitHub run metadata supplies the remote origin check. Production runs need real provenance.
The worker does not receive a credential with write access to administration. Accepted
returns are copied into the admin workflow and need durable lake archival before expiry.

## Contract ownership

`src/firebench/schemas/` is a vendored version **1.0.0** snapshot. Administration owns its
future evolution. Both repositories install independently; neither imports files from a
sibling checkout. Adopt reviewed admin contract changes through ordinary pull requests,
retain compatibility tests and document version migrations.
