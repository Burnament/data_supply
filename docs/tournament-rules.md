# Tournament rules — linked local copy

This is a generated offline copy of the [official administration rulebook](https://burnament.github.io/administration-/tournament-rules/). Administration owns changes; do not edit this copy independently. Check `config/tournament-rules.json` against the selected admin checkout before submitting.

---

# Official tournament rulebook

**Ruleset:** `burnament-tournament-v1`. **Status: proposed, not ratified.** This is the authoritative rulebook source in administration. No ranked entry can pass the new intake gate until the policy is explicitly ratified in a reviewed change. Existing integration tests and native smoke checks remain unranked. The machine policy is [tournament-rules.json](https://github.com/Burnament/administration-/blob/main/src/burnament_admin/tournament-rules.json); a campaign must pin its exact bytes and administration commit, not a moving branch.

## Authority, entry and changes

Administration owns rules, scheduling, eligibility and acceptance. Model repositories own genuine engine execution and adapters. Analytics recomputes measurements and ranks. The public dashboard renders those exports. All six competitions are separate: closest to 1/2 scaling, closest to 2/3 scaling, historical prediction, efficiency, largest simulated footprint and fastest simulated spread. No overall winner is inferred.

Entries must identify the model, engine source/release and full commit, executable/container digest, patches, complete configuration, seeds, input provenance and hashes, simulation time units, CRS, resolution and compute. Native smoke fixtures, synthetic contract examples, missing engines and placeholder hashes cannot enter rankings. Never label normalization as a model simulation.

Before launch, lock the campaign ID, rules digest, scenario digests, models/versions, seeds/replicates, deadlines, hardware, search and execution budgets, measurement cadence, observation holdouts, scoring implementation and tie policy. Proposed settings can be exercised in tests but produce no ranks. Changes after launch require a new campaign/version and recomputation of all affected entries; preserve old artifacts and reasons.

## Common submission requirements

- Return the versioned request/receipt bundle with manifest, cumulative projected-metre burned polygons, metric CSV and QA. Request identity, target repository/commit, cadence and hashes must match. Files must stay inside the bundle. Recompute metrics rather than accepting a claimed score.
- Declare native burn/arrival semantics, no-data rules, ignition footprint, holes, clipping, domain and time origin. No interpolation to conceal missing required snapshots; no duplicated, invalid, shrinking, nonfinite or wrong-CRS geometry. Each board may impose stronger requirements. Boundary-censored entries are ineligible for the present boards.
- Supply `parameters.tournament` with ruleset ID, rules SHA-256 and competition. Provide `review.json` bound to the canonical manifest hash and rules hash, with approved scope decisions for software rights, data rights, native execution, scenario validity and accounting. Each decision needs reviewer role, evidence reference and a non-placeholder evidence digest. These are auditable attestations: software cannot establish that the underlying license permits a use or that a reviewer is authorized.
- Include accounting version, effective scalar parameter inventory (fixed, fitted and learned dimensions), logical dataset/version inventory and asset bytes, wall/CPU/device/hardware/cache scope and known preparation/training costs. Unknown values stay null, never zero. Incomplete inventories can be disclosed but cannot win the corresponding simplicity board. Count logical sources separately from file count, and data volume separately from source count.
- Preserve failed attempts and report search expenditure. Do not cherry-pick a stochastic seed, hide training/preparation cost, use undisclosed private data, fabricate outputs or submit the same artifact as independent repetitions. Observation holdouts must stay outside calibration and selection.

## Board-specific fine print

**Scaling:** use the locked common measurement operator, area/time window, minimum snapshots and area range, endpoint coverage, anchored log regression, event/replicate aggregation and bootstrap. The 1/2 and 2/3 boards rank their respective target errors independently; matching either exponent is not proof of historic accuracy. [Exact analytics protocol](https://burnament.github.io/analytics/scoring/).

**Historical:** require observation identity, rights, projection, exact scheduled times and a documented initial condition. Compare model and persistence baseline on the same events; do not use future observed perimeters as model inputs. Missing events do not become zero error. FIRED increments must be accumulated by actual observation date; acquisition dates are not automatically ignition times. [Historical protocol](https://burnament.github.io/analytics/benchmark/).

**Efficiency:** compare complete scheduled cohorts and compatible hardware/device/accounting scope. Rank parameters, fitted dimensions, CPU/wall cost, dataset count and input bytes separately. Predictive-skill yield per CPU-hour or input GiB is not financial ROI; undefined denominators remain unranked. Keep emulation and native execution separate. [Efficiency protocol](https://burnament.github.io/analytics/efficiency/).

**Largest and fastest:** these are simulation stress tests with worldwide scenario eligibility, not operational guidance or forecasts. Largest means newly burned area at a fixed horizon, excluding initial burned area. Fastest means maximum increase in equivalent burned radius over a fixed observation interval; it measures bulk expansion, not maximum local head-fire velocity. Lock horizon, interval, initial footprint cap, resolution, domain area, common search/CPU budgets and scenario admissibility before ranking. Inputs must be physically documented, within engine applicability, and independently reviewed; do not increase ignition size, add later ignitions, alter the engine equations or fabricate forcing to win. Separate common-scenario and open-scenario interpretation; an open-scenario winner combines scenario selection with model behavior and does not establish superior accuracy. [Stress-test protocol](https://burnament.github.io/analytics/extremes/).

## Rights, disclosure, disputes and corrections

The [license dossier](https://burnament.github.io/administration-/licenses/) is research, not clearance. Permission for execution, public comparison, cloud use and redistribution must be reviewed for the exact engine and datasets. Keep restricted agreements/data outside public artifacts. Identify models without implying vendor/agency endorsement. Disclose sponsorship and conflicts with any approved public summary.

Until calendar deadlines and a named review/appeal authority are ratified, no final award is issued. Preserve the submission, rejection reason and rule version; offer an auditable correction/resubmission route before a locked deadline. An appeal must identify a rule or reproducibility error, not merely an unfavorable score. Do not silently replace results. Confirmed measurement errors require a dated correction and rerun of every affected entry; model modifications belong in a new versioned entry.

## Enforcement map

| Requirement | Automated enforcement | Human evidence still required |
| --- | --- | --- |
| Identity, schema, hashes, geometry and returned metrics | Shared contract and admin return verification | Engine/adapter interpretation |
| Rules version, ratification and required scoped reviews | Admin `rules.py` intake gate | Reviewer authority and substance of permission |
| Scaling/historical/efficiency eligibility and calculation | Analytics validators and regression tests | Scenario/observation validity and leakage review |
| Largest/fastest budgets, cadence and geometry-derived scores | Analytics stress-test validator/tests | Plausible scenario, complete search log and independent replay |
| Model repository discovery | Versioned `config/tournament-rules.json`, full offline rulebook copy and agent links, checked centrally | Review policy updates before adopting a new digest |

Run `PYTHONPATH=src python -m pytest` in administration and analytics. A test pass does not ratify rules or approve a license. Review records are required artifacts, not self-authenticating legal decisions.

Maintain local copies with `python automation/sync_rules.py --repo ../MODEL`; use `--check` for a read-only drift check. Shared quality/Pages checks call this verification through `check_rules_reference.py`. Update the packaged analytics reference alongside the generated repo reference. A campaign must pin a reviewed administration commit as well as these content digests before launch.
