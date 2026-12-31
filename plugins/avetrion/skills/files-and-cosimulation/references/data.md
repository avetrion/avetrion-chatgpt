# Data sources, measurements and results

## A data file as a signal source

1. The file must be in the account's storage, where it has a `fileRef` (a hash and a
   size; the same file stored twice has the same reference): the user adds it in the
   web application. For a CSV, the text itself can go into `data` instead.
2. Put the reference into the block's file parameter. `get_block` names the parameter;
   for every data source it is `data`.
3. Say which columns or channels to play.

For example, `set_block_parameters` with the `simulationId`, `block` "measured", and
`params` holding `data` "9f2c…e1:48213" (the reference), `time_signal` "time" and
`value_signal` "position".

| Block type | Reads | Signals chosen by |
|---|---|---|
| `csv_file` | CSV: comma, semicolon, tab or blank separated, optional header row | `time_signal`, `value_signal` (one output) |
| `mat_file` | MATLAB MAT, any version | `time_signal`, `value_signal` (one output) |
| `mdf_file` | MDF 3 and MDF 4 measurement files | `value_signals`, one name per line: one output each; `time_signal` |
| `parquet_file`, `protobuf_file` | Parquet; serialized Protobuf | `value_signals`, `time_signal` |
| `ld_file`, `aim_file`, `cosworth_file`, `vbox_file`, `telemetry_file` | motorsport loggers' formats | `value_signals` |
| `from_csv` | no file: `times` and `values` as lists | |
| `onnx_inference` (Control) | an ONNX model with its weights | `input_names`, `output_names`, one per line |

- For time-series sources, check support for `interp` (`linear`, `flat`, `cubic`) and `extrap` (`clip` holds the
  first and last value, `linear` extends the end slopes). Without a `time_signal` the
  rows are spaced by `sample_time`.
- The time column must increase and is in seconds from the start of the run. A file
  that starts at another time is not shifted for you.
- With several `value_signals`, set them before wiring the outputs: each line is a port.
- A column or channel name that is not in the file fails the run, and the message
  may list the available names. Check mappings before launching.
- A `csv_file` block with no data fails with *choose a CSV file*.
- **Limits**: a data block reads at most 10 MB, 2 000 000 samples per signal and 4096
  signals. A larger recording must be cut or thinned before it is stored; a run keeps
  only about 4000 points per signal anyway.
- A file that is no longer stored fails the run with *The file "…" uses is no longer
  stored. Choose it again.*: the user stores it again, and the parameter takes the new
  reference.

Measured data as a source is how a model is compared with a test: play the measured
input into the model and the measured output into a Scope beside the model's. The
`calibration-and-validation` skill takes it from there. (A calibration study takes its
measurements as CSV text in the call, not as a file.)

## Results out of the simulator

These tools write no files. What a run or a study produced is read as numbers:

| Wanted | Tool | Notes |
|---|---|---|
| the signals of a run | `get_signal_samples` | up to 2000 points per signal, or interpolated values at given `times`; `signals`, `tStart`, `tEnd` select |
| a study's candidates | `list_design_exploration_candidates` | each candidate with its inputs and objective values |
| a file a run produced | `inspect_mcap` with its `fileRef` | an MCAP recording, listed under the run's `otherOutputs` with its `fileRef` |

- The file sinks (`to_csv`, `to_mat`, `to_mdf`, `to_parquet`) record their input like a
  Scope; the files themselves are produced by the web application.
- A whole simulation leaves the account as a package (a `.zip` with the data files and
  saved subsystems it uses) through the web application.
- When the user needs a file, give the numbers in the answer, or point to the web
  application.

## MCAP recordings

- A `ros2_mcap_writer` block records its inputs (`input_signals`, one per line) into an
  MCAP file during a run. The run's answer lists it under `otherOutputs` with
  `fileName`, `messageCount`, `durationS` and `fileRef`.
- `inspect_mcap` (`fileRef`) lists a recording's
  `channels` (topic, message type, count), `durationS`, `suggestedSignals`,
  `videoTopics` and `attachments`.
- A `ros2_mcap_reader` block replays one: `mcap_file` takes the reference,
  `output_signals` the fields to output (`/odom/pose.position.x`, one per line),
  with `playback_rate`, `time_offset` and `loop_playback`.

## Finite-element meshes

The Finite Element blocks have built-in parametric geometry. Seven also take a mesh:

| Block type | Set this choice to `"Mesh File"` |
|---|---|
| `fem_truss_2d` | `topology` |
| `fem_plane_stress_2d`, `fem_heat_2d`, `fem_electrostatic_2d` | `geometry` |
| `fem_modal_analysis`, `fem_rom_craig_bampton` | `structure` |
| `fem_plate_shell` | `support` |

1. `inspect_fem_mesh` (`fileRef`) reports `format`, `nNodes`, `nElems`,
   `elemTypes`, the bounding box, `nFixed` and `nLoads` (supports and loads the file
   carries), `physicalGroups` and `warnings`.
2. Set the block's `mesh_file` to the reference and its choice parameter to
   `"Mesh File"`.

- **Formats**: Gmsh `.msh`, Nastran `.bdf` / `.nas` / `.dat`, Abaqus `.inp`, CGNS. Read
  are 2-node lines, triangles and quadrilaterals; higher-order elements keep their
  corner nodes; solids are reduced to their outer skin; 3-D coordinates are projected
  onto a plane.
- **Supports and loads**: Nastran and Abaqus files bring theirs (`nFixed`, `nLoads`
  above zero). In Gmsh and CGNS files they come from group names: a name containing
  *fix*, *clamp*, *support*, *pin*, *ground* or *wall* fixes its nodes; *load*,
  *force* or *traction* loads them; *hot* and *cold* set temperatures; *volt* or
  *electrode* a potential. With none, the block clamps or holds one edge and loads the
  opposite one: check that this is the case meant.
- **Size**: up to 8000 nodes and 16 000 elements are solved as given. A larger mesh is
  coarsened to about 500 nodes (structural) or 900 (thermal, electrostatic), which
  smooths stress peaks: keep under the limit when a stress concentration matters.
- The block's outputs are scalars; the field picture exists in the web application.

## Sizes

| What | Limit |
|---|---|
| a stored file | 640 MB |
| an FMU, a PX4 or ROS 2 build | 256 MB |
| a data file used by a data block | 10 MB |
| a mesh solved without coarsening | 8000 nodes, 16 000 elements |
| Modelica source for inspection | 128 KB |
| a calibration study's CSV text | 4 MB |
