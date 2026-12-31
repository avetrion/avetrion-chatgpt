"""Validate the portable Avetrion plugin and build its OpenAI upload ZIP offline."""

import json
from pathlib import Path
import re
import struct
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "avetrion"
TARGET = ROOT / "dist" / "avetrion.zip"
ORIGIN = "https://avetrion.com"
ENDPOINT = ORIGIN + "/api/mcp"
SCHEMAS = "https://agent-plugins.org/schemas/1.0.0/"
ICON = "assets/icon.png"

# Explicit inventory for both distributions. A new file requires review before release.
REFERENCES = {
    "analyze-results": ("measurements",),
    "block-library": ("catalog", "domains", "ports"),
    "build-simulation": ("diagrams",),
    "calibration-and-validation": ("measurements",),
    "compare-runs": ("comparison",),
    "control-design": ("controllers",),
    "debug-simulation": ("faults",),
    "design-exploration": ("planning", "results"),
    "doe-and-surrogates": ("experiments",),
    "files-and-cosimulation": ("cosimulation", "data", "modelica"),
    "monte-carlo": ("uncertainty",),
    "pareto-and-robust-design": ("tradeoffs",),
    "run-and-tune": ("runs",),
    "simulation-architecture": ("structure",),
    "simulator-overview": ("tools",),
}


def unique_fields(pairs):
    """Prevent different clients from interpreting duplicate JSON fields differently."""
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate JSON field")
    return fields


def read_files(plugin):
    expected = {"plugin.json", "mcp.json", "LICENSE", ICON}
    for name, refs in REFERENCES.items():
        expected.update((f"skills/{name}/SKILL.md", f"skills/{name}/agents/openai.yaml"))
        expected.update(f"skills/{name}/references/{ref}.md" for ref in refs)

    if plugin.is_symlink() or plugin.parent.is_symlink():
        raise ValueError("Plugin folder must not be a symbolic link")
    files = {}
    for path in plugin.rglob("*"):
        relative = path.relative_to(plugin).as_posix()
        if path.is_symlink():
            raise ValueError(f"Symbolic link in plugin: {relative}")
        if path.is_dir() or path.name == ".DS_Store":
            continue
        if relative not in expected or not path.is_file():
            raise ValueError(f"Unexpected plugin file: {relative}")
        files[relative] = path.read_bytes()
        if not files[relative].strip():
            raise ValueError(f"Empty plugin file: {relative}")
    missing = expected - files.keys()
    if missing:
        raise ValueError(f"Missing plugin files: {sorted(missing)}")
    return files


def check_skills(files):
    # Accept this repository's simple two-field header and generated YAML layout.
    # Additional metadata, dependencies or policies need an explicit review.
    for name, refs in REFERENCES.items():
        base = f"skills/{name}/"
        skill = files[base + "SKILL.md"].decode()
        header = rf"---\nname: {name}\ndescription: [A-Z][^\n\r<>:#]{{1,1023}}\n---\n\n# \S"
        if not re.match(header, skill):
            raise ValueError(f"Invalid skill header: {name}")
        links = set(re.findall(r"\]\(([^)]+)\)", skill))
        if links != {f"references/{ref}.md" for ref in refs}:
            raise ValueError(f"Invalid reference links: {name}")

        agent = files[base + "agents/openai.yaml"].decode()
        if not re.fullmatch(
            r'interface:\n  display_name: "[^"\\\n]+"\n'
            r'  short_description: "[^"\\\n]{25,64}"\n\n'
            r'dependencies:\n  tools:\n    - type: "mcp"\n'
            r'      value: "avetrion"\n      description: "Avetrion Engineering Simulator"\n'
            r'      transport: "streamable_http"\n      url: "' + re.escape(ENDPOINT) + r'"\n',
            agent,
        ):
            raise ValueError(f"Unexpected skill metadata or MCP dependency: {name}")


def check_manifest(files):
    manifest = json.loads(files["plugin.json"], object_pairs_hook=unique_fields)
    allowed = {"$schema", "name", "version", "description", "author", "homepage",
               "repository", "license", "keywords", "extensions"}
    if set(manifest) - allowed or set(manifest["extensions"]) != {"com.openai"}:
        raise ValueError("Unexpected plugin manifest fields")
    if (manifest["name"] != "avetrion" or manifest["$schema"] != SCHEMAS + "plugin.schema.json"
            or not re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"])):
        raise ValueError("Invalid plugin identity or version")
    extension = manifest["extensions"]["com.openai"]
    if set(extension) != {"interface", "review", "publication", "onboardingSkill"}:
        raise ValueError("Unexpected OpenAI extension fields")
    if extension["onboardingSkill"] != "./skills/simulator-overview/SKILL.md":
        raise ValueError("Invalid onboarding skill")
    listing = extension["interface"]
    for key, maximum in (("displayName", 30), ("shortDescription", 30),
                         ("longDescription", 4000), ("developerName", 80)):
        if not listing[key].strip() or len(listing[key]) > maximum:
            raise ValueError(f"Invalid listing field: {key}")
    for key, path in (("websiteURL", ""), ("supportURL", "/contact"),
                      ("privacyPolicyURL", "/privacy"), ("termsOfServiceURL", "/terms")):
        if listing[key] != ORIGIN + path:
            raise ValueError(f"Unexpected listing URL: {key}")
    prompts = listing["defaultPrompt"]
    if (not 1 <= len(prompts) <= 3 or len(set(prompts)) != len(prompts)
            or any(not p.strip() or len(p) > 128 or "@" in p for p in prompts)):
        raise ValueError("Invalid starter prompts")
    if listing["composerIcon"] != "./" + ICON or listing["logo"] != "./" + ICON:
        raise ValueError("Unexpected icon path")
    png = files[ICON]
    if not png.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR") or len(png) < 24:
        raise ValueError("Invalid PNG header")
    width, height = struct.unpack(">II", png[16:24])
    if width != height or not 48 <= width <= 4096 or len(png) > 5 * 1024 * 1024:
        raise ValueError("Invalid listing icon dimensions or size")

    review = extension["review"]
    if set(review) != {"test_cases"}:
        raise ValueError("Keep reviewer credentials and private instructions out of the package")
    cases = review["test_cases"]
    for kind, count in (("positive", 5), ("negative", 3)):
        required = {"prompt", "description"}
        if kind == "positive":
            required.update(("tools_triggered", "expected_behavior"))
        if len(cases[kind]) != count or any(
            set(case) != required or not all(value.strip() for value in case.values())
            for case in cases[kind]
        ):
            raise ValueError(f"Invalid {kind} review cases")
    if manifest["version"] not in extension["publication"]["release_notes"]:
        raise ValueError("Update the release notes for this version")


def submission_mcp(source):
    # The portable schema rejects extensions on servers. Only the upload ZIP
    # includes the explicit OpenAI OAuth settings, with no private client data.
    mcp = json.loads(source, object_pairs_hook=unique_fields)
    if mcp != {
        "$schema": SCHEMAS + "mcp.schema.json",
        "mcpServers": {"avetrion": {"type": "streamable-http", "url": ENDPOINT}},
    }:
        raise ValueError("Expected only the Avetrion HTTPS server without headers")
    mcp["mcpServers"]["avetrion"]["extensions"] = {
        "com.openai": {
            "auth": {
                "type": "oauth",
                "authorizationUrl": ORIGIN + "/oauth/authorize",
                "tokenUrl": ORIGIN + "/api/oauth/token",
                "client": {"mode": "cimd"},
                "baseScopes": ["mcp"],
            }
        }
    }
    return (json.dumps(mcp, indent=2) + "\n").encode()


def build(plugin=PLUGIN, target=TARGET):
    files = read_files(plugin)
    check_skills(files)
    check_manifest(files)
    files["mcp.json"] = submission_mcp(files["mcp.json"])

    if target.parent.is_symlink():
        raise ValueError("Output directory must not be a symbolic link")
    target.parent.mkdir(exist_ok=True)
    # Write fixed timestamps, permissions and order without source machine metadata.
    with NamedTemporaryFile(dir=target.parent, delete=False) as output:
        temporary = Path(output.name)
    try:
        with ZipFile(temporary, "w") as archive:
            for name, data in sorted(files.items()):
                entry = ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    build()
    print(f"Packaged {len(REFERENCES)} skills in {TARGET}")
