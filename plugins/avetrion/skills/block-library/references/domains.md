# Domain conventions and composition

## Physical-domain blocks are signal-flow blocks

No category has physical connectors that carry effort and flow together. Every port
is an input or an output with one number, and **a physical connection is two wires,
one in each direction**. (Acausal modelling exists inside a Modelica block: the
`files-and-cosimulation` skill.)

**Physical** (mechanics, thermal, fluid)

- *Storage* blocks (mass, inertia, thermal mass, tank) add up what flows into them
  and output their state. A `mech_mass` takes forces `F1`, `F2` and outputs position,
  velocity and acceleration; a `therm_mass` takes heat flows and outputs temperature;
  a `fluid_tank` takes volume flows and outputs level and pressure.
- *Connecting* blocks (spring, damper, friction, gear, conduction, convection, pipe,
  orifice, pump, valve) read the states of the two things they join and output what
  passes between them. A `mech_spring` takes positions `x1`, `x2`; a `mech_damper`
  takes velocities `v1`, `v2`; both output a force.
- **The sign rule**: a connecting block outputs the force, heat flow or volume flow
  on its side 2. Add it to the storage block on side 2 and subtract it from the one on
  side 1 (through a `sum`, or a `gain` of −1).
- An unwired side reads 0: a fixed wall, a body at rest, a reference temperature.
- A mass on a spring and a damper to a wall: the mass's position (output 0) to the
  spring's `x2` (input 1), its velocity (output 1) to the damper's `v2` (input 1); the
  two forces, added by a `sum` with signs `"++"`, to one force input of the mass, and
  the applied force to the other. The built-in example *Mass-Spring-Damper Step
  Response …* is exactly this.
- Loops through storage blocks are not algebraic loops. Contact, LuGre friction and
  relief valves are stiff: use a small step or an implicit solver (`list_solvers`).

**Electrical**

- Power moves as a voltage one way and a current the other. A Capacitor
  (`elec_capacitor`) is a *node*: it adds the currents on its signed ports and outputs
  the node voltage. Every other circuit element is a *branch*: it reads the voltages
  on its two sides and outputs the current from side 1 to side 2. That current goes to
  a minus port of the capacitor on side 1 and a plus port of the one on side 2.
- Every node needs a capacitor, an ideal source or ground. A node where only resistors,
  diodes or switches meet gets a small capacitor (about 1 nF) and a stiff solver, or
  the elements in series are merged into one block.
- Battery current is positive on discharge. Converter models are averaged (no
  switching ripple) and run with steps far longer than a switching period.

**Vehicle, actuators, aerospace**

- Vehicle: torque flows down the driveline and speed flows back up. A `gearbox` takes
  input torque and output speed, and returns output torque and input speed.
- Hydraulics and pneumatics: valve flows go to the cylinder, cylinder pressures come
  back to the valve.
- Aerospace: the equations-of-motion blocks take forces and moments and output the
  state; frames and units are per block (body axes, NED, degrees or radians): read
  each port's description.

**Finite Element**

- Each block solves one field problem (a beam, a plate, heat conduction, a magnetic
  circuit) on a built-in parametric geometry, chosen and sized by its parameters;
  seven of them can take a mesh file instead (the `files-and-cosimulation` skill).
- The inputs add to the loads or sources set in the parameters; the outputs are
  scalars (peak stress, tip deflection, peak temperature, safety factor) and wire to a
  Scope or a controller like any signal. The field itself is shown in the web
  application only.
- An analysis mode parameter chooses static (re-solved each step), dynamic (inertia
  integrated implicitly), or, on some blocks, continuous states for the solver.
- Keep the mesh-density parameters modest: the cost grows quickly with them.

## Subsystems, conditions and state machines

- **`subsystem`** embeds another diagram. The child's `inport` blocks are its inputs
  and its `outport` blocks its outputs, ordered by their `port` parameter (which
  counts from 1: `port` 1 is the subsystem's port 0).
  - The child is either a saved simulation (`diagram`: its id) or an inline diagram in
    `graph`: `{ "nodes": [{ "id", "type", "label", "params", "position": { "x", "y" } }],
    "edges": [{ "id", "source", "sourcePort", "target", "targetPort" }] }`.
  - `input_names` and `output_names` (one name per line) are the block's ports. The
    tools fill them from the child when the block is added or its child is set: the
    labels of the child's inports and outports in `port` order, `In 2` or `Out 1` for
    one without a label. They are not refreshed when the child changes later: set
    `diagram` (or `graph`) again, or the lists themselves.
  - A `diagram` id the account does not have is refused when the block is added.
  - A Scope inside the child keeps recording, named *subsystem label / scope label*.
  - There is no tool for grouping existing blocks into a subsystem: build the child
    as its own simulation and reference it, or keep the diagram flat and use
    `clone_simulation_blocks` for repeated parts.
- `enabled_subsystem` and `triggered_subsystem` are not containers. Each evaluates an
  expression (`expr`, in `u` and `t`) while its second input is above 0, or on an edge
  of it, and holds its output otherwise.
- `if_block` and `switch_case` output enable flags (1 or 0) for their branches; use
  them as the enable of enabled subsystems or as the control of a `switch`.
- `state_chart` takes its machine as text in `chart` (states with entry, during and
  exit actions, guarded transitions, `after(…)` timers), with `inputs` and `outputs`
  counts; its last output is the number of the active state.
  `state_transition_table`, `truth_table` and `test_sequence` are tabular forms. Read
  the full entry and the State Machines examples before writing one.

## Custom computation

- **`expression`**: one formula, no state. The first choice for arithmetic that would
  take several math blocks.
- **`python`**: a sandboxed function with any number of inputs and outputs, and
  optional state. `inputs`, `outputs` (0 to 16), `code`, and:
  - `def output(t, u, state)` returns the output: a number for one output, a list for
    several. `u` is the list of inputs.
  - `ts` above 0 with `def update(t, dt, u, state)`, which returns the new state,
    gives a sampled block; `initial_state` (a Python expression) or `def init()`
    gives the first state.
  - `x0` (the initial values) with `def derivative(t, u, x)` gives continuous states
    integrated by the solver; `output` then receives `x` as its third argument.
  - The code imports what it uses (`import math`).
  - `feedthrough`: `"none"` when the output does not use `u` directly, which lets the
    block break an algebraic loop.
  - It is slower than native blocks: use it for what blocks cannot express.
- Modelica models, FMUs and compiled Rust blocks: the `files-and-cosimulation` skill.
