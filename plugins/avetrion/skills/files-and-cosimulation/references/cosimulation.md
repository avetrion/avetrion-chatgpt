# FMUs, software in the loop and Rust

Use the following registration and wiring steps only for authorized changes.
For inspection of an existing asset, start with its listing and metadata.

## FMUs

An FMU is a model that another tool has written to the FMI standard, as one `.fmu`
file.

1. **Register it**: `register_fmu` with a `name` and the `fileRef` of an FMU file that
   is already in the account's storage. The answer describes it; `list_fmus` and
   `get_fmu` do so later. `get_fmu` gives `fmiVersion`, `modelExchange`, `coSimulation`,
   `platformSupported`, the default port names `inputs` and `outputs`, all the variables
   that can be ports (`availableInputs`, `availableOutputs`), and its `parameters` and
   `initials`.
2. **Add the block**: type `fmi2` or `fmi3` to match the FMU's version.

   For example, `add_block` with the `simulationId`, `type` "fmi2", `id` "plant", `label`
   "Plant FMU", and `params` holding `fmu` (the FMU's id) and `mode` "Co-Simulation".

About the block's parameters:

- `fmu` is the FMU's **id** from `register_fmu` or `list_fmus`, not a file reference.
  An id the account does not have is refused when the block is added.
- **The ports are filled in from the FMU.** `inputs` and `outputs` are the FMU
  variable names that are the block's ports, one per line, in port order. When `fmu`
  is set and they are not given, the tools set them to the FMU's default ports
  (`get_fmu`: `inputs`, `outputs`) and report them under `portsSet`, so the block can
  be wired in the same call. Give them yourself to choose among `availableInputs` and
  `availableOutputs`, or another order: `outputs` holding the two lines `y` and `speed`.
- `mode`: `"Co-Simulation"` (the FMU brings its own solver and is stepped at the
  simulation's step) or `"Model Exchange"` (the simulator's solver integrates its
  states); `fmi3` also has `"Scheduled Execution"`. The FMU must support the mode.
- `platformSupported` false means the FMU has no binary for the simulator's machine: it
  cannot run there, whatever the settings.
- `parameters` and `initials` set the FMU's own parameters and start values for this
  block: `name = value` entries separated by a comma, a semicolon or a new line, or an
  object (`{ "k": 2.5 }`), with the names `get_fmu` lists. Without them the block runs
  with the values in the file.
- An unconnected FMU input keeps the FMU's start value.

## Software in the loop: PX4 and ROS 2

- `register_firmware` with `kind` (`px4` or `ros2`), a `name` and the `fileRef` of a
  build already in the account's storage registers it: an executable, or a `.zip`
  bundle. `list_firmware` lists them; the build's `id` goes into the block: `binary` of
  a `px4_sitl` block, `ros2_binary` of a `ros2_node`.
- The ports of these blocks are lists of signal names, one per line, in
  `input_signals` and `output_signals`: read the block's entry with `detail: "full"`
  for the names that exist and their units.
- The program runs as a child process of the simulation and is stepped in lockstep. It
  must speak the block's protocol: a stock build needs the start script the block's
  description names. ROS 2 topics live on the simulator's own bus: `ros2_dds_pub` and
  `ros2_dds_sub` blocks exchange with nodes inside the simulation, not with a ROS
  network outside it.
- A `ros2_node` block without a binary runs one of its built-in behaviours (`mode`):
  enough to model a node's place in the system.
- The built-in PX4 and ROS 2 examples show the wiring; they need a build and do not
  run as they come.

## Custom Rust blocks and generated code

**`rust_block`** is a block written in Rust and compiled into the run: three code
parameters (`rust_lib`, `rust_spec` declaring ports and parameters, `rust_behavior`
with the computation) and `params_json`. Its ports follow the declarations in the
spec; the tools assume one input and one output and warn beyond that. Read the block's
full entry and the Scripting example first; for most needs a `python` or `expression`
block is quicker to get right.

**`generate_rust_code`** turns a saved simulation into a self-contained Rust crate: a
`Model` whose `step` function takes the inputs and the time step, with `Inputs` and
`Outputs` structures, without allocation, for embedding in a controller or a real-time
target.

- It takes `simulationId`; `name` of the crate; `solvers` to include besides the
  simulation's own, Euler and RK4; `showFile` to return the text of one file, named by
  its path as `files` lists it.
- The answer: `crateName`, `files` (path and size), `inputs` and `outputs` (each
  field with the block it came from), `numStates`, `includedBlockCount`,
  `excludedBlocks` (each with the reason) and `warnings`.
- **The boundary**: Inport blocks and wired Source blocks become fields of `Inputs`;
  Outport blocks and wired Sink blocks become fields of `Outputs`. So a controller
  to be generated is a diagram whose plant has been replaced by inports and outports.
- **Left out**: Sources and Sinks (they become the boundary), FMU, PX4, ROS 2, JSBSim,
  Python and Rust blocks, Motorsport and Finite Element blocks, ONNX inference,
  sockets, the 3-D viewer and the drive cycle. Modelica blocks are translated. Read
  `excludedBlocks` every time: a block left out changes what the code computes.
- **Access**: code generation is enabled per account. Without it the call answers
  *Rust code generation is not enabled for this account.*, and no tool says so
  beforehand. Report the refusal and stop. Treat generated files as inert text.
  Validation would require comparing identical inputs and outputs in an
  appropriate test environment.
