# Avetrion Engineering Simulator for ChatGPT

Use [Avetrion](https://avetrion.com) from ChatGPT or Codex to build a block diagram, simulate it and check whether the results meet your requirements. The plugin connects to Avetrion's hosted simulator over Streamable HTTP at `https://avetrion.com/api/mcp`. It runs no local simulation engine.

## Install from GitHub

**ChatGPT workspace admins** can open **Admin → Plugins → Add → Import marketplace**. Enter `https://github.com/avetrion/avetrion-chatgpt`, select `main` and leave the path empty. Review the imported Avetrion plugin and enable the connection for the intended roles. See [OpenAI's GitHub import guide](https://learn.chatgpt.com/docs/enterprise/plugin-management).

**Local desktop and Codex users** can register this marketplace and install the plugin with a recent Codex CLI.

```sh
codex plugin marketplace add avetrion/avetrion-chatgpt
codex plugin add avetrion@avetrion
```

For a local checkout, replace the first command with `codex plugin marketplace add .` from the repository root. Restart the desktop app after installation and open a new conversation. The Avetrion marketplace entry points to [the plugin folder](plugins/avetrion).

## Check the connection

Select Avetrion in a new conversation and ask the following.

> Check my Avetrion server status and tell me whether I'm signed in. Don't run or change any model.

The plugin should call `get_server_status` and report the returned session type. If the tools are missing, check that the plugin and its MCP connection are enabled. Use the Avetrion OAuth prompt for account access. Never paste a token into a chat or commit one to the repository.

Sign in to Avetrion to use the hosted plugin. Runs can consume your allowance and appear in run history even when parameter overrides leave the diagram unchanged. Model data and analysis requests are sent to Avetrion. See [MCP documentation](https://avetrion.com/docs/mcp) and [privacy policy](https://avetrion.com/privacy).

## Try it

- “Find a mass-spring-damper example and explain where it records displacement.”
- “Run the example twice, doubling the damping on the second run. Compare peak displacement and settling time without saving any changes.”
- “Preview a 20-trial Monte Carlo study with ±15% mass variation. Show the input range before launching any trials.”

## Included skills

Version 1.1.1 includes 13 skills. Check the connected server's tool list before running a study. On older versions, ask `get_guide` for the available Monte Carlo or Design Exploration workflow. The unified workflow uses `method: "monteCarlo"`, `studyId` and candidate `runIndex`. The hosted connection uses files already in Avetrion storage.

| Skill | What it does |
| --- | --- |
| [Simulator overview](plugins/avetrion/skills/simulator-overview/SKILL.md) | Check access and select the right simulator tools. |
| [Build simulation](plugins/avetrion/skills/build-simulation/SKILL.md) | Find blocks, connect ports, record signals and validate a model. |
| [Run and tune](plugins/avetrion/skills/run-and-tune/SKILL.md) | Choose solvers, test overrides and sweep parameters. |
| [Analyze results](plugins/avetrion/skills/analyze-results/SKILL.md) | Measure step response, peaks and frequency content against requirements. |
| [Compare runs](plugins/avetrion/skills/compare-runs/SKILL.md) | Compare recorded signals, metrics and input changes. |
| [Control design](plugins/avetrion/skills/control-design/SKILL.md) | Tune feedback gains and evaluate robustness. |
| [Monte Carlo](plugins/avetrion/skills/monte-carlo/SKILL.md) | Preview uncertainty, run batches and measure sensitivity and yield. |
| [Debug simulation](plugins/avetrion/skills/debug-simulation/SKILL.md) | Diagnose solver failures, missing signals and unstable responses. |
| [Simulation architecture](plugins/avetrion/skills/simulation-architecture/SKILL.md) | Inspect topology and manage variables and requirements. |
| [Design exploration](plugins/avetrion/skills/design-exploration/SKILL.md) | Plan a study and verify a candidate before approval. |
| [Design of experiments and surrogates](plugins/avetrion/skills/doe-and-surrogates/SKILL.md) | Screen parameters and assess surrogate predictions. |
| [Pareto and robust design](plugins/avetrion/skills/pareto-and-robust-design/SKILL.md) | Compare competing targets and test robustness. |
| [Calibration and validation](plugins/avetrion/skills/calibration-and-validation/SKILL.md) | Fit measurements and validate against held-out sessions. |

## Build the OpenAI upload ZIP

Run `python3 scripts/package.py` from the repository root. It writes `dist/avetrion.zip` with the manifests, icon, license and skills at the plugin root. The marketplace copy uses standard MCP discovery. The build adds [OpenAI's required submission metadata](https://developers.openai.com/plugins/deploy/submission) for OAuth using the [Avetrion authorization server metadata](https://avetrion.com/.well-known/oauth-authorization-server). No client secret is required. Building the ZIP does not publish it.

## Source and license

Adapted from [Avetrion's Claude plugin at 5672312](https://github.com/avetrion/avetrion-claude/tree/5672312d4150074000301c2ab77050d3697a8568), including the original icon and eight engineering workflows. Distributed under the [MIT license](LICENSE).
