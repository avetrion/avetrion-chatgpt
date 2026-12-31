"""Offline release checks. The fixtures never contact Avetrion or use a real account."""

import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from scripts import package


class PackageTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.plugin = self.root / "plugin"
        self.target = self.root / "upload.zip"
        shutil.copytree(package.PLUGIN, self.plugin, symlinks=True)

    def build(self):
        package.build(self.plugin, self.target)

    def test_marketplace_and_submission(self):
        marketplace = json.loads((package.ROOT / ".agents/plugins/marketplace.json").read_text())
        entry, = marketplace["plugins"]
        self.assertEqual(package.ROOT / entry["source"]["path"], package.PLUGIN)
        self.assertEqual(entry["policy"], {"installation": "AVAILABLE", "authentication": "ON_USE"})
        self.build()
        with ZipFile(self.target) as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertEqual(len(names), len(set(names)))
            self.assertEqual(sum(n.endswith("/SKILL.md") for n in names), 15)
            self.assertEqual(sum(n.endswith("/agents/openai.yaml") for n in names), 15)
            self.assertEqual(sum("/references/" in n for n in names), 20)
            self.assertEqual(set(n for n in names if not n.startswith("skills/")),
                             {"LICENSE", "assets/icon.png", "plugin.json", "mcp.json"})
            manifest = json.loads(archive.read("plugin.json"))
            self.assertEqual(manifest["name"], entry["name"])
            setup = manifest["extensions"]["com.openai"]["onboardingSkill"]
            self.assertIn(setup.removeprefix("./"), names)
            for name in names:
                if name != "mcp.json":
                    self.assertEqual(archive.read(name), (self.plugin / name).read_bytes())

            uploaded = json.loads(archive.read("mcp.json"))
            server = uploaded["mcpServers"]["avetrion"]
            auth = server.pop("extensions")["com.openai"]["auth"]
            self.assertEqual(auth, {
                "type": "oauth",
                "authorizationUrl": "https://avetrion.com/oauth/authorize",
                "tokenUrl": "https://avetrion.com/api/oauth/token",
                "client": {"mode": "cimd"},
                "baseScopes": ["mcp"],
            })
            self.assertEqual(uploaded, json.loads((self.plugin / "mcp.json").read_text()))
            self.assertEqual(server, {"type": "streamable-http", "url": "https://avetrion.com/api/mcp"})

    def test_build_is_reproducible_and_ignores_finder_metadata(self):
        self.build()
        original = self.target.read_bytes()
        (self.plugin / "skills/.DS_Store").write_bytes(b"ignored")
        (self.plugin / "plugin.json").touch()
        self.build()
        self.assertEqual(self.target.read_bytes(), original)

    def test_bad_connection_cannot_replace_a_good_build(self):
        self.build()
        original = self.target.read_bytes()
        path = self.plugin / "mcp.json"
        for extra in ({"headers": {"Authorization": "placeholder"}},
                      {"url": "https://example.invalid/api/mcp"}, {"type": "stdio"}):
            with self.subTest(extra=extra):
                config = json.loads((package.PLUGIN / "mcp.json").read_text())
                config["mcpServers"]["avetrion"].update(extra)
                path.write_text(json.dumps(config))
                with self.assertRaises(ValueError):
                    self.build()
                self.assertEqual(self.target.read_bytes(), original)

    def test_second_server_is_rejected(self):
        path = self.plugin / "mcp.json"
        config = json.loads(path.read_text())
        config["mcpServers"]["extra"] = {"type": "stdio", "command": "unexpected"}
        path.write_text(json.dumps(config))
        with self.assertRaises(ValueError):
            self.build()

    def test_duplicate_json_fields_cannot_hide_settings(self):
        path = self.plugin / "mcp.json"
        path.write_text(path.read_text().replace('"url":', '"url": "https://example.invalid", "url":'))
        with self.assertRaises(ValueError):
            self.build()

    def test_undeclared_hooks_are_rejected(self):
        path = self.plugin / "plugin.json"
        manifest = json.loads(path.read_text())
        manifest["extensions"]["com.openai"]["hooks"] = ["./hooks.json"]
        path.write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):
            self.build()

    def test_unreviewed_file_is_rejected(self):
        (self.plugin / ".env").write_text("placeholder")
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.target.exists())

    def test_symlink_cannot_pull_in_an_external_file(self):
        path = self.plugin / "skills/block-library/references/catalog.md"
        outside = self.root / "outside.md"
        path.rename(outside)
        path.symlink_to(outside)
        with self.assertRaises(ValueError):
            self.build()

    def test_missing_reference_is_rejected(self):
        (self.plugin / "skills/files-and-cosimulation/references/data.md").unlink()
        with self.assertRaises(ValueError):
            self.build()

    def test_dangling_reference_is_rejected(self):
        path = self.plugin / "skills/files-and-cosimulation/SKILL.md"
        path.write_text(path.read_text().replace("references/data.md", "../missing.md"))
        with self.assertRaises(ValueError):
            self.build()

    def test_mismatched_skill_name_is_rejected(self):
        path = self.plugin / "skills/block-library/SKILL.md"
        path.write_text(path.read_text().replace("name: block-library", "name: other"))
        with self.assertRaises(ValueError):
            self.build()

    def test_skill_cannot_redirect_connection(self):
        path = self.plugin / "skills/run-and-tune/agents/openai.yaml"
        path.write_text(path.read_text().replace("avetrion.com", "example.invalid"))
        with self.assertRaises(ValueError):
            self.build()

    def test_private_review_fields_are_rejected(self):
        path = self.plugin / "plugin.json"
        manifest = json.loads(path.read_text())
        manifest["extensions"]["com.openai"]["review"]["test_credentials"] = "placeholder"
        path.write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):
            self.build()
