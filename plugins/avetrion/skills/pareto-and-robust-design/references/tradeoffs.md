# Competing objectives and robust optimization

## Several objectives

Use a multi-objective study when two aims pull against each other and the user has not
said how to weigh them: speed against overshoot, tracking error against control effort,
performance against energy. If one aim is really a limit (*effort must stay below
10*), make it a **constraint** and keep one objective: the search is cheaper and the
answer is one design.

| `method` | When |
|---|---|
| `multiObjectiveOptimization` | the default: learns a model and places each run where it improves the front; right for budgets of tens of runs |
| `nsga2` | an evolutionary search with a population of at least 12: within 35 runs it gets fewer than three generations, so it suits only servers with a much larger run limit |

An example of the arguments of `start_design_exploration`: the `simulationId`, `method`
"multiObjectiveOptimization", `numRuns` 30, `seed` 5, `waitSeconds` 180.

Its `parameters`:

| `block` | `param` | `min` | `max` | `logScale` |
|---|---|---|---|---|
| Controller | `kp` | 0.5 | 20 | true |
| Controller | `ki` | 0.1 | 20 | true |

Its `objectives`:

| `signal` | `metric` | `goal` | `tStart` | `label` |
|---|---|---|---|---|
| Error | `itae` | `minimize` | 1 | Tracking error |
| Control effort | `peakAbs` | `minimize` | | Peak effort |

Its `constraints`: one entry with `signal` "Output", `metric` "overshootPct", `op` "le",
`limit` 15 and `tStart` 1.

What holds for such a study:

- At least two objectives; more than three make a front that few runs cannot cover.
- The objectives must compete. Two that improve together give a front of one point.
- Run 1 is the baseline (the present design); the best design is replayed once at the
  end (one run more than `numRuns`). `initialSamples` sets how many runs fill the space
  before the search starts (by default twice the number of parameters plus two).

### Reading the front

- The study's `pareto`: `paretoIndices` (the run numbers on the front),
  `recommendedIndex`, `hypervolume` (0 to 1: the share of the objective space the front
  dominates; it rises as the front improves, and `convergence` shows it per wave),
  `utopiaPoint` and `nadirPoint` (the best and worst value of each objective on the
  front), `feasibleCount`.
- `list_design_exploration_candidates` with `paretoOnly: true` lists the front with
  inputs and objective values; `sortByObjective` orders it. Each candidate has
  `isParetoOptimal` and `paretoRank` (1 = on the front).
- **`design_exploration_pareto_tradeoffs`** turns the front into a trade-off:
  - `orderedParetoFrontier`: the front ordered by the first objective.
  - `marginalTradeoffs`: between neighbours, `objectiveDeltas` and
    `marginalRateObj2PerObj1`: how much of the second objective one unit of the first
    costs there. Where the rate changes sharply is the knee.
  - `kneeCandidate`: the front's design nearest the ideal corner with all objectives
    weighted equally, with `vsBaselineRun` (each objective at baseline and at the knee,
    `changePercent`).
- **Two "best" designs exist and can differ**: `pareto.recommendedIndex` honours the
  objectives' `weight`; `kneeCandidate` does not. Say which one you report.
- `weight` changes only which design on the front is recommended, not the front.

Present a front as a short table (three to six designs spanning it: the best for each
objective, the knee, the baseline) with inputs and objective values, and state the
exchange rate in words. The choice along the front is the user's.

## Constraints, and studies that find nothing feasible

A constraint is `signal`, `metric`, `op` (`le`, `ge`, `between`) and `limit`
(`upperLimit`). The metric names are the study family's (`overshootPct`, `peakAbs`,
`settlingTime`, `max`, …).

- A candidate is `feasible` when every constraint holds in its run.
- `constraintMargins` (in `get_design_exploration_candidate`): per constraint, **zero or
  negative when satisfied, positive when violated**, in the units of the measure (for
  `le`: value minus limit). `constraints` holds the measured values themselves.
- `constraintViolations` adds, per violated constraint, `scaledViolation` and when and
  how far the signal went past the limit (`firstViolationTime`, `maxViolationValue`,
  `maxViolationTime`).
- `scale` on a constraint says what size of violation counts as "one unit" when
  infeasible designs are ranked against each other; by default it is the size of the
  limit, and at least 1. Set it when limits of very different magnitude are mixed, or
  when a limit is much smaller than 1.

When `outcome` is `noFeasibleDesign`, or `feasibleCount` is small:

1. **Which limit blocks?** `design_exploration_yield` with each limit as its own
   requirement (analysis metric names: `overshootPercent`, `peakAbs`, …): the `share`
   per requirement shows which limit almost no run meets, and `all` their combination.
   `inputsOfRunsNotMeeting` shows which inputs separate passing from failing runs.
2. **How far off?** `list_design_exploration_candidates` sorted by the objective, and
   `get_design_exploration_candidate` on the nearest misses: the margins say by how
   much, the violation times say when.
3. **Do two limits exclude each other?** If the runs that meet one are exactly the runs
   that fail the other (compare the two requirements in the yield, and the inputs that
   drive each with `design_exploration_sensitivity` on each measure), no design in the
   box satisfies both: report that, with the nearest compromise.
4. **Then** widen the bounds towards where the margins improve, add a parameter that
   can relieve the blocking limit, or ask the user which limit may move.

`design_exploration_constraint_analysis` gives the first three answers in one call, for
the constraints the study declared: `jointFeasibleShare` and `jointFeasibleRuns` for
all of them together, and per constraint `passShare`, `passCount` and `failCount`, the
`worstRun`, `minMargin`, `p5Margin` and `medianMargin`, the margin of the recommended
run (`finalistMargin`, and `bindingOnFinalist` when it sits at the limit), the inputs
that move the margin most (`topMarginDrivers`), and under `coViolations` the pairs of
constraints that fail in the same runs. **Its margins are headroom: positive is
satisfied by that much, negative is violated**, the opposite sign of a candidate's own
`constraintMargins`. For a limit the study did not declare, the yield of step 1 is the
tool.

The fitted models also predict feasibility: `predict_surrogate` returns per constraint
the predicted margin (`mean`, negative is satisfied) and `feasibilityProb`, and
`overallFeasibilityProb`. Useful for asking where a feasible region might lie before
spending runs; the `doe-and-surrogates` skill covers how far to trust them.

## Robust optimization

An optimum found at nominal values often sits on an edge: a little scatter in the plant
and it fails. `robustOptimization` evaluates every candidate design in several
**scenarios** with perturbed parameters and optimizes an aggregate of the first
objective over them.

**What is perturbed.** Only parameters of the study itself, multiplied by a random
factor within ±`relSpread`. By default all of them; `disturbanceParamIds` restricts it.
A parameter that is not in the study's `parameters` is never perturbed, and naming one
in `disturbanceParamIds` has no effect and gives no message. So:

- to make a design tolerant of **its own** tolerances (the gains as built differ from
  the gains as designed), leave `disturbanceParamIds` out;
- to make a design tolerant of **plant** scatter, add each uncertain plant parameter to
  `parameters` with `min` and `max` both equal to its value (the search then cannot
  move it) and name those in `disturbanceParamIds`.

An example of the arguments of `start_design_exploration`: the `simulationId`, `method`
"robustOptimization", `numRuns` 8, `seed` 4, `waitSeconds` 240.

Its `parameters` (the mass is pinned: its `min` equals its `max`):

| `block` | `param` | `min` | `max` |
|---|---|---|---|
| damper | `damping` | 2 | 12 |
| mass | `mass` | 1.0 | 1.0 |

Its `objectives`: one entry with `signal` "Mass position (m)", `metric` "overshootPct" and
`goal` "minimize".

Its `constraints`: one entry with `signal` "Mass position (m)", `metric` "max", `op` "le"
and `limit` 0.2.

Its `robust` object: `disturbanceParamIds` with "block:mass:mass", `relSpread` 0.2,
`trainScenarios` 3, `validationScenarios` 4 and `aggregation` "worstCase".

**The settings** (`robust`):

| Field | Meaning | Default |
|---|---|---|
| `relSpread` | relative spread: 0.1 is ±10 %, the same for every disturbed parameter; up to 0.9 | 0.1 |
| `trainScenarios` | scenarios each design is run in; the first is always the undisturbed one | 4 |
| `validationScenarios` | fresh scenarios the chosen design is run in afterwards | 4 |
| `aggregation` | `worstCase`, `percentile`, `meanPlusStd` or `nominal` | `worstCase` |
| `aggregationParam` | the percentile (95), or k of mean + k·std (2) | |
| `maxViolationRate` | share of validation scenarios allowed to violate a constraint | 0 |
| `holdoutSeed` | seed of the validation scenarios | from the study's seed |

**The cost.** `numRuns` counts designs; the simulations are `numRuns` ×
`trainScenarios` + `validationScenarios` + 1. Eight designs with 3 and 4 scenarios are
29 runs. The study-size limit applies to `numRuns`, the day's allowance to the
simulations. Few scenarios sample the scatter thinly: with 3 or 4, the "worst case" is
the worst of 3 or 4 draws, not a bound.

**What the candidates show.** A candidate's first objective is the aggregate over its
training scenarios; its other objectives and its constraint values are those of the
undisturbed scenario; it is `feasible` only if no scenario violated a constraint.
`get_design_exploration_candidate` lists `scenarioResults` (`train_0_nominal`,
`train_1`, …, and for the finalist `val_0`, …) with each scenario's objective value and
feasibility.

**The summary**, `robust` in the study:

| Field | Meaning |
|---|---|
| `nominalBestRunIndex`, `nominalBestObjective` | the design that is best undisturbed, and its undisturbed value |
| `nominalWorstCaseObjective` | what that design does in its worst training scenario |
| `robustBestRunIndex`, `robustBestObjective` | the design that is best by the aggregate, and its aggregate value |
| `robustWorstCaseObjective` | that design's worst training scenario |
| `lockedFinalistRunIndex` | the design fixed before validation |
| `validationPassed` | every validation scenario ran, and no more than `maxViolationRate` of them violated a constraint |
| `validationViolationRate` with `validationViolationCiLow` / `High` | the share that violated, with a 95 % interval |
| `validationOutcomes` | each validation scenario's objective and feasibility |
| `failedScenarioIds` | scenarios that failed to simulate |

- The gain from robustness is `nominalWorstCaseObjective` against
  `robustWorstCaseObjective`. Its price is what the robust design gives up undisturbed:
  its `train_0_nominal` value (in the candidate's `scenarioResults`) against
  `nominalBestObjective`. Report both. When the two run numbers are the same, the
  nominal optimum is also the robust one within the designs tried.
- The validation is the honest test, since those scenarios played no part in the
  choice. With 4 validation scenarios all passing, the interval for the violation rate
  still reaches up to about 50 %: say how many scenarios stand behind
  `validationPassed`.
- Check validation even if the server permits approval after a failed holdout.
  A separate Monte Carlo study requires authorization and additional runs.
