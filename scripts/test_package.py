"""Regression checks for archive isolation, safety and independently imported skills."""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

import yaml

from build import build
from validate import PLUGIN_ROOT, SKILL_NAMES, ValidationError, validate


class PackageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="datafinansial-package-test-")
        self.root = Path(self.temporary.name) / "source"
        shutil.copytree(PLUGIN_ROOT, self.root, ignore=shutil.ignore_patterns("__pycache__"))

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_archive_reproducible_and_independently_installable(self) -> None:
        outputs = [Path(self.temporary.name) / f"release-{index}.zip" for index in range(2)]
        results = [build(self.root, output) for output in outputs]
        self.assertEqual(results[0]["sha256"], results[1]["sha256"])
        self.assertEqual(results[0]["sha256"], hashlib.sha256(outputs[0].read_bytes()).hexdigest())
        with zipfile.ZipFile(outputs[0]) as archive:
            names = archive.namelist()
            self.assertIn("datafinansial/plugin.json", names)
            self.assertIn("datafinansial/mcp.json", names)
            self.assertFalse(any(name.startswith("datafinansial/scripts/") or name.startswith("datafinansial/references/") or name.endswith("README.md") for name in names))
            archive.extractall(Path(self.temporary.name) / "installed")
        installed = Path(self.temporary.name) / "installed" / "datafinansial"
        summary = validate(installed, check_authoring=False)
        self.assertEqual(set(summary["skills"]), set(SKILL_NAMES))
        for skill in SKILL_NAMES:
            isolated = Path(self.temporary.name) / "imported-skills" / skill
            shutil.copytree(installed / "skills" / skill, isolated)
            self.assertTrue((isolated / "references" / "financial-semantics.md").is_file())
            self.assertTrue((isolated / "references" / "evidence-verification.md").is_file())

    def test_symlink_cannot_escape_distribution(self) -> None:
        target = Path(self.temporary.name) / "outside.txt"
        target.write_text("external content")
        (self.root / "assets" / "outside.txt").symlink_to(target)
        with self.assertRaisesRegex(ValidationError, "Symlink prohibited"):
            validate(self.root)

    def test_environment_file_and_credential_material_are_rejected(self) -> None:
        unexpected = self.root / "skills" / SKILL_NAMES[0] / ".env.local"
        unexpected.write_text("unrelated development configuration")
        with self.assertRaisesRegex(ValidationError, "Private or accidental file"):
            validate(self.root)
        unexpected.unlink()
        credential = self.root / "assets" / "accidental.txt"
        credential.write_text("password: fake-test-credential-never-use\n")
        with self.assertRaisesRegex(ValidationError, "Possible credential"):
            validate(self.root)

    def test_external_skill_reference_is_rejected_even_when_plugin_has_file(self) -> None:
        skill = self.root / "skills" / SKILL_NAMES[0]
        with (skill / "SKILL.md").open("a") as entrypoint:
            entrypoint.write("\n[External](../../references/financial-semantics.md)\n")
        with self.assertRaisesRegex(ValidationError, "within independently imported skill"):
            validate(self.root)

    def test_optional_skill_icons_remain_available_after_isolated_import(self) -> None:
        skill = self.root / "skills" / SKILL_NAMES[0]
        descriptor_path = skill / "agents" / "openai.yaml"
        descriptor = yaml.safe_load(descriptor_path.read_text())
        (skill / "assets").mkdir()
        shutil.copyfile(self.root / "assets" / "icon.svg", skill / "assets" / "icon.svg")
        descriptor["interface"]["icon_small"] = "./assets/icon.svg"
        descriptor_path.write_text(yaml.safe_dump(descriptor))
        validate(self.root)
        isolated = Path(self.temporary.name) / "isolated-skill"
        shutil.copytree(skill, isolated)
        icon = isolated / descriptor["interface"]["icon_small"]
        self.assertTrue(icon.is_file())

        # A plugin-level icon can exist yet disappear when a skill is imported
        # independently. Codex's ordinary skill paths also reject this escape.
        for invalid_path in ("../../assets/icon.svg", str((self.root / "assets" / "icon.svg").resolve()), "./assets/missing.svg"):
            with self.subTest(path=invalid_path):
                descriptor["interface"]["icon_small"] = invalid_path
                descriptor_path.write_text(yaml.safe_dump(descriptor))
                with self.assertRaisesRegex(ValidationError, "skill icon|Skill icon"):
                    validate(self.root)

    def test_stale_reference_cannot_ship(self) -> None:
        stale_dir = self.root / "skills" / SKILL_NAMES[0] / "references"
        stale_dir.mkdir(parents=True, exist_ok=True)
        (stale_dir / "financial-semantics.md").write_text("stale copy")
        with self.assertRaisesRegex(ValidationError, "Stale shared reference"):
            validate(self.root)
        shutil.rmtree(stale_dir)
        (self.root / "references" / "financial-semantics.md").unlink()
        with self.assertRaisesRegex(ValidationError, "Missing shared reference"):
            validate(self.root)

    def test_wrong_transport_and_private_review_fields_are_rejected(self) -> None:
        path = self.root / "mcp.json"
        mcp = json.loads(path.read_text())
        mcp["mcpServers"]["datafinansial"]["type"] = "streamable_http"
        path.write_text(json.dumps(mcp))
        with self.assertRaisesRegex(ValidationError, "mcp.schema.json"):
            validate(self.root)
        shutil.copyfile(PLUGIN_ROOT / "mcp.json", path)
        path = self.root / "plugin.json"
        manifest = json.loads(path.read_text())
        manifest["extensions"]["com.openai"]["review"]["reviewer_instructions"] = "private sign-in details"
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValidationError, "credentials or reviewer instructions"):
            validate(self.root)

    def test_schema_and_four_skill_scope_are_enforced(self) -> None:
        path = self.root / "plugin.json"
        manifest = json.loads(path.read_text())
        manifest["skills"] = "./skills/"
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValidationError, "plugin.schema.json"):
            validate(self.root)
        shutil.copyfile(PLUGIN_ROOT / "plugin.json", path)
        shutil.rmtree(self.root / "skills" / "verify-financial-evidence")
        with self.assertRaisesRegex(ValidationError, "Exactly four"):
            validate(self.root)


if __name__ == "__main__":
    unittest.main()
