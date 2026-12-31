# Port and signal conventions

## What holds for every block

**Ports**

- Ports are numbered from 0, inputs and outputs separately, in the order `get_block`
  lists them. A wire end is `"blockId:port"`; port 0 may be left out.
- The descriptions in the library count from 1 in their prose. *Passes input 1 when
  control input 2 …* (the Switch) means ports 0 and 1; *port 2* of an enabled
  subsystem is port 1. Trust the `port` numbers, not the prose.
- An output can feed any number of inputs. An input takes one wire.
- An input left unconnected reads 0 (or the block's own default), with a warning.

**Parameters**

- Set them by `key`. A key the block does not have is refused, and the message lists
  the keys it has. Parameters left out keep their defaults.
- `number`: a number, or an expression as text that may use the simulation's
  variables (`"2*pi*f0"`); the `simulation-architecture` skill covers variables.
- `select`: exactly one of the `options`, spelled as listed: `"u2 >= threshold"`,
  `"Co-Simulation"`, `"Measured (inputs u, y)"`.
- `text`: a format given by the `hint`. The common ones:

  | What | Format | Example |
  |---|---|---|
  | polynomial coefficients | highest power first, separated by spaces | `"1 2 1"` for s² + 2s + 1 |
  | a matrix | rows separated by `;` | `"0 1; -2 -3"` |
  | a list of numbers | spaces or commas | `"-1 0 1"` |
  | roots | spaces; complex as `a+bi` | `"-1+2i -1-2i"` |
  | limits | lower and upper | `"-10 10"` |
  | signs, operators | one character per input | `"++-"`, `"*/"` |
  | names | commas (bus signals), or one per line (port lists) | `"speed,torque"` |

- `code`: program or model text (Python, Modelica, a state chart, a table).
- File kinds (`datafile`, `fem_mesh`, `fmu`, …): the `files-and-cosimulation` skill.
- `get_block` also lists what a block reads that the web application sets outside
  its parameter form: the port name lists of the blocks whose ports are lists of
  names (“Blocks whose ports follow their parameters”), a Modelica or FMU block's `parameters`, `initials` and `probes`,
  and a Subsystem's inline `graph`.

**Signals**

- A signal is one number per time step. A Mux bundles several into a vector; a block
  that takes one signal per port (a Scope, a Gain) then uses only the first channel. Take
  a vector apart with a Demux or a Selector before recording or scaling its channels.
- Truth values are numbers: 0 is false, anything else true; logic blocks output 0 or 1.
- Units are SI unless a block says otherwise; angles are radians in the general
  blocks (a Sine wave's `phase`), and some domain blocks use degrees: read the port's
  `unit`. A Unit conversion block (type `unit_conversion`) converts.

**Time**

- Continuous blocks follow the solver. Sampled blocks have a sample time `ts` (0.1 s
  by default in the Discrete category) and change only at its multiples, whatever the
  solver and its step.
- On analysis sinks and the Python block, `ts` 0 means every solver step.
- A loop of blocks whose outputs depend directly on their inputs (gains, sums,
  functions) is an algebraic loop and stops the run. A block with memory in the loop
  breaks it: an integrator, a transfer function with more poles than zeros, a delay,
  a Unit delay or Memory.

## Blocks whose ports follow their parameters

For these the number of ports is set by a parameter. Set the parameter first; a wire
to a port that does not exist yet is refused. The count parameters go up to 16.

| Block types | Inputs | Outputs |
|---|---|---|
| `sum`, `elec_capacitor` | one per `+` or `-` in `signs` | |
| `divide` | one per `*` or `/` in `ops` | |
| `mux`, `minmax`, `expression`, `comb_logic`, `vector_norm`, `vector_concat`, `merge` | `inputs` | |
| `multiport_switch` | 1 (the selector) + `inputs` | |
| `demux` | | `outputs` |
| `tapped_delay`, `delay_line`, `lidar_2d` | | `taps`, `length`, `beams` |
| `network_channel`, `udp_socket`, `tcp_socket` | `width`, `send_count` | |
| `python` | `inputs` | `outputs` |
| `state_space`, `discrete_state_space` | one per column of `b` | one per row of `c` |
| `subsystem`, `onnx_inference` | one per line of `input_names` | one per line of `output_names` |
| `fmi2`, `fmi3` | one per line of `inputs` | one per line of `outputs` |
| `jsbsim` | one per line of `input_props` | one per line of `output_props` |
| `px4_sitl`, `ros2_node`, `ros2_container` | one per line of `input_signals` | one per line of `output_signals` |
| `ros2_dds_pub`, `ros2_mcap_writer` / `ros2_dds_sub`, `ros2_mcap_reader` | `input_signals` | `output_signals` |
| `mdf_file`, `ld_file`, `parquet_file`, `protobuf_file` | | one per line of `value_signals` |

- **A `subsystem`, `fmi2` or `fmi3` block gets its name lists from what it runs**:
  when the block is added or its `fmu`, `diagram` or `graph` is set, the tools read
  the FMU or the child diagram and fill the lists that were not given. The answer
  says so under `portsSet` (`block`, `inputs`, `outputs`, `from`), and the block can
  be wired in the same call. Give a list yourself only to choose other ports or
  another order. Section 8 and the `files-and-cosimulation` skill have the details.
- Shrinking a count removes the wires on the ports that disappear.
- About a hundred further blocks also change their ports with their parameters (a
  Modelica block with its code, bus blocks with their names, a state chart with its
  `inputs` and `outputs`, a Nyquist plot with its `source`). For those the tools know
  only the default port count: a wire beyond it is accepted with a warning that it
  *may still be right*. `get_block`'s `portGuide` says what the ports will be.
