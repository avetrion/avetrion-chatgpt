# Comparing recorded data

## Two runs: what changed, and what it did

`compare_runs` with `baseline` and `run`:

For example: `baseline` "…#12", `run` "…#13", and `signals` with "Output" and "Control
effort".

Per signal it returns both runs' `final`, `min`, `max` and `mean`, and a `difference`
(run minus baseline, over the time both cover):

| Field | Meaning |
|---|---|
| `rmsDifference` | typical size of the difference |
| `rmsDifferenceOfRange` | the same as a share of the baseline signal's range; `null` for a flat baseline |
| `maxAbsDifference`, `tMaxAbsDifference` | the largest difference and when it occurs |
| `meanDifference` | signed average: a persistent offset |
| `finalDifference` | difference at the end |
| `correlation` | 1 when the two have the same shape |

It also reports the **inputs that differ**, which is what makes a comparison
explainable:

- `settingsThatDiffer`: `stopTime`, `step`, `solver` and `tolerance`. A change of model
  variables is not listed here: read it with `get_run_inputs` on both runs.
- `diagramDifferences`: `parameters` (block, parameter, value in each run), blocks only
  in one of the runs, and the number of wires when it differs. A rewiring that keeps
  the number of wires does not show: compare `get_run_inputs`.

Reading the numbers:

- The tool gives no verdict: what counts as "the same" depends on the purpose. State
  the share of range and the largest difference, and judge against the user's
  tolerance. A share of range around 1e-6 is solver noise; a few percent is plainly
  visible on a plot.
- A large `maxAbsDifference` with a small `rmsDifference` is a short event: a shifted
  edge, a spike. Look at `tMaxAbsDifference` and analyse a span around it.
- A `correlation` near 1 with a large difference means the same shape at another scale
  or offset: check `meanDifference`.
- Signals are paired by node id, then by label. Runs of different simulations compare
  as long as their recorded signals share labels.
- Without `signals` the first 40 common signals are compared. `tStart` and `tEnd`
  restrict the comparison to a span.

## Several runs: a table

`tabulate_runs` puts 2 to 12 runs side by side, one row per run:

For example: `runs` with the handles "…#12", "…#13" and "…#14", `signals` with "Output",
and `metrics` with "overshootPercent", "settlingTime" and "peakAbs".

- `metrics` are the measures of the `run-and-tune` skill; without them `final`, `min`
  and `max`. Without `signals`, the first 6 signals of the first run.
- Each row carries the run's `settings`, so a table over a step-size study explains
  itself. A failed run is a row with `status: "error"`; a signal a run does not have
  reads *not recorded in this run*.
- Measures cover the whole run. For a span, use `measure_signals` per run.
- `iae`, `ise` and `itae` integrate the signal itself. To rank variants by tracking
  error, record the error signal with a Scope and tabulate that, or use
  `compare_signals` per run (below).

A sweep made with `sweep_parameter` is already such a table, and its rows hold the
handles for further comparison.

## A signal against a reference

`compare_signals` compares `signalB` with `signalA` (the reference):

- within one run: an output against its setpoint, a model against a reference model
  running beside it in the same diagram;
- across runs, with `runB`: a signal of one run against a signal of another, which may
  have different names.

It returns the same `difference` fields (B minus A) and `errorIntegrals`: `iae`
(integral of the absolute error), `ise` (of the squared error) and `itae` (of time
times absolute error, which penalises error that persists). These are the figures by
which controller variants are usually ranked.

## Delay and gain between two signals

`cross_correlate_signals` (`signalA` the input or reference, `signalB` the response,
`runB` for a signal of another run):

- `dominantLagS`: the shift at which the two agree best in absolute correlation.
  Positive: B lags A. `dominantCorrelation` says how well they agree at that shift, and
  its sign whether B is inverted.
- `alignedLinearFit`: `gain` and `offset` of B against the shifted A, with `rSquared`
  and `rmse`. A model that differs from a measurement only by a delay and a scale shows
  a high `rSquared` here and a poor `rmsDifference` in `compare_signals`.
- `bestPositiveLagS` is the shift of the most positive correlation and
  `bestNegativeLagS` that of the most negative one; either may be a negative number.
- The search covers shifts up to `maxLag` (a quarter of the common span by default, at
  most about half of it). A delay near that limit, or a signal without features (a
  constant, a pure ramp), gives no reliable lag: a constant gives `null`.
