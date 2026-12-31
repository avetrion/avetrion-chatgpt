# Avetrion Engineering Simulator for ChatGPT

[Avetrion](https://avetrion.com) helps engineers build block diagrams, simulate dynamic systems and check responses against requirements. Version **1.2.0** bundles 15 skills for ChatGPT and Codex. The simulator runs at [Avetrion's hosted MCP service](https://avetrion.com/docs/mcp) over Streamable HTTP. The plugin contains instructions, references, connection metadata and an icon. It installs no local simulator, scripts or hooks.

## Install and connect

**ChatGPT workspace admins** can use **Admin → Plugins → Add → Import marketplace** with `https://github.com/avetrion/avetrion-chatgpt`, branch `main` and an empty path. Choose a reviewed revision for a controlled rollout. Configure installation, authentication and allowed actions in the workspace. Check the import report and whether the plugin is marked **Desktop only**. GitHub sync can update shared copies. See [OpenAI's GitHub import guide](https://learn.chatgpt.com/docs/enterprise/plugin-management).

**Local desktop and Codex users** can register the marketplace and install the plugin using a recent Codex CLI. Run these commands from this checkout to test unpublished changes.

```sh
codex plugin marketplace add .
codex plugin add avetrion@avetrion
codex plugin list --marketplace avetrion
```

For the GitHub version, use `codex plugin marketplace add avetrion/avetrion-chatgpt` as the first command. The [marketplace](.agents/plugins/marketplace.json) points to [plugins/avetrion](plugins/avetrion).

**Start a new conversation** and select Avetrion from the `@` menu. Follow the Avetrion OAuth prompt and review the permissions. Avetrion accounts require users to be 18 or older under the current terms. Use setup or ask the following.

> Check my Avetrion connection and tell me whether I'm signed in. Don't open or run any models.

Setup should call only `get_server_status` and report reachability and the session type. If tools are missing, check plugin installation, workspace permissions and the Avetrion connection separately. Never paste credentials into chat. Disconnect the app in Avetrion's profile settings when access is no longer needed.

## What happens to your data

- The plugin connects to `https://avetrion.com/api/mcp` using the `mcp` scope. Calls can send model diagrams, settings, overrides, analysis requests, source text and measurements to Avetrion. Tool results come back into the conversation. Use only data you have permission to process. Exclude payment-card data, protected health information, government identifiers and credentials. Use synthetic or properly de-identified measurements. See Avetrion's [privacy policy](https://avetrion.com/privacy) and [terms](https://avetrion.com/terms).
- Use Avetrion's web app for file uploads and exports. Hosted tools can use existing `fileRef` values. Some inputs accept inline text. A calibration study can retain the submitted CSV. Remove sensitive and unrelated columns before sharing measurements.
- Runs can appear in account history and use your allowance, including failed runs, sweeps and replays. Temporary overrides leave the saved diagram intact. Ask for a **plan or preview only** to avoid executing trials.
- Creating or editing a model saves it. Copies, pinning, registration, sharing, approvals and applying designs also affect account state. The skills ask for specific confirmation before destructive changes and sharing. Review the exact target, recipient, permissions, values and any backup before approving.
- The skills guide the assistant. Avetrion and workspace controls enforce access. Keep tool approvals enabled and limit write access to the people who need it. Treat third-party models, firmware and generated code as untrusted. Simulation results alone cannot establish the safety of a physical system.

## Try it

- “Find the physical mass-spring-damper example and explain how it records displacement. Do not run it.”
- “Run that example twice, doubling the damping on the second run. Compare peak displacement and 2% settling time. Leave the diagram unchanged.”
- “Preview five Monte Carlo draws for the 1 kg mass, uniform ±10%, seed 7, without a baseline. Do not launch a study.”

## Skills

| Skill | When to use it |
| --- | --- |
| [Simulator overview](plugins/avetrion/skills/simulator-overview/SKILL.md) | Check access, understand handles and select a workflow. |
| [Block library](plugins/avetrion/skills/block-library/SKILL.md) | Find blocks, ports, parameter keys and recording sinks. |
| [Build simulation](plugins/avetrion/skills/build-simulation/SKILL.md) | Create, wire, edit and validate a model. |
| [Simulation architecture](plugins/avetrion/skills/simulation-architecture/SKILL.md) | Inspect topology, variables, saved requirements and revisions. |
| [Run and tune](plugins/avetrion/skills/run-and-tune/SKILL.md) | Choose solvers, test overrides and sweep one parameter. |
| [Analyze results](plugins/avetrion/skills/analyze-results/SKILL.md) | Measure responses, spectra and requirements for one run. |
| [Compare runs](plugins/avetrion/skills/compare-runs/SKILL.md) | Compare inputs, signals, timing and metrics. |
| [Debug simulation](plugins/avetrion/skills/debug-simulation/SKILL.md) | Investigate solver failures, missing signals and instability. |
| [Control design](plugins/avetrion/skills/control-design/SKILL.md) | Tune feedback gains and check performance and stability margins. |
| [Design exploration](plugins/avetrion/skills/design-exploration/SKILL.md) | Budget, preview and analyze a study or verify a candidate. |
| [Monte Carlo](plugins/avetrion/skills/monte-carlo/SKILL.md) | Estimate uncertainty, sensitivity, extremes and yield. |
| [Design of experiments and surrogates](plugins/avetrion/skills/doe-and-surrogates/SKILL.md) | Screen variables, evaluate fitted models and preview follow-ups. |
| [Pareto and robust design](plugins/avetrion/skills/pareto-and-robust-design/SKILL.md) | Compare competing goals and assess held-out scenarios. |
| [Calibration and validation](plugins/avetrion/skills/calibration-and-validation/SKILL.md) | Fit measurements and check held-out experiments. |
| [Files and co-simulation](plugins/avetrion/skills/files-and-cosimulation/SKILL.md) | Use Modelica, FMUs, PX4, ROS 2, MCAP, meshes and generated Rust. |

## Test and package

Run with Python 3.9 or later from the repository root. These checks use the standard library and require no account.

```sh
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

The builder validates the expected files, metadata, skill dependencies, references and server settings. It writes `dist/avetrion.zip` with `plugin.json` at the archive root. The marketplace copy uses OAuth discovery. The ZIP adds [OpenAI's submission fields](https://developers.openai.com/plugins/deploy/submission) using [Avetrion's public OAuth metadata](https://avetrion.com/.well-known/oauth-authorization-server). Building never uploads or publishes the plugin.

Before distribution, repeat the [workflow and safety checks](tests/README.md) in a private installation with sample data. Review the full changes to instructions and references. The package checks cannot verify model behavior, server authorization or the absence of sensitive text in reviewed files.

## Source and license

Adapted from [Avetrion's Claude plugin 1.2.0 at 222a768](https://github.com/avetrion/avetrion-claude/tree/222a7685cd40c4df44d776f3e28eac2931cf8de2). The engineering references and icon come from that project. The ChatGPT skills use the hosted connection and [OpenAI's plugin](https://learn.chatgpt.com/docs/build-plugins), [skill](https://developers.openai.com/plugins/build/skills) and [packaging](https://developers.openai.com/plugins/build/plugins) guidance. Distributed under the [MIT license](LICENSE).

## Coordinate the hosted MCP release

The current package targets the 117-tool hosted catalog. The web app handles
snapshot mutations and organization membership or credential administration.
The hosted guides are built from the same skills and references used by this
package. Generate and verify them from this repository:

```sh
python3 scripts/sync_hosted_guides.py ../web-simulator
python3 scripts/sync_hosted_guides.py ../web-simulator --check
```

Deploy the matching simulator backend and frontend before the OpenAI review.
The deployment supports the exact OpenAI domain challenge through
`OpenAIAppsChallenge`. See the [submission instructions](https://developers.openai.com/plugins/deploy/submission)
and [reviewer test checklist](tests/README.md). Complete the authenticated
review and verify access eligibility for the directory with OpenAI.
