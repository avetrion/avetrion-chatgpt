"""Create the OpenAI submission ZIP without changing the portable marketplace copy."""

import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "avetrion"


EXPECTED_SKILLS = {
    "analyze-results",
    "build-simulation",
    "calibration-and-validation",
    "compare-runs",
    "control-design",
    "debug-simulation",
    "design-exploration",
    "doe-and-surrogates",
    "monte-carlo",
    "pareto-and-robust-design",
    "run-and-tune",
    "simulation-architecture",
    "simulator-overview",
}


def main():
    # The marketplace client discovers OAuth at runtime. The OpenAI upload
    # validator additionally requires explicit OAuth metadata in the archive.
    mcp = json.loads((PLUGIN / "mcp.json").read_text(encoding="utf-8"))
    server = mcp["mcpServers"]["avetrion"]
    server["extensions"] = {
        "com.openai": {
            "auth": {
                "type": "oauth",
                "authorizationUrl": "https://avetrion.com/oauth/authorize",
                "tokenUrl": "https://avetrion.com/api/oauth/token",
                "client": {"mode": "cimd"},
                "baseScopes": ["mcp"],
            }
        }
    }

    # Include only the plugin files, never local configuration or credentials.
    files = [PLUGIN / p for p in ("plugin.json", "LICENSE", "assets/icon.png")]
    skills = sorted(PLUGIN.glob("skills/*/SKILL.md"))
    actual = {path.parent.name for path in skills}
    if actual != EXPECTED_SKILLS:
        raise ValueError(f"Unexpected or missing skills: {sorted(actual ^ EXPECTED_SKILLS)}")
    for path in skills:
        if not path.read_text(encoding="utf-8").startswith(f"---\nname: {path.parent.name}\n"):
            raise ValueError(f"Skill name mismatch in {path}")
    target = ROOT / "dist" / "avetrion.zip"
    target.parent.mkdir(exist_ok=True)
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as archive:
        for path in files + skills:
            archive.write(path, path.relative_to(PLUGIN))
        archive.writestr("mcp.json", json.dumps(mcp, indent=2) + "\n")
    print(f"Packaged {len(skills)} skills in {target}")


if __name__ == "__main__":
    main()
