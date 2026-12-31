# Modelica library, ports and probes

A `modelica` block runs a model written in Modelica: equations instead of signal flow,
and the components of the bundled Modelica Standard Library 4.1.0 (blocks, electrical,
mechanics, magnetic, thermal).

**The block's ports are the model's top-level `input Real` and `output Real`
declarations**, in the order they are written, followed by one output per name in
`probes`. `code` holds the model; beside it the block reads `parameters`, `initials`,
`probes` and the port lists `inputs` and `outputs` (`get_block` on `modelica` describes
each).

An example, a model named `RcFilter` (an RC low-pass built from library parts). Each item
is one line of its code, in order:

- `model RcFilter "RC low-pass built from library parts"`
- `Modelica.Electrical.Analog.Sources.SignalVoltage src;`
- `Modelica.Electrical.Analog.Basic.Resistor r(R = 100);`
- `Modelica.Electrical.Analog.Basic.Capacitor c(C = 0.001);`
- `Modelica.Electrical.Analog.Basic.Ground g;`
- `input Real v_in "source voltage";`
- `output Real v_c "capacitor voltage";`
- `equation`
- `connect(src.p, r.p);`
- `connect(r.n, c.p);`
- `connect(c.n, g.p);`
- `connect(src.n, g.p);`
- `src.v = v_in;`
- `v_c = c.v;`
- `end RcFilter;`

The way of working:

1. **Find a part or an example**: `search_modelica_library` (`query`; `domain` such as
   `Electrical`; about 440 entries, `kind` `block` or `example`).
   `get_modelica_model` returns its `code` (a small wrapper that `extends` the library
   model), the example's own `stopTime` and `interval`, and `defaultProbes`: the names
   of its interesting internal variables.
2. **Write the model**: declare the signals that cross the block's boundary as
   `input Real` and `output Real`, and bind them to the inside in the `equation`
   section, as above. A library example used as it comes has no outputs: wrap it,
   `extends Modelica.….Examples.First;`, add `output Real w;` and an equation
   `w = inertia2.w;` for each variable wanted outside.
3. **Check it before use**: `inspect_modelica` with the `code` compiles it without
   running. `valid`, and if not, `error` with the compiler's message and line.
   `inputs` and `outputs` are the ports in order; `locals` the internal variables that
   an added output can expose; `parameters` and `initials` the values with their
   `start`; `stateCount`; `stopTime` if the model has an experiment annotation. Given
   `probes`, it also answers `blockOutputs`, the output ports in order of a block with
   that code and those probes, and `unknownProbes`, the names the model does not have.
4. **Add the block** with `params: { "code": … }` and, where wanted, `probes`,
   `parameters` and `initials`; wire it, record its outputs.

Things to know:

- **Values without touching the code.** `parameters` replaces the values the code
  gives the model's parameters, and `initials` the start values of its variables: text
  of `name = value` entries separated by a comma, a semicolon or a new line
  (`"r.R = 220, c.C = 0.002"`), with the names `inspect_modelica` lists. An entry that
  is not `name = value`, or a name twice, fails the run. In the code itself a value is
  written where the part is declared (`r(R = 100)`), in the `extends` clause
  (`extends Modelica.Blocks.Continuous.FirstOrder(k = 2, T = 0.3);`), or as a
  `parameter Real … = …;`, and a start value as `x(start = 1.0)`.
- **Internal variables as outputs.** `probes` names variables inside the model
  (`"r.i, c.v"`; a library example's `defaultProbes` are made for this): each becomes
  a further output port after the declared outputs, in the order given, with no change
  to the code. A name the model does not have adds no port and gives no error, and
  neither does a parameter or a constant: check with `inspect_modelica` and its
  `unknownProbes` first, so that every wire leaves a port that exists.
- `inputs` and `outputs` (one name per line) choose the ports and their order
  outright: `outputs` instead of the declared outputs and the probes, `inputs` among
  the declared inputs, those left out being held constant. Rarely needed; a name the
  model does not have fails the run.
- The tools do not read the code, so they assume one input and one output for a
  Modelica block. A wire to a further port is accepted with a warning that it *may
  still be right*: with a model that has the port, it is. A block that sets both
  `inputs` and `outputs` is checked against exactly those.
- A Modelica value cannot be a study parameter or a sweep value directly: it is text,
  in `code` or in `parameters`. To vary one, make it an `input Real` and feed it from
  a `constant` block, whose `value` can be swept.
- Models with fast and slow parts together are stiff: use an implicit solver (`dassl`,
  `cvode`, `radau`) with a tolerance, not a small fixed step.
- An example's `stopTime` and `interval` are good first settings for the simulation.
- The source may be at most 128 KB; the inspection stops after 5 seconds.
