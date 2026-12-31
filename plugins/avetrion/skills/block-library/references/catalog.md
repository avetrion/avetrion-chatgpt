# Block types and keys

## The library by category

| Category | Blocks | What it holds |
|---|---|---|
| Sources | 30 | constants, steps, waves, noise, counters, and sources that play data files |
| Math | 33 | gain, sum, product, functions, expressions, matrix and complex operations, saturation, unit conversion |
| Logic | 18 | comparisons, logic gates, bit operations, flip-flops, PLC timers and counters |
| Routing | 19 | switches, mux and demux, buses, Goto and From, data stores, sample and hold |
| Nonlinear | 14 | dead zone, relay, backlash, friction, rate limiter, quantizer, PWM, fault injection, sensor model |
| Lookup | 8 | tables in 1, 2 and 3 dimensions, prelookup, dynamic tables |
| Dynamics | 13 | integrators, transfer function, zero-pole, state-space, the PID controller, delays |
| Discrete | 15 | holds, delays, discrete integrator, transfer function, filter, state-space, discrete PID, rate transition |
| Subsystems | 10 | subsystem with its ports, enabled and triggered execution, if and switch-case, iterators |
| Attributes | 4 | data type conversion, initial condition, width, probe |
| State Machines | 4 | state chart, state transition table, truth table, test sequence |
| DSP | 22 | FIR, IIR and adaptive filters, filter design, FFT, rate conversion, statistics, wavelets |
| Control | 33 | 2-DOF PID, lead-lag, notch, observers and Kalman filters, LQR, MPC, robust and adaptive controllers, autotuner, response analysers |
| Comms | 32 | modulators and demodulators, channels, coding, synchronisation, sockets |
| Electrical | 41 | batteries and storage, converters, machines and solar, circuit elements, power systems |
| Robotics | 36 | mobile robots, manipulators and their control, planning and localization, 3-D transforms |
| Motorsport | 40 | tyres, race car dynamics, suspension, aerodynamics, track, rigs, strategy |
| Vehicle | 24 | driveline, chassis and body, driver and drive cycles, active safety |
| Aerospace | 63 | equations of motion, aerodynamics, environment, frames, propulsion, sensors and guidance, spacecraft |
| Embedded | 36 | MCU peripherals and PWM, automotive and industrial buses, data conversion, motor-control transforms |
| Finite Element | 28 | structural, thermal, electromagnetic, acoustic and fluid field solvers as blocks |
| Physical | 29 | translational and rotational mechanics, thermal, fluid, process plants |
| Actuators | 20 | hydraulic, pneumatic and electromechanical actuators, mechanical joints |
| Sinks | 24 | scope, displays, file sinks, checks, analysis plots, 3-D viewers |
| FMU, Scripting, Modelica, JSBSim, PX4, ROS2 | 13 | co-simulation and custom code: the `files-and-cosimulation` skill |

Two placements that surprise: the PID controller (`pid`) is in Dynamics, not Control,
and `saturation` is in Math, not Nonlinear. `search_blocks` with `category` takes the
names above, or a subgroup's name such as `Circuit Elements`.

Every block type, by category and subgroup. A type's meaning is usually plain from
its name; `get_block` says the rest. The library grows: `search_blocks` knows the
blocks added since this list was written.

- **Sources**: constant step sine ramp pulse clock digital_clock chirp repeating_sequence repeating_stair signal_generator counter_free counter_limited white_noise uniform_random random_number prbs gauss_markov_noise ground from_csv csv_file mat_file mdf_file ld_file aim_file cosworth_file vbox_file telemetry_file parquet_file protobuf_file
- **Math**: gain slider_gain sum bias unary_minus abs product divide function trig_function math2 dot_product cross_product matrix_multiply matrix_transpose vector_norm find_nonzero complex_math complex_polar polar_complex minmax minmax_running sign rounding polynomial expression weighted_ts algebraic_constraint saturation matrix_product matrix_inverse linear_solve unit_conversion
- **Logic**: relational compare_const compare_zero logical bitwise shift_arithmetic bit_extract interval_test detect_change comb_logic sr_flipflop d_flipflop jk_flipflop d_latch plc_ton plc_tof plc_tp plc_ctu
- **Routing**: switch manual_switch multiport_switch mux demux vector_concat vector_assignment bus_creator bus_selector bus_assignment bus_to_vector selector merge goto from data_store_memory data_store_read data_store_write sample_hold
- **Nonlinear**: saturation_dynamic dead_zone dead_zone_dynamic quantizer friction relay backlash rate_limiter rate_limiter_dynamic wrap_to_zero pwm_generator hit_crossing fault_injector sensor_model
- **Lookup**: lookup_1d lookup_2d lookup_nd prelookup interp_prelookup direct_lookup trig_lookup dynamic_lookup
- **Dynamics**: integrator integrator_limited integrator_reset integrator_2nd derivative transfer_fn zero_pole state_space descriptor_ss pid transport_delay variable_delay variable_transport_delay
- **Discrete**: zero_order_hold first_order_hold unit_delay integer_delay memory tapped_delay discrete_integrator discrete_derivative difference discrete_transfer_fn discrete_filter discrete_zero_pole discrete_state_space discrete_pid rate_transition
- **Subsystems**: inport outport subsystem enabled_subsystem triggered_subsystem if_block switch_case for_iterator while_iterator terminator
- **Attributes**: data_type_conv initial_condition width probe_signal
- **State Machines**: state_chart state_transition_table truth_table test_sequence
- **DSP**: fir_filter biquad_filter lms_filter rls_filter cic_filter fir_rate_conv moving_stats correlator zero_crossing_counter fft_spectrum delay_line nco downsample analog_filter_design iir_filter_design wavelet_transform stft_istft hilbert_transform savgol_median_filter fractional_allpass_comb polyphase_interpolator peak_mfcc_extractor
- **Control**: pid_2dof lead_lag notch_filter lti_system gain_scheduled_pid kalman_filter ekf_block lqr_controller mpc_controller pid_autotuner frequency_response step_info ukf_block particle_filter luenberger_observer rls_sysid state_feedback smith_predictor disturbance_observer sliding_mode_ctrl adrc pr_controller input_shaper control_allocation performance_index fuzzy_controller onnx_inference lqi_lqg_ctrl hinf_loop_shaping nmpc_mhe mrac_controller feedback_lin_backstep bumpless_transfer
- **Comms**: qam_mod qam_demod psk_mod psk_demod fsk_mod fsk_demod ofdm_mod ofdm_demod am_fm_mod am_fm_demod raised_cosine_filter timing_recovery carrier_recovery agc awgn_channel fading_channel network_channel crc_gen conv_encoder viterbi_decoder rs_encoder rs_decoder ber_counter udp_socket tcp_socket ldpc_polar_turbo_codec interleaver_scrambler mimo_beamformer adaptive_equalizer spread_spectrum_lora rf_frontend_impairments rf_mixer
- **Electrical / Batteries & Storage**: battery_pack soc_estimator supercapacitor fuel_cell bms_cell_balancer
- **Electrical / Power Converters**: dcdc_converter inverter_avg pll power_semiconductor npc_inverter_3level afe_rectifier mmc_converter
- **Electrical / Machines & Solar**: induction_motor pv_array mppt_controller synchronous_generator bldc_motor wind_turbine srm_motor synrm_motor linear_motor
- **Electrical / Circuit Elements**: elec_capacitor elec_inductor elec_resistor elec_voltage_source elec_current_source elec_diode elec_switch elec_transformer elec_rectifier elec_opamp
- **Electrical / Power Systems**: three_phase_source three_phase_load transmission_line power_meter thd_meter three_phase_transformer circuit_breaker grid_fault grid_forming_inverter statcom_filter
- **Robotics / Mobile Robots**: diff_drive mecanum_drive legged_locomotion
- **Robotics / Manipulators & Control**: kinematics_2dof kinematics_3dof_dh manipulator_jacobian arm_dynamics_2dof computed_torque_ctrl joint_trajectory inverse_kinematics rigid_body_tree impedance_ctrl admittance_ctrl operational_space_ctrl hybrid_force_pos_ctrl trajectory_optimizer
- **Robotics / Path Planning & Localization**: potential_field lidar_2d imu_sensor wheel_odometry landmark_trilateration occupancy_grid astar_planner rrt_planner ekf_slam amcl_localizer graph_slam behavior_tree force_torque_6axis rgbd_camera rtk_gps optical_flow tactile_array
- **Robotics / 3-D Geometry & Transforms**: quaternion_math se3_transform quat_slerp
- **Motorsport / Tires**: mf62_tire transient_tire ring_tire evolving_tire thermo_ring thermal_brush flexible_ring tire_fit race_tire_set tire_identification racing_thermal
- **Motorsport / Race Engineering**: race_strategy race_fuel race_telemetry race_lap_plan
- **Motorsport / Aerodynamics**: race_field race_aero_pack race_aero aero_wake
- **Motorsport / Vehicle Dynamics**: race_multibody race_brakes race_car_14dof race_car_26dof race_driver race_powertrain car_contact nearest_rivals
- **Motorsport / Suspension**: race_spring race_upright race_modes race_suspension
- **Motorsport / Track**: race_surface_grid
- **Motorsport / Virtual Test Rigs**: kc_rig seven_post eight_post
- **Motorsport / Track Environment**: race_track track_surface opencrg_track race_weather
- **Motorsport / Lap Time & Setup Optimization**: race_stint
- **Vehicle / Powertrain & Driveline**: gearbox clutch differential brake mapped_engine torque_converter automatic_transmission
- **Vehicle / Chassis & Body**: vehicle_longitudinal quarter_car vehicle_dual_track half_car full_car ackermann_bicycle pacejka_tire swerve_drive
- **Vehicle / Driver & Cycles**: driver_model drive_cycle pure_pursuit stanley_controller
- **Vehicle / Active Safety & ADAS**: abs_controller esc_controller acc_controller aeb_controller radar_sensor
- **Aerospace / Equations of Motion**: six_dof six_dof_quat six_dof_var_mass three_dof_body six_dof_ecef multirotor fixed_wing_uav evtol_tiltrotor helicopter_rotor
- **Aerospace / Aerodynamics & Air-Data**: incidence_airspeed dyn_pressure_mach aero_forces_moments body_wind_transform airspeed_converter
- **Aerospace / Environment**: isa_atmosphere wgs84_gravity dryden_turbulence wind_gust_shear geomagnetic_field orbital_j2 von_karman_turbulence sgp4_propagator sun_eclipse sun_moon_ephemeris third_body_gravity
- **Aerospace / Coordinate Frames**: lla_ecef ecef_ned eci_ecef dcm_transform kepler_cartesian
- **Aerospace / Propulsion, Sensors & GNC**: actuator_2nd_order rocket_nozzle rotor_propeller nav_sensors ahrs_filter pn_guidance turbofan_engine landing_gear l1_guidance tecs rocket_engine electric_thruster ramjet_scramjet avionics_nav_aid pitot_static_fault arinc429_bus mil1553_bus
- **Aerospace / Spacecraft**: reaction_wheel spacecraft_disturbance quat_attitude_ctrl magnetorquer star_tracker sun_sensor thruster_rcs lambert_solver cw_relative_motion ground_station control_moment_gyro bdot_controller rendezvous_docking atmospheric_reentry parachute_deployment terrain_optical_nav
- **Embedded / MCU Peripherals & PWM**: gpio_input gpio_output debouncer quad_encoder input_capture watchdog_timer hw_timer complementary_pwm svpwm inverter_driver
- **Embedded / Automotive & Industrial Buses**: can_pack can_unpack can_fd uavcan can_arbitrator can_e2e uart_framer lin_bus sent_protocol spi_i2c_framer byte_pack flexray_frame someip_frame modbus_frame j1939_pack j1939_unpack canopen
- **Embedded / Data Conversion & Fixed-Point**: adc_quantizer dac_reconstruct fixed_point
- **Embedded / Motor Control & FOC**: clarke_transform inv_clarke_transform park_transform inv_park_transform hall_decoder foc_observer
- **Finite Element / 1-D Structural & Thermal FEM**: fem_rod_1d fem_beam_euler fem_heat_1d
- **Finite Element / 2-D Continuum & Structural FEA**: fem_truss_2d fem_plane_stress_2d fem_modal_analysis
- **Finite Element / 3-D Structural & Nonlinear FEA**: fem_solid_3d fem_plate_shell fem_frame_2d fem_buckling fem_harmonic fem_nonlinear_structural fem_fatigue_fracture
- **Finite Element / Multi-Physics FEA (Thermal & EM)**: fem_heat_2d fem_electrostatic_2d fem_thermo_mechanical fem_piezoelectric fem_aeroelastic_fsi fem_magnetostatic_2d fem_joule_heating_2d fem_em_wave_2d
- **Finite Element / Acoustics, Fluids & Thermal FEA**: fem_acoustic_2d fem_navier_stokes_2d fem_darcy_flow_2d fem_thermal_3d_nl
- **Finite Element / Closed-Loop & Design Optimization FEA**: fem_field_probe fem_rom_craig_bampton fem_topology_opt
- **Physical / Translational & Rotational Mechanics**: mech_mass mech_spring mech_damper mech_inertia mech_gear mech_hard_stop mech_lugre_friction mech_planetary_gear mech_belt_pulley mech_rack_pinion mech_flexible_shaft mech_ground_contact
- **Physical / Thermal**: therm_mass therm_conduction therm_convection therm_radiation therm_heat_exchanger
- **Physical / Fluid**: fluid_tank fluid_pipe fluid_orifice fluid_pump fluid_relief_valve fluid_check_valve fluid_directional_valve fluid_control_valve fluid_compressor
- **Physical / Process & Benchmark Plants**: cstr inverted_pendulum ball_beam
- **Actuators / Hydraulic & Liquid Actuators**: hyd_double_acting_cyl hyd_single_acting_cyl hyd_servo_valve hyd_motor hyd_pump_accum
- **Actuators / Pneumatic & Gas Actuators**: pneu_double_acting_cyl pneu_prop_valve pneu_soft_muscle pneu_rotary_vane pneu_pressure_reg
- **Actuators / Electrical & Electromechanical Actuators**: elec_dc_motor elec_pmsm_motor elec_stepper_motor elec_solenoid_vca elec_ema_ballscrew
- **Actuators / Mechanical Joints**: mech_revolute_joint mech_prismatic_joint mech_cylindrical_joint mech_universal_joint mech_spherical_joint
- **Sinks**: scope display gauge lamp xy_graph openusd stop assertion check_bounds check_dynamic_bounds to_csv to_mat to_mdf to_parquet bode_plot histogram constellation eye_diagram nyquist_plot nichols_plot pole_zero_map spectrogram globe_orbit_viewer heatmap_surface_sink
- **FMU**: fmi2 fmi3
- **Scripting**: python rust_block
- **Modelica**: modelica
- **JSBSim**: jsbsim
- **PX4**: px4_sitl
- **ROS2**: ros2_node ros2_container ros2_dds_pub ros2_dds_sub ros2_mcap_reader ros2_mcap_writer

## The everyday blocks

Parameter keys with their defaults. Ports are in → out; the number is the port.

**Sources** (no inputs, one output)

| Type | Parameters |
|---|---|
| `constant` | `value` 1 |
| `step` | `time` 1, `initial` 0, `final` 1 |
| `sine` | `amplitude` 1, `frequency` 1 (Hz), `phase` 0 (rad), `bias` 0 |
| `ramp` | `slope` 1, `start` 0 |
| `pulse` | `amplitude` 1, `period` 2, `duty` 50 (%), `delay` 0 |
| `chirp` | `amplitude` 1, `f0` 0.1, `f1` 2 (Hz), `t1` 10, `phase` 0 |
| Signal generator | `waveform` (`sine`, `square`, `triangle`, `sawtooth`), `amplitude`, `frequency`, `offset` |
| `white_noise` | `power` 0.1, `ts` 0.1, `seed` 1 |
| `uniform_random`, `random_number` | `min`, `max` or `mean`, `variance`; `ts`, `seed` |
| `repeating_sequence` | `times` `"0 0.5 1"`, `values` `"0 1 0"` |
| `from_csv` | `times`, `values` (lists), `interp` (`linear`, `flat`, `cubic`), `extrap` (`clip`, `linear`) |
| `clock` | none: outputs the time |

**Math and logic**

| Type | Ports | Parameters |
|---|---|---|
| `gain` | 1 → 1 | `k` 1 |
| `sum` | per sign → 1 | `signs` `"+-"` |
| `product` | 2 → 1 | none |
| `divide` | per operator → 1 | `ops` `"*/"`, `div_zero` (`error`, `clamp`) |
| `bias`, `abs` | 1 → 1 | `bias` 1; none |
| `function` | 1 → 1 | `fn`: `sin`, `cos`, `tan`, `exp`, `ln`, `sqrt`, `abs`, `square` |
| `trig_function` | 1 → 1 | `op`: `sin` … `atanh` |
| `math2` | 2 → 1 | `op`: `pow`, `atan2`, `hypot`, `mod`, `rem` |
| `expression` | `inputs` → 1 | `inputs` 1, `expr` `"sin(u1)"`: a formula in `u1`…, `t`, `pi`, with `+ - * / ^` and `?:` |
| `polynomial` | 1 → 1 | `coeffs` `"1 0 0"` |
| `minmax` | `inputs` → 1 | `op` (`min`, `max`), `inputs` 2 |
| `saturation` | 1 → 1 | `min` −1, `max` 1 |
| `relational` | 2 → 1 | `op`: `>=`, `>`, `<=`, `<`, `==`, `!=` |
| Compare to constant | 1 → 1 | `op` as above, `c` 0 |
| `logical` | `inputs` → 1 | `op`: `AND`, `OR`, `NAND`, `NOR`, `XOR`, `NXOR`, `NOT`; `inputs` 2 |

**Dynamics**

| Type | Ports | Parameters |
|---|---|---|
| `integrator` | 1 → 1 | `initial` 0 |
| `integrator_limited` | 1 → 1 | `initial`, `lower` −1, `upper` 1 |
| `integrator_reset` | u, reset, x0 → y, saturated | `reset` (`rising`, `falling`, `either`, `level`), `initial`, `limits` |
| `integrator_2nd` | acceleration → position, velocity | `x0`, `v0` |
| `derivative` | 1 → 1 | none; amplifies noise: prefer a filtered form |
| `transfer_fn` | 1 → 1 | `num` `"1"`, `den` `"1 1"` |
| `zero_pole` | 1 → 1 | `zeros` `""`, `poles` `"-1"`, `gain` 1 |
| `state_space` | columns of `b` → rows of `c` | `a`, `b`, `c`, `d`, `x0` |
| `pid` | error → command | `kp` 1, `ki` 0, `kd` 0, `n` 100 (derivative filter), `limits` `""` |
| `transport_delay` | 1 → 1 | `delay` 1, `initial` 0 |
| `variable_delay` | u, delay → y | `max_delay` 10, `initial` 0 |

**Discrete** (all with `ts`, 0.1 by default)

| Type | Parameters |
|---|---|
| `unit_delay` | `initial` 0 |
| `zero_order_hold`, `first_order_hold` | `ts` only |
| `memory` | `initial` 0: the value one solver step earlier, no `ts` |
| `discrete_integrator` | `method` (`forward_euler`, `backward_euler`, `trapezoidal`), `initial`, `limits` |
| `discrete_transfer_fn` | `num` `"1"`, `den` `"1 -0.5"`: powers of z, highest first |
| `discrete_pid` | as `pid`, with `ts` |
| `rate_transition` | `mode` (`zoh`, `unit_delay`), `initial` |

**Nonlinear, routing and lookup**

| Type | Ports | Parameters |
|---|---|---|
| `rate_limiter` | 1 → 1 | `rising` 1, `falling` −1, `initial` 0 |
| `dead_zone` | 1 → 1 | `start` −0.5, `end` 0.5 |
| `relay` | 1 → 1 | `on_point` 0.5, `off_point` −0.5, `on_val` 1, `off_val` 0, `initial` (`off`, `on`) |
| `quantizer`, `backlash` | 1 → 1 | `interval` 0.5; `width` 1, `initial` 0 |
| `switch` | 0 passed when true, 1 control, 2 passed when false → 1 | `criteria` (`"u2 >= threshold"`, `"u2 > threshold"`, `"u2 != 0"`), `threshold` 0 |
| `multiport_switch` | 0 selector (counts from 1), then the data inputs → 1 | `inputs` 3, `out_of_range` (`error`, `clamp`) |
| `mux` / `demux` | `inputs` → vector / vector → `outputs` | `inputs` 2 / `outputs` 2 |
| `selector` | vector → 1 | `index` 1 (counts from 1) |
| `goto` / `from` | 1 → none / none → 1 | `tag` `"A"`: a wire without a line, matched by tag |
| `sample_hold` | u, trigger → 1 | `mode` (`rising`, `falling`, `either`, `level`), `initial` |
| `lookup_1d` | 1 → 1 | `breakpoints` `"-1 0 1"`, `table` `"-1 0 1"`, `interp` (`linear`, `flat`, `cubic`), `extrap` (`clip`, `linear`) |
| `lookup_2d` | row, column → 1 | `rows`, `cols`, `table` `"0 1; 2 3"`, `interp` (`bilinear`, `flat`), `extrap` |

**Control** (beyond `pid`)

| Type | Ports | Parameters |
|---|---|---|
| `pid_2dof` | 0 reference, 1 measurement → command | `kp`, `ki`, `kd`, `n`, `b` (set-point weight), `c`, `kb` |
| `lead_lag` | 1 → 1 | `gain` 1, `tau_z` 0.5, `tau_p` 0.1 |
| `notch_filter` | 1 → 1 | `wn` 10 (rad/s), `zeta_z` 0.05, `zeta_p` 0.5 |
| `lti_system` | 1 → 1 | `domain` (`continuous`, `discrete`), `form` (`tf`, `zpk`), `num`, `den`, `gain`, `ts` |
| `step_info` | y → rise time, overshoot %, settling time | `y_init` 0, `y_final` 1, `tol_pct` 2 |
| `performance_index` | error, reset → IAE, ISE, ITAE, ITSE | `t_start` 0 |

For a block beyond these (an observer, an MPC, a motor, a tyre), read its entry with
`detail: "full"` and open the built-in example of its category using `list_simulations` with `scope: "examples"`.

## Names that are guessed wrong

| Not a type | The type |
|---|---|
| `zoh` | `zero_order_hold` |
| `tf`, `transfer_function` | `transfer_fn` |
| `first_order`, `lowpass` | `transfer_fn` with `den` `"T 1"`; or a filter from DSP |
| `math_function`, `trig` | `function`, `trig_function` |
| `python_script` | `python` |
| `csv_sink`, `from_file` | `to_csv`, `csv_file` |
| `limiter`, `clamp` | `saturation` |
| `delay` | `transport_delay` (continuous), `unit_delay` or `integer_delay` (sampled) |
| `comparator` | `relational`, or Compare to constant |
| `noise` | `white_noise`, `random_number`, `uniform_random` |

An unknown type is refused with suggestions (*Did you mean …*). Take the suggestion
only after `get_block` confirms that it is the block meant.
