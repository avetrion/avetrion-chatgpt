# Study methods, inputs and budget

A **study** runs one saved simulation many times with different parameter values and
keeps every run as a **candidate**. One tool family serves ten methods. This skill
covers what they share; four skills go deeper: `monte-carlo`, `doe-and-surrogates`,
`pareto-and-robust-design`, `calibration-and-validation`.

For one parameter and up to 30 values, `sweep_parameter` is simpler and answers at
once (the `run-and-tune` skill).

## What this session may run

`get_design_exploration_config` answers `maxRuns` (the largest study), `maxParallel`,
and the lists of valid names: `methods`, `doeStrategies`, `monteCarloDistributions`,
`metrics` (for objectives and constraints) and `analysisMetrics` (for the analysis
tools).

Use live account limits. A study may reserve its run budget at launch.
Unused capacity can be returned at completion.

## Choose the method

| Question | `method` | Needs |
|---|---|---|
| What happens over a grid of values? | `parameterSweep` | levels per parameter |
| How does the response behave over the whole space; which inputs matter? | `doe` | a `doeStrategy` |
| Which of many inputs matter at all? | `morrisScreening` | at least 2·(parameters + 1) runs |
| How much does the result scatter under tolerances? | `monteCarlo` | a distribution per input |
| Best controller gains? | `controllerTuning` | 1 objective or more |
| Best value of one objective, few runs? | `bayesianOptimization` | 1 objective or more |
| Trade-off between competing objectives? | `multiObjectiveOptimization`, or `nsga2` with a large budget | 2 objectives or more |
| Parameters that make the model match measured data? | `calibration` | measurements as CSV text |
| A design that still works when parameters scatter? | `robustOptimization` | 1 objective or more |

`plan_design_exploration` recommends a method and a budget for a `goal` (`screening`,
`response_surface`, `space_filling_doe`, `uncertainty`, `single_objective`,
`multi_objective`, `controller_tuning`, `calibration`, `robust`). It also returns
`starterParameters` with bounds around the present values, `starterObjectives`,
constraints made from the simulation's saved requirements, and `warnings`. Its
`recommendedRuns` fits the server's limit; `scaledUpRuns` is what the method would like
on a server that allows it.

## Parameters

`list_variable_parameters` lists the numeric parameters of every block with their
present values, the solver settings, and the recorded signals. Then each parameter of
the study is an object.

For example: `block` "Controller", `param` "kp", `min` 0.5, `max` 20, `logScale` true and
`unit` "-". About its fields:

- `block` is an id or a unique label; `param` a numeric parameter key. A solver setting
  is varied with `setting` (`stopTime`, `step` or `tolerance`) instead. A model variable
  is varied through the block parameters that use it, or by sweeping with
  `settings.variables` on single runs.
- `min` and `max` are required (except for a Monte Carlo input with a `distribution`).
  Bounds are the most important choice of a study: too wide wastes runs on absurd
  designs and failed simulations; too narrow hides the optimum at an edge. A best
  candidate on a bound warrants review before any proposed change.
- `logScale: true` for a parameter that spans a decade or more (needs `min` > 0);
  `integer: true` for whole numbers; `nominal` when the reference value is not the
  present value.
- Each parameter gets an **id**: `block:<block id>:<param>` or `setting:<name>`.
  Answers name inputs by label; `predict_surrogate`, `predict_surrogate_grid` and the
  robust settings take ids. `get_design_exploration` lists them under `parameters`.
- `fixedParameters` holds other values for the whole study without saving them, and
  `settings` overrides the solver settings for it.

## Objectives and constraints

An example with one objective and two constraints. The entry of `objectives`: `signal`
"Error", `metric` "itae", `goal` "minimize", `tStart` 1. The entries of `constraints`:

| `signal` | `metric` | `op` | `limit` | `tStart` |
|---|---|---|---|---|
| Output | `overshootPct` | `le` | 10 | 1 |
| Control effort | `peakAbs` | `le` | 10 | |

What holds for them:

- **Metrics** of objectives and constraints: `rms`, `peakAbs`, `max`, `min`, `mean`,
  `std`, `final`, `peakToPeak`, `integralAbs`, `integralSq`, `itae`, `overshootPct`,
  `settlingTime`, `riseTime`. These are **not** the names of the analysis tools: here it
  is `overshootPct`, `integralAbs`, `integralSq`; there `overshootPercent`, `iae`,
  `ise`. A wrong name is refused with the list.
- **`goal`**: `minimize` (the default), `maximize`, or `target` with `targetValue`.
  Spell it exactly: an unknown goal is taken as `minimize`.
- **Window**: `tStart` and `tEnd`. The step metrics are taken over the window from its
  first sample: `settlingTime` counts from the window's start, `overshootPct` is
  relative to the change from the first to the last sample. Set `tStart` to the time of
  the step.
- **Signals** are recorded signals, by label or node id. A study that names a signal
  the simulation does not record is stopped after its first run, with the reason in
  `ceilingStopReason`.
- **Constraints**: `op` is `le`, `ge` or `between` (`limit`, `upperLimit`). A candidate
  is `feasible` when it meets all of them. Its `constraintMargins` are **negative or
  zero when satisfied and positive when violated** (for `le`: measured value minus
  limit).
- **Ids**: `obj_1`, `obj_2`, … and `con_1`, … in the order given.
- **Omitted objectives are filled in**: the tool picks an RMS objective on a recorded
  signal it judges to be an error. For a sweep, a DoE or a Monte Carlo that is harmless
  (the analysis tools work on any signal and measure); for an optimization always state
  the objective.
- A run whose objective or constraint cannot be measured (no samples in the window, a
  run that stops early) counts as a failed run, not as an infeasible one.

## Budget

`numRuns` is the number of candidates (10 when omitted). What it buys:

| Method | Runs |
|---|---|
| `parameterSweep` | the full grid: the product of the levels of all parameters (`sweepSteps`, default 3, or the length of `sweepValues`), plus one with `includeBaseline: true` when all nominal values are available. `numRuns` is ignored. `min` and `max` are required even with `sweepValues` |
| `doe`, `monteCarlo` | `numRuns` points |
| `morrisScreening` | whole trajectories of (parameters + 1) runs; at least 2 trajectories |
| the six search methods | `numRuns` candidates, normally including the baseline, plus one replay when finalist verification is enabled and a finalist is available |
| `robustOptimization` | `numRuns` × training scenarios + validation scenarios + 1 |
| `calibration` | at least parameters + 2 |

- The size limit (`maxRuns`) applies to candidates; the daily allowance to simulations.
  A robust study of 10 candidates with 4 training and 4 validation scenarios passes a
  limit of 35 and costs 45 runs.
- A search may finish below `numRuns` when it has converged; the unused runs are given
  back.
- Typical refusals: *A study runs between 1 and N simulations…* (too large for
  `maxRuns`), *… needs N simulation runs and you have M left today* (HTTP 429: tell the
  user), *You already have 2 Design Exploration studies running*.

## Example launch specification

An example of the arguments of `start_design_exploration`: the `simulationId`, `method`
"bayesianOptimization", `numRuns` 20, `seed` 7, `waitSeconds` 120.

Its `parameters`:

| `block` | `param` | `min` | `max` | `logScale` |
|---|---|---|---|---|
| Controller | `kp` | 0.5 | 20 | true |
| Controller | `ki` | 0.1 | 20 | true |

Its `objectives`: one entry with `signal` "Error", `metric` "itae", `goal` "minimize" and
`tStart` 1.

Its `constraints`: one entry with `signal` "Output", `metric` "overshootPct", `op` "le",
`limit` 10 and `tStart` 1.

Other options: `seed` (give one to make a study repeatable; otherwise the server picks
one and reports it), `maxParallel` (larger waves finish sooner but give a search fewer
rounds to learn from), `initialSamples` (the space-filling start of the Bayesian
methods), `maxWallTimeMs` and `maxComputeMs` (ceilings that stop the study),
`idempotencyKey` (a repeated call with the same key returns the first study instead of
starting another).
