# Distributions and uncertainty estimates

The following example sizes illustrate precision. Check live `maxRuns`.

## Distributions

Each uncertain input is a parameter with a `distribution`:

| `kind` | Give | Use for |
|---|---|---|
| `uniform` | `min` and `max`, or `plusMinusPercent` | a tolerance band with no preferred value |
| `normal` | `stdDev` or `stdDevPercent`; `mean` (default: the present value); optional `min`, `max` cut-offs | variation of a manufactured quantity |
| `logNormal` | `mu`, `sigma` of the logarithm; optional `min`, `max` | positive quantities spanning a wide range |
| `triangular` | `min`, `max` or `plusMinusPercent`; `mode` (default: the present value) | a best guess with hard limits |
| `bernoulli` | `p`, `low`, `high` | an on/off condition |
| `discrete` | `values`, optional `weights` | a few distinct cases |
| `constant` | `value` | holding an input fixed while keeping it in the table |

- `plusMinusPercent` and `stdDevPercent` are relative to the parameter's present value
  in the diagram; they are refused when that value is 0 or not a number (give explicit
  bounds).
- For ±5 % at three standard deviations, `stdDevPercent` is about 1.7.
  A hard ±5 % band bounds the values but does not determine their probabilities.
  Ask whether a uniform distribution with `plusMinusPercent: 5` is appropriate.
- A parameter with only `min` and `max` is drawn uniformly between them.
- A solver setting can be an input too (`setting` instead of `block` and `param`).
- An unbounded `normal` can draw values that are not physical (a negative mass): add
  `min` and `max`.

## Specify, preview, start

An example of the arguments of `start_design_exploration`: the `simulationId`, `method`
"monteCarlo", `numRuns` 35, `seed` 11, `waitSeconds` 120.

Its `parameters`, each with a `distribution`:

| `block` | `param` | `distribution` |
|---|---|---|
| `mass` | `mass` | `kind` "normal", `stdDevPercent` 3, `min` 0.8, `max` 1.2 |
| `spring` | `stiffness` | `kind` "uniform", `plusMinusPercent` 10 |
| `damper` | `damping` | `kind` "triangular", `plusMinusPercent` 20 |

Its `objectives`: one entry with `signal` "Mass position (m)", `metric` "peakAbs" and
`goal` "minimize".

Its `constraints`: one entry with `signal` "Mass position (m)", `metric` "peakAbs", `op`
"le" and `limit` 0.15.

What to know about them:

- **`preview_design_exploration`** with the same arguments (without `waitSeconds`)
  shows, per input, the range and mean actually drawn (`inputSummary`) and the first
  rows, without running anything. Check that the drawn ranges are what was meant. When
  only a preview was asked for, skip the nominal run and stop here.
- **`samplingMethod`**: `lhs` (Latin hypercube, the default) spreads the sample evenly
  over each input's distribution and gives steadier statistics from few runs; `random`
  is plain independent sampling.
- **`seed`**: give one, so the study can be repeated exactly. Another seed gives an
  independent sample.
- **Objectives and constraints are optional** here. Declaring the quantity of interest
  as an objective makes the study compute its `sensitivity` and a fitted model for it;
  declaring a limit as a constraint marks each run `feasible` or not, so `feasibleCount`
  over the succeeded runs is the yield at a glance. The names of these metrics are the
  study family's (`overshootPct`, `integralAbs`). Without objectives the tool fills in
  an RMS objective on a signal of its own choice. Check that signal before
  interpreting objective-based rankings.
- A Monte Carlo study has no baseline run and no replay unless asked
  (`includeBaseline: true` makes run 1 the nominal design, within `numRuns`).

## First look

From the summary: `succeededRuns`, `failedRuns`, `feasibleCount`.

- **Failed runs are a result.** A run fails when the simulation fails or a declared
  measure cannot be taken. `get_design_exploration` (`includeCandidates: false`) lists
  the commonest messages under `errorSummary`;
  `list_design_exploration_candidates` with `status: "error"` shows which inputs they
  had. A design that cannot be simulated in a corner of its tolerance range may be a
  design that does not work there, or a model that is too fragile: find out which
  before reporting statistics of the runs that succeeded.

## The analysis tools

Use `studyId`. Most measures use `signal` and a `metric` of the **analysis family**, including `final`,
`min`, `max`, `mean`, `rms`, `peakAbs`, `overshootPercent`, `settlingTime`, `riseTime`,
`valueAt` (with `atTime`), and the others `get_design_exploration_config` lists under
`analysisMetrics`. `tStart` and `tEnd` restrict the span. They work on any recorded
signal. Use `requirements` for yield, skip `metric` for envelopes and
provide `baselineStudyId` for comparisons.

| Question | Tool | Read |
|---|---|---|
| How much does it scatter? | `design_exploration_statistics` | `distribution`: `mean` with `meanConfidence95`, `std`, `coefficientOfVariation`, `min`, `p5`, `p50`, `p95`, `max` (other `percentiles` on request; up to 8 `signals` per call) |
| What shape has the distribution? | `design_exploration_histogram` | `bins` with `from`, `to`, `runs`, `share`: skew, two humps, a tail |
| What does the signal's band look like over time? | `design_exploration_envelope` | rows of time with `mean`, `min`, `p5`, `p50`, `p95`, `max`; `widestSpread` says when the runs differ most |
| How often are the limits met? | `design_exploration_yield` | per requirement and for `all`: `runsMeeting`, `of`, `share`, `confidence95` |
| Which runs are the worst? | `design_exploration_extremes` | `lowest` and `highest` with each run's `runIndex` and `inputs` |
| Which inputs cause the scatter? | `design_exploration_sensitivity` | `inputs` ordered by strength: `spearman`, `pearson`, `standardizedCoefficient`; `rSquaredOfLinearFit`; `chanceLevel` |
| How does the result depend on one input? | `design_exploration_dependence` | `groups` of runs along the `input`, each with `mean`, `min`, `max` |
| Do inputs act together? | `design_exploration_interactions` | `twoFactorInteractions`, `quadraticCurvature` |
| Is the sample large enough? | `design_exploration_convergence` | the mean and its `halfWidthOfMean95` as runs accumulate |
| Did a design change help? | `compare_design_explorations` | `change.meanShift`, `stdRatio`, `kolmogorovSmirnov.verdict` |

**Yield**, the usual headline, comes from `design_exploration_yield`.

Pass the `studyId`, and one entry in `requirements` per row of this example:

| `name` | `signal` | `metric` | `max` |
|---|---|---|---|
| Peak position | Mass position (m) | `peakAbs` | 0.15 |
| Settles | Mass position (m) | `settlingTime` | 2 |

How the runs are counted:

- A run meets a requirement when its measure exists and lies within `min` and `max`. A
  response that never settles does not meet a settling-time limit.
- Runs that failed to simulate count as not meeting the requirements, unless
  `ignoreFailedRuns` is set. Say which was used.
- `inputsOfRunsNotMeeting` compares the inputs of failing and passing runs
  (`shiftInStdDevs`): the inputs whose values set the failing runs apart. That is the
  first clue to the cause; `firstRunsNotMeeting` gives run numbers to look at with
  `get_design_exploration_candidate`.

**Sensitivity**:

- A correlation whose size is below `chanceLevel` (two over the square root of the
  number of runs: 0.34 at 35 runs) is not distinguishable from chance. Report only the
  inputs clearly above it.
- When `rSquaredOfLinearFit` is low, a `fitNote` says the dependence is not linear:
  trust `spearman`, and look at `design_exploration_dependence` for the inputs that
  matter.
- Sensitivity here is relative to the distributions given: an input with a tight
  tolerance ranks low even if the model is very sensitive to it.

## How far a small sample goes

- **Mean**: `meanConfidence95` is its uncertainty; `design_exploration_convergence`
  shows it shrinking, and `final.halfWidthAsShareOfMean` puts it in proportion. The tool
  gives numbers, not a verdict: the sample is large enough when that half-width is
  small against the margin to the limit.
- **Percentiles**: `p5` and `p95` of 35 runs rest on the two most extreme runs at each
  end. Quote them as estimates.
- **Yield**: always quote `confidence95`. With all of 35 runs passing, the interval
  still reaches down to about 90 %: such a study cannot show a yield of 99 %. With 10
  runs passing out of 10 it reaches down to about 72 %.
- **Rare failures** (one in a thousand) are beyond a study of this size. Then argue
  from margins instead: how many standard deviations lie between the mean and the limit
  (`mean`, `std`), and what the worst run looks like.

Additional sampling needs a separate budget. Use `compare_design_explorations`
to compare independent seeds side by side or use a matched seed to compare
two variants. For a design less sensitive to variation, consider a
`robustOptimization` study with separate validation.
