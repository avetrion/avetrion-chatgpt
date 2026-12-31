"""Export the packaged skills as self-contained hosted MCP guides.

The simulator embeds these Markdown files at build time. The package and
hosted guide should be reviewed together when the workflow changes.
"""
import argparse
from pathlib import Path
import re

from package import PLUGIN, REFERENCES


def guide_source(name):
    skill = PLUGIN / "skills" / name
    body = (skill / "SKILL.md").read_text(encoding="utf-8")
    body = re.sub(r"\[([^\]]+)\]\(references/[^)]+\)", r"\1 (see reference below)", body)
    for reference in sorted((skill / "references").glob("*.md")):
        body += "\n\n---\n\n" + reference.read_text(encoding="utf-8").rstrip() + "\n"
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("simulator", type=Path, help="Path to the web-simulator repository")
    parser.add_argument("--check", action="store_true", help="Check consistency without writing files")
    args = parser.parse_args()
    dest = args.simulator / "backend/crates/mcp/plugin/hosted-guides"
    if not args.check:
        dest.mkdir(parents=True, exist_ok=True)
    for name in sorted(REFERENCES):
        path = dest / f"{name}.md"
        source = guide_source(name)
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != source:
                parser.error(f"Hosted guide differs from package: {path}")
        else:
            path.write_text(source, encoding="utf-8")
    print(f"{'Verified' if args.check else 'Exported'} {len(REFERENCES)} hosted guides.")


if __name__ == "__main__":
    main()
