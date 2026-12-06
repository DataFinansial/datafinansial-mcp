#!/usr/bin/env python3
"""Build a reproducible, validated DataFinansial plugin ZIP without authoring files."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path

from validate import PLUGIN_ROOT, REFERENCE_NAMES, SKILL_NAMES, package_files, validate


def _write_entry(archive: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    archive.writestr(info, data, compresslevel=9)


def build(root: Path, output: Path) -> dict:
    summary = validate(root)
    output = output.resolve()
    if output.is_relative_to(root.resolve()):
        raise ValueError("Write release archives outside the plugin directory")
    output.parent.mkdir(parents=True, exist_ok=True)
    # Copy shared references into each skill inside the release archive so every
    # skill is independently importable without keeping 12 duplicate copies in git.
    shared_refs = {ref: (root / "references" / ref).read_bytes() for ref in REFERENCE_NAMES}
    entries: dict[str, bytes] = {}
    for path in package_files(root):
        entries[f"{summary['name']}/{path.relative_to(root).as_posix()}"] = path.read_bytes()
    for skill in SKILL_NAMES:
        for ref, data in shared_refs.items():
            entries[f"{summary['name']}/skills/{skill}/references/{ref}"] = data
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in sorted(entries):
            _write_entry(archive, name, entries[name])
    with tempfile.TemporaryDirectory(prefix="datafinansial-plugin-") as temporary:
        with zipfile.ZipFile(output) as archive:
            archive.extractall(temporary)
        extracted = Path(temporary) / summary["name"]
        validate(extracted, check_authoring=False)
    return {**summary, "archive": str(output), "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=PLUGIN_ROOT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.root, args.output), indent=2))


if __name__ == "__main__":
    main()
