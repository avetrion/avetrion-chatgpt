# Experiments, screening and predictions

`plan_design_exploration` with `goal` `screening`, `response_surface` or
`space_filling_doe` (and `parameterCount`) recommends the method and the strategy, and
lists under `classicalDoeRunSizesForK` how many runs each classical design takes for
that number of parameters. Its `recommendedRuns` is the default budget of 10 unless
`budgetRuns` is given; `scaledUpRuns` is the size of a fuller design within the
server's limit.

**Declare the objectives.** A surrogate, the study's own `sensitivity` and the
interaction analysis by objective exist only for declared objectives. Without them the
tool adds an RMS objective on a signal of its choosing.

## Choosing the design

`method: "doe"` with `doeStrategy`:

| Strategy | Points | Good for | Limits |
|---|---|---|---|
| `sobol` (default) | any `numRuns`; most even at 8, 16, 32 | filling the space evenly; surrogates; adding a second study later | no exact corner or centre points |
| `lhs` | any `numRuns` | filling the space; each parameter's range is covered evenly | pairs of parameters less evenly than Sobol |
| `fullFactorial` | levels^parameters: 2 levels need 4, 8, 16, 32 runs for 2 to 5 parameters; 3 levels 9, 27 | all interactions, exactly | grows fast; refused when two levels do not fit `numRuns` |
| `centralComposite` | corners, face centres and centre: 9, 15, 25 for 2, 3, 4 parameters | a quadratic response surface (curvature) | 5 parameters need 43 |
| `boxBehnken` | edge midpoints and centre: 13, 25 for 3, 4 parameters | a quadratic surface without the extreme corners | 3 parameters or more (with 2 it becomes a central composite) |

- Set `numRuns` to the design's own size. A classical design larger than `numRuns` is
  cut to a selection of its points and a smaller one is filled up, and either loses the
  design's balance. `preview_design_exploration` shows `totalPlannedRuns` and the first
  rows without running anything.
- The central composite here is face-centred: its points stay inside the bounds.
- A DoE has no baseline run and no replay unless asked; `includeBaseline: true` makes
  run 1 the present design and takes one of the `numRuns`.
- As a rule of thumb a space-filling design wants about ten runs per parameter for a
  usable surrogate: three parameters fit one study, six do not. Screen first.
- A grid of chosen levels is `method: "parameterSweep"`: `sweepSteps` or `sweepValues`
  per parameter (and `min`, `max` in any case). Its size is the product of the levels:
  three parameters at three levels are 27 runs.

An example of the arguments of `start_design_exploration`: the `simulationId`, `method`
"doe", `doeStrategy` "centralComposite", `numRuns` 15, `seed` 3, `waitSeconds` 120.

Its `parameters`:

| `block` | `param` | `min` | `max` |
|---|---|---|---|
| Controller | `kp` | 1 | 10 |
| Controller | `ki` | 0.5 | 8 |
| Controller | `kd` | 0 | 1 |

Its `objectives`:

| `signal` | `metric` | `goal` | `tStart` |
|---|---|---|---|
| Error | `itae` | `minimize` | 1 |
| Control effort | `peakAbs` | `minimize` | |

## Screening many parameters: Morris

`method: "morrisScreening"` changes one parameter at a time along random paths
(trajectories) through a four-level grid, and measures the effect of each step.

- **Budget**: each trajectory takes parameters + 1 runs and at least 2 trajectories are
  needed, so `numRuns` must be at least 2·(parameters + 1). Only whole trajectories
  run. With 35 runs: 6 parameters get 5 trajectories, 10 parameters 3, 16 parameters 2.
  More trajectories give tighter intervals; 2 give a rough ranking only. The default of
  10 runs screens at most 4 parameters.
- **Result**: the study's `morris`, on the **first objective only**: per parameter
  `muStar` (mean size of its effect: the importance), `mu` (mean signed effect: the
  direction, when `mu` and `muStar` are close in size), `sigma` (how much the effect
  varies from place to place: large against `muStar` means non-linearity or
  interaction), `muStarCiLow` / `muStarCiHigh` (a 95 % interval), `rank` (1 = most
  important) and `inactive` (the interval says the effect is negligible).
- Effects are per whole range of each parameter, so they depend on the bounds chosen.
- The entries come in the order of the study's parameters: sort by `rank`.
- Check `inactive` parameters before proposing a narrower design.

## Reading effects

- **The study's `sensitivity`** (in `get_design_exploration` and the wait summary), per
  declared objective: `pearson`, `spearman`, `standardizedBeta`, `varianceShare` and
  `rank` per parameter, and `linearR2` (how much a straight-line model explains).
  `sobolFirst` and `sobolTotal` are added when the fitted model has at least four points
  per parameter and at least 12 (and no more than 16 parameters); they come from the
  surrogate, not from extra runs. `sobolTotal` well above `sobolFirst` means the
  parameter acts through interactions.
- **`design_exploration_sensitivity`** does the same for any recorded signal and
  analysis measure (`signal`, `metric`), with `chanceLevel`: a correlation smaller than
  that is noise. At 15 runs the chance level is 0.52: only strong effects show.
- **`design_exploration_dependence`** (`input`) shows the measure along one parameter in
  groups of runs: the shape of the effect (rising, saturating, with an optimum).
- **`design_exploration_interactions`** (by `objective`, or `signal` and `metric`)
  fits main effects, each parameter's curvature and each pair's interaction on inputs
  scaled to −1…+1:
  - `mainEffects` (`mainStdCoeff`), `quadraticCurvature` (`quadraticStdCoeff`, `shape`:
    `convex_u_shaped` has an interior minimum, `concave_inverted_u` an interior
    maximum), `twoFactorInteractions` (`interactionStdCoeff`, `quadrantMeans`: the
    mean result in each corner of the pair).
  - `rSquaredLinearMainEffects` against `rSquaredFullSecondOrder`: the gain is how much
    interactions and curvature add. The second-order figure exists only with enough
    runs: 7 for 2 parameters, 11 for 3, 16 for 4, 22 for 5.
  - `shape` is stated for every parameter whether or not its curvature is real: read
    the size of the coefficient against the main effects.
- Effects are those over the ranges studied. A parameter that matters little here may
  matter a great deal outside its bounds.

## The surrogate

After three succeeded runs the study fits a Gaussian process per declared objective
(and per constraint, for feasibility), and refits as runs arrive. `surrogates` in
`get_design_exploration` lists them with `trainedPoints`, `looR2`, `looRmse`, `looMae`
and `lengthScales`.

**Judge it before using it**: `design_exploration_surrogate_diagnostics`.

| Field | Meaning |
|---|---|
| `looR2` | how well each run is predicted from the others (leave-one-out): 1 is perfect, 0 no better than the mean |
| `fidelityVerdict` | `high_fidelity` (`looR2` from 0.85), `moderate_fidelity` (from 0.60), `low_fidelity_needs_infill` |
| `normalizedRmseOfRange` | the typical prediction error as a share of the objective's range |
| `meanPredictionBias` | systematic over- or under-prediction |
| `within1SigmaShare`, `within2SigmaShare`, `uncertaintyCalibration` | whether the stated uncertainty is honest: `well_calibrated`, `overconfident_narrow_sigma` (errors larger than it claims) or `conservative_wide_sigma` |
| `rankedLengthScales` | shortest first: the parameters along which the objective changes fastest |
| `worstLooOutliers` | the runs it predicts worst, with their inputs: often a region where the response changes abruptly |

- High fidelity supports ranking inside the sampled region. Moderate fidelity
  may support trends. For `low_fidelity_needs_infill` rely on observed runs
  and propose additional measurements only where they would help.
- A DoE study cannot be resumed (the tool's own text may suggest it): more points mean
  a new study, with another `seed` so the points differ.
- An objective that jumps (a response that is stable in part of the box and unstable in
  the rest, a settling time that hits the end of the run) fits badly. Restrict the box
  to the well-behaved region, or study a smoother measure of the same thing.

**Query it**:

- `predict_surrogate` at one point: `inputs` keyed by **parameter id**
  (`block:<block id>:<param>`; the study's `parameters` list them). Parameters left out
  take their nominal value. Per objective it returns `mean` and `stdDev`; for a
  constraint the `mean` is the predicted margin (negative is satisfied) with
  `feasibilityProb`, and `overallFeasibilityProb` combines the constraints.
- `predict_surrogate_grid` over two parameters (`objectiveId`, `xParamId`, `yParamId`,
  `fixedInputs` for the others, `resolution`): `means` and `stdDevs` as a table with
  one row per y value, and `minMean`, `maxMean`, `maxStd`. The response surface in
  numbers: where the valley is, and where the model is unsure (`stdDevs` high, far
  from any run).
- `batch_predict_surrogate` ranks up to 64 candidate `points` (keyed by id or label) by
  one objective, those likely feasible first (`minFeasibilityProb`). The ranking uses
  the predicted mean only: look at `stdDev` before trusting a winner.

## Follow-up preview

For example: `sourceStudyId` (the id of the finished study), `topParameters` 3,
optional `zoomFraction` 0.4 and `dryRun` true. The default zoom fraction
is 0.4. A preview computes the following.

- Inspect the reported ranking method, which can use Morris `muStar`, a Sobol
  total index, variance share or correlation. The follow-up keeps the top
  `topParameters` active and locks the others to the best feasible candidate.
- It centres a box on the best candidate with `zoomFraction` of each kept parameter's
  range, widened to hold the best `eliteFraction` of the candidates, inside the
  original bounds.
- `dryRun: true` returns `activeParameters` (with `previousRange` and `narrowedRange`)
  and `lockedParameters` without starting anything. Omitting `dryRun` starts
  a new study against the current saved model. It drops `fixedParameters`
  and `settings` overrides. Plan an explicit specification to retain them.
