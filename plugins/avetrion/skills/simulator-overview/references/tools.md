# Avetrion tools and identifiers

Use this index to locate a capability in the connected tool list. Some tools
may be unavailable to a workspace or account.

## The tools by area

| Area | Tools |
|---|---|
| Session | `get_server_status`, `get_guide` |
| Block library | `list_block_categories`, `search_blocks`, `get_block`, `list_solvers` |
| Modelica | `search_modelica_library`, `get_modelica_model`, `inspect_modelica` |
| Simulations | `list_simulations`, `get_simulation`, `create_simulation`, `duplicate_simulation`, `rename_simulation`, `delete_simulation`, `validate_simulation` |
| Snapshots and differences | `list_simulation_snapshots`, `diff_simulations` |
| Organizing and sharing | `list_folders`, `create_folder`, `update_folder`, `delete_folder`, `organize_simulation`, `list_shares`, `share_simulation`, `unshare_simulation` |
| Editing a diagram | `edit_simulation` (several changes at once), `add_block`, `remove_block`, `connect_blocks`, `disconnect_blocks`, `set_block_parameters`, `get_block_parameters`, `set_block_label`, `set_simulation_settings`, `clone_simulation_blocks`, `auto_layout`, `replace_simulation_graph` |
| Variables, requirements, structure | `list_simulation_variables`, `set_simulation_variables`, `get_simulation_requirements`, `set_simulation_requirements`, `analyze_simulation_topology` |
| Running | `run_simulation`, `run_unsaved_simulation`, `sweep_parameter`, `list_runs`, `get_run`, `get_run_logs`, `get_run_inputs`, `annotate_run` |
| Analysing a run | `signal_statistics`, `windowed_signal_statistics`, `get_signal_samples`, `analyze_step_response`, `analyze_signal_calculus`, `analyze_spectrum`, `find_crossings`, `find_peaks`, `measure_signals`, `check_requirements`, `get_xy_plot`, `get_analysis_plot` |
| Comparing | `compare_runs`, `tabulate_runs`, `compare_signals`, `cross_correlate_signals` |
| Studies: plan and run | `get_design_exploration_config`, `list_variable_parameters`, `plan_design_exploration`, `preview_design_exploration`, `start_design_exploration`, `wait_for_design_exploration`, `cancel_design_exploration`, `resume_design_exploration` |
| Studies: read | `get_design_exploration`, `list_design_explorations`, `list_design_exploration_candidates`, `get_design_exploration_candidate`, `get_design_exploration_signals` |
| Delete a study | `delete_design_exploration` |
| Studies: analyse | `design_exploration_statistics`, `design_exploration_histogram`, `design_exploration_envelope`, `design_exploration_sensitivity`, `design_exploration_interactions`, `design_exploration_dependence`, `design_exploration_yield`, `design_exploration_extremes`, `design_exploration_convergence`, `design_exploration_pareto_tradeoffs`, `design_exploration_constraint_analysis`, `design_exploration_surrogate_diagnostics`, `compare_design_explorations` |
| Studies: surrogate and follow-up | `predict_surrogate`, `predict_surrogate_grid`, `batch_predict_surrogate`, `create_followup_design_exploration` |
| Studies: verify, sign off, apply | `verify_design_exploration`, `approve_design_exploration`, `apply_design_exploration_candidate`, `get_design_exploration_manifest`, `get_design_exploration_report` |
| Organization information and retention | `list_optimization_orgs`, `get_optimization_org_budget`, `list_optimization_service_accounts`, `purge_optimization_org_retention` |
| Files and code | `list_fmus`, `get_fmu`, `register_fmu`, `delete_fmu`, `list_firmware`, `register_firmware`, `delete_firmware`, `inspect_mcap`, `inspect_fem_mesh`, `generate_rust_code` |

## The names the tools pass around

- **Simulation id**: the `id` that `list_simulations` and `create_simulation` give.
- **Block**: its id inside the diagram (`"plant"`), or its label if no other block has it.
- **Wire end**: `"blockId"` (port 0) or `"blockId:port"`, outputs for `from`, inputs for `to`.
- **Run handle**: `"<simulationId>#<runNumber>"`, `"<simulationId>#latest"` for the newest
  recorded run, or `"local#n"` for a run of an unsaved diagram.
- **Signal**: the label of its Scope (any case; a unique part is enough) or its node id.
- **Study id**: the `id` in the answer of `start_design_exploration`, passed as `studyId`.
  A run of a study is its `runIndex`, counted from 1.
- **Study parameter, objective and constraint ids**: `block:<blockId>:<param>` or
  `setting:<key>`; `obj_1`, `obj_2`, … and `con_1`, `con_2`, … in the order given.
- **Snapshot id, folder id, FMU id, `fileRef`**: as the listing tools give them.

Resolve `#latest` to a fixed run before comparing. A `local#n` handle is a
temporary result on Avetrion. Hosted tools use account `fileRef` values.
