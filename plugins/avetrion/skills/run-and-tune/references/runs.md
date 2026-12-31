# Run results and numerical settings

## One run

`run_simulation` runs a saved simulation (an example included) and answers with a
summary. The samples stay on the server.

For example, a call with:

- `simulationId`: the simulation to run;
- `parameters`: a list with one entry per value to try, here `block` "Controller",
  `param` "kp", `value` 4;
- `settings`: an object of solver settings, here `stopTime` 20 and `variables` holding
  `wn` 15.

What holds for them:

- `parameters` and `settings` apply **to this run only**. The diagram stays unchanged. The run may be recorded.
- `block` is the block's id, or its whole label (case does not matter) when no other
  block has that label. `param` is the parameter's key (`get_block_parameters` lists a
  block's keys and present values).
- `settings` may carry `stopTime`, `step`, `solver`, `tolerance` and `variables`.

What the answer carries:

| Field | Meaning |
|---|---|
| `run` | the handle: pass it to every analysis tool |
| `status` | `"ok"` or `"error"`; with an error, `error`, `problemsInLogs` and `next` say what happened |
| `settings` | the settings the run was made with |
| `parameterOverrides` | each override with the value it replaced (`from`) and the value used (`to`) |
| `samples`, `timeSpan`, `solverSteps`, `elapsedMs` | size of the result and cost of the run |
| `signals` | per recorded signal: `signal` (its name), `nodeId`, `final`, `min`, `max`, `mean`, and `nonFiniteSamples` when there are any |
| `displays` | final value of each Display, gauge and lamp |
| `xyPlots`, `analysisPlots`, `otherOutputs` | what `get_xy_plot` and `get_analysis_plot` can read; 3-D scenes, recordings, finite-element results |
| `warnings`, `problemsInLogs`, `logEntries` | what the simulator complained about |
| `note` | present when nothing was recorded: wire a Scope to each signal |

Read the summary before anything else: a `min`/`max` far outside what is physical, a
`nonFiniteSamples` count, or a warning already answers many questions.

**Three kinds of "it did not work"**, which need different reactions:

- The tool refuses before running: *The simulation was not run: its diagram has N
  error(s)*. Nothing was spent. `validate_simulation` lists every error.
- The run fails: a normal answer with `status: "error"`. It counts as a run. See the
  `debug-simulation` skill.
- The simulator refuses the request (a tool error naming an HTTP status): the allowance
  is used up (429), the server is busy (503), the session has ended (401). Do not
  repeat the call in a loop.

## Handles, and what is kept

- `"<simulationId>#<runNumber>"` names a recorded run. It stays valid in later sessions,
  and runs made in the web application have handles too (`list_runs`).
- `"<simulationId>#latest"` is the newest recorded run of a simulation, looked up each
  time it is used: after another run it means that one.
- `"local#<n>"` names a run that was not recorded (every `run_unsaved_simulation`). It
  lives only in the server's memory, which holds the 3 most recently used runs and
  counts recorded runs read in between: analyse such a run at once.
- The history of a simulation keeps its newest 100 runs (and a bounded volume of
  results); older runs are removed unless they are pinned. On request, `annotate_run` with
  `pinned: true` keeps a run, and `name` and `notes` say what it is. A removed run
  answers *HTTP 404: That simulation no longer exists*.
- `get_run` gives a run's summary again; `get_run_inputs` the settings and the diagram
  it was made with; `get_run_logs` its log (`level: "problems"` for errors and
  warnings, `search` for a text, `tail: true` for the last entries).

## Allowance

Every simulation counts, including failed runs and individual sweep values.
`get_server_status` describes the session but may omit remaining allowance.
Stop on 429 and report the server's limit. If a run times out or exceeds the
step limit, review the time span, step and solver before proposing another.

## Sweep one parameter

`sweep_parameter` runs the simulation once per value and tabulates a measure of each
signal against the value:

For example, a call with:

- `simulationId`, `block` "Controller" and `param` "kp";
- `from` 1, `to` 9 and `count` 5;
- the list `signals`, here "Output";
- the list `metrics`, here "overshootPercent", "settlingTime" and "final".

What holds for a sweep:

- Give the values as `values` (a list of at most 30), or as `from`, `to` and `count` (2
  to 30, evenly spaced; default 5). For a range of several decades list the values
  yourself: `[0.1, 0.3, 1, 3, 10]`.
- Sweep a solver setting with `setting` (`stopTime`, `step` or `tolerance`) instead of
  `block` and `param`: the direct test of whether the step is small enough.
- `parameters` and `settings` hold other values fixed for every run of the sweep.
- Without `signals` the first 6 recorded signals are measured; without `metrics`,
  `final`, `min` and `max`. Measures cover the whole run.
- Check the signal names on the diagram first. a name that matches no signal fails
  the call after its first run has been spent.

The answer has one row per value: `value`, `run` (the handle of that run, usable for
any analysis) and, per signal label, the measures. A measure that does not exist for a
run is `null` (it never settled). A run that failed is a row with `status: "error"` and
the sweep goes on (`failedRuns` counts them); when the simulator refuses a run, a last
row says `status: "not run"` with the `reason`, and the sweep stops there.

Two parameters at once, many values, or a search for an optimum is a study: see the
`design-exploration` skill.

## Measures

`metrics` of `sweep_parameter`, `measure_signals` and `tabulate_runs` take these names,
spelled exactly:

| Measure | Meaning |
|---|---|
| `final`, `initial` | last and first value |
| `min`, `max`, `peakAbs`, `peakToPeak` | extremes |
| `timeOfMax`, `timeOfMin` | when the extremes occur |
| `mean`, `rms`, `std` | averages over time |
| `integral` | area under the signal |
| `iae`, `ise`, `itae` | integrals of the absolute value, of the square, and of time times absolute value **of the signal itself** |
| `overshootPercent`, `riseTime`, `settlingTime` | step response, found automatically (2 % band) |
| `valueAt` | value at `atTime` |

- `iae`, `ise` and `itae` measure a tracking error only when the signal is the error:
  record the output of the summing junction with a Scope and measure that. On an output
  that settles at 1 they mostly measure the length of the run.
- The step measures are `null` when the signal ends where it starts, and their step
  starts where the signal first moves. For a step that is not at the beginning, or a
  response that has not settled, use `analyze_step_response` on the run's handle with
  `stepTime` or `finalValue`.

## Example tuning plan within an agreed budget

1. State the goal as numbers: *overshoot under 10 %, settled within 2 s*.
2. Run once and measure where the design stands.
3. Sweep the parameter with the strongest effect over a wide range, measuring the
   numbers of the goal. Read the trend: which way does each measure move?
4. Sweep again, narrower, around the best region. Then the next parameter, with the
   first held at its best value through `parameters`.
5. Confirm the chosen values with one `run_simulation` and `check_requirements`.
6. Offer to save the chosen values if that is the goal.

Report the table of the decisive sweep, not just the winner: the user sees the
trade-off.

## Solver and step

`list_solvers` describes the 16 solvers and how to choose. In short:

- **Fixed step** (`euler`, `heun`, `rk3`, `rk4`, `rk5`, `beuler`): the step is `step`.
  The default is `rk4` with step 0.01 and `stopTime` 10. Take a step of about a tenth of
  the fastest time constant; halve it and run again: if the result changes visibly, the
  first step was too large.
- **Variable step** (`dopri5`, `bs23`, `adams`, `rosenbrock`, `trbdf2`, `dassl`,
  `radau`, `esdirk`, `cvode`, `lsodar`): the solver chooses its steps to keep the error
  within `tolerance` (1e-6 by default).
- **Stiff models** (very fast and very slow dynamics together, as in electrical
  circuits, thermal networks, hydraulics): `dassl`, `cvode`, `radau` or `trbdf2`.
- **Switching and events**: `lsodar` or `dassl`.
- Sampled blocks run at their own sample time (`ts`) whatever the solver.
- A result holds at most about 4000 samples per signal, plus the peaks between them: a
  long run with a small step is thinned, which `samples` against `solverSteps` shows.

`set_simulation_settings` saves settings; `settings` on a run tries them.
