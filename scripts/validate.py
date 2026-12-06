#!/usr/bin/env python3
"""Validate the portable package and its self-contained skill resources offline."""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

import jsonschema
import yaml


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = Path(__file__).resolve().parent / "schemas"
SKILL_NAMES = (
    "issuer-research",
    "compare-idx-companies",
    "screen-idx-fundamentals",
    "verify-financial-evidence",
)
REFERENCE_NAMES = (
    "financial-semantics.md",
    "evidence-verification.md",
    "access-and-recovery.md",
)
ENDPOINT = "https://mcp.datafinansial.com/mcp"
PACKAGE_COMPONENTS = ("plugin.json", "mcp.json", "assets", "skills")
UNSAFE_NAMES = {".DS_Store", ".env", ".git", "credentials.json", "token.json"}
SECRET_PATTERN = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    r"|\b(?:sk-proj-|ghp_|github_pat_)[A-Za-z0-9_-]{20,}"
    r"|\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}"
    r"|(?im:^\s*(?:api_key|client_secret|access_token|refresh_token|password)\s*[:=]\s*['\"]?\S{8,})"
)


class ValidationError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValidationError(f"{path.name}: {error}") from error


def https_url(value: str, label: str) -> None:
    parsed = urlsplit(value)
    require(parsed.scheme == "https" and bool(parsed.hostname), f"{label}: HTTPS URL required")
    require(parsed.username is None and parsed.password is None, f"{label}: embedded credentials prohibited")


def manifest_path(root: Path, value: str) -> Path:
    require(isinstance(value, str) and value.startswith("./"), "Manifest paths must start with ./")
    relative = Path(value[2:])
    require(not relative.is_absolute() and ".." not in relative.parts, f"Unsafe manifest path: {value}")
    candidate = root / relative
    require(candidate.is_file(), f"Missing manifest resource: {value}")
    require(candidate.resolve().is_relative_to(root.resolve()), f"Resource escapes plugin: {value}")
    return candidate


def package_files(root: Path) -> list[Path]:
    """Use an allowlist; reject symlinks and secret-like files in distributable components."""
    result: list[Path] = []
    for component in PACKAGE_COMPONENTS:
        path = root / component
        require(path.exists(), f"Missing package component: {component}")
        require(not path.is_symlink(), f"Symlink prohibited: {component}")
        candidates = [path, *path.rglob("*")] if path.is_dir() else [path]
        for candidate in candidates:
            relative = candidate.relative_to(root)
            require(not candidate.is_symlink(), f"Symlink prohibited: {relative}")
            require(
                not any(part in UNSAFE_NAMES or part.startswith(".env") or part.endswith((".pem", ".key")) for part in relative.parts),
                f"Private or accidental file prohibited: {relative}",
            )
            if not candidate.is_file():
                continue
            require(candidate.stat().st_size <= 5 * 1024 * 1024, f"File exceeds 5 MiB: {relative}")
            if candidate.suffix in {".json", ".yaml", ".yml", ".md", ".txt", ".svg"}:
                require(not SECRET_PATTERN.search(candidate.read_text(encoding="utf-8")), f"Possible credential in {relative}")
            result.append(candidate)
    return sorted(result, key=lambda path: path.relative_to(root).as_posix())


def sync_references(root: Path) -> None:
    """Copy shared authoring references into every independently importable skill."""
    for name in SKILL_NAMES:
        destination = root / "skills" / name / "references"
        destination.mkdir(parents=True, exist_ok=True)
        for reference in REFERENCE_NAMES:
            source = root / "references" / reference
            require(source.is_file(), f"Missing shared reference: {reference}")
            shutil.copyfile(source, destination / reference)


def validate_icon(path: Path) -> None:
    require(path.suffix == ".svg", f"Expected packaged SVG icon: {path.name}")
    element = ElementTree.parse(path).getroot()
    viewbox = [float(value) for value in element.attrib.get("viewBox", "").replace(",", " ").split()]
    require(len(viewbox) == 4 and viewbox[2] == viewbox[3] and viewbox[2] >= 48, f"Icon requires square viewBox >=48: {path.name}")
    require(not any(child.tag.rsplit("}", 1)[-1] in {"script", "foreignObject"} for child in element.iter()), f"Active content prohibited in {path.name}")


def validate(root: Path, *, check_authoring: bool = True) -> dict:
    root = root.resolve()
    files = package_files(root)
    manifest = load_json(root / "plugin.json")
    mcp = load_json(root / "mcp.json")
    for data, schema_name in ((manifest, "plugin.schema.json"), (mcp, "mcp.schema.json")):
        try:
            jsonschema.Draft202012Validator(load_json(SCHEMAS / schema_name)).validate(data)
        except jsonschema.ValidationError as error:
            raise ValidationError(f"{schema_name}: {error.message}") from error
    require(manifest["name"] == "datafinansial", "Unexpected portable plugin identity")
    require(re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-z0-9.-]+)?", manifest.get("version", "")) is not None, "Explicit semantic version required")
    require(set(mcp["mcpServers"]) == {"datafinansial"}, "Exactly the bundled DataFinansial MCP is required")
    server = mcp["mcpServers"]["datafinansial"]
    require(server == {"type": "streamable-http", "url": ENDPOINT}, "Use the OAuth-discovered production endpoint without embedded auth headers")
    require(not (root / ".codex-plugin").exists() and not (root / ".mcp.json").exists(), "Do not mix portable and compatibility manifests")

    extension = manifest.get("extensions", {}).get("com.openai", {})
    require(set(extension) <= {"interface", "review", "publication", "onboardingSkill", "id"}, "Unexpected OpenAI extension field")
    interface = extension.get("interface", {})
    limits = {"displayName": 30, "shortDescription": 30, "longDescription": 4000, "developerName": 80}
    for field, limit in limits.items():
        value = interface.get(field)
        require(isinstance(value, str) and 0 < len(value.strip()) <= limit, f"{field}: required, max {limit} characters")
    require(bool(interface.get("category")), "Listing category required")
    for field in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        value = interface.get(field, "")
        require(isinstance(value, str) and len(value) <= 1024, f"{field}: invalid URL")
        https_url(value, field)
    for field in ("composerIcon", "logo", "composerIconDark", "logoDark"):
        if field in {"composerIcon", "logo"} or field in interface:
            validate_icon(manifest_path(root, interface.get(field, "")))
    for field in ("brandColor", "brandColorDark"):
        if field in interface:
            require(re.fullmatch(r"#[0-9A-Fa-f]{6}", interface[field]) is not None, f"{field}: hex color required")
    prompts = interface.get("defaultPrompt", [])
    require(isinstance(prompts, list) and len(prompts) <= 3 and len(set(prompts)) == len(prompts), "Use at most three unique starter prompts")
    require(all(isinstance(prompt, str) and 0 < len(prompt) <= 128 and "@" not in prompt for prompt in prompts), "Invalid starter prompt")
    require(len(interface.get("capabilities", [])) <= 20, "Too many capability labels")
    require(all(isinstance(value, str) and len(value) <= 120 for value in interface.get("capabilities", [])), "Invalid capability label")

    review = extension.get("review", {})
    require(set(review) <= {"test_cases", "demo_recording_url", "commerce", "commerce_description"}, "Review metadata must not contain credentials or reviewer instructions")
    cases = review.get("test_cases", {})
    require(len(cases.get("positive", [])) == 5 and len(cases.get("negative", [])) == 3, "Include five positive and three negative MCP review cases")
    for kind in ("positive", "negative"):
        for case in cases[kind]:
            required = {"description", "prompt"} | ({"tools_triggered", "expected_behavior"} if kind == "positive" else set())
            require(all(isinstance(case.get(key), str) and case[key].strip() for key in required), f"Incomplete {kind} review case")
    for locale, translation in extension.get("publication", {}).get("translations", {}).items():
        require(bool(locale.strip()), "Empty locale")
        require(set(translation) <= {"subtitle", "description"}, f"Invalid translation fields: {locale}")
        for key, limit in (("subtitle", 30), ("description", 4000)):
            if key in translation:
                require(isinstance(translation[key], str) and 0 < len(translation[key].strip()) <= limit, f"Invalid translated {key}: {locale}")

    actual_skills = {path.name for path in (root / "skills").iterdir() if path.is_dir()}
    require(actual_skills == set(SKILL_NAMES), "Exactly four focused skill folders required")
    for name in SKILL_NAMES:
        skill = root / "skills" / name
        entrypoint = skill / "SKILL.md"
        text = entrypoint.read_text(encoding="utf-8")
        require(entrypoint.stat().st_size <= 256 * 1024, f"Skill entrypoint exceeds import limit: {name}")
        frontmatter = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.S)
        require(frontmatter is not None, f"Missing frontmatter: {name}")
        metadata = yaml.safe_load(frontmatter.group(1))
        require(metadata.get("name") == name, f"Skill directory/frontmatter mismatch: {name}")
        require(isinstance(metadata.get("description"), str) and metadata["description"].strip(), f"Missing description: {name}")
        require(not re.search(r"\b(?:TODO|TBD|FIXME)\b|\[INSERT|\[REPLACE", text), f"Unfinished skill scaffold: {name}")

        descriptor = yaml.safe_load((skill / "agents" / "openai.yaml").read_text(encoding="utf-8"))
        dependencies = descriptor.get("dependencies", {}).get("tools", [])
        require(len(dependencies) == 1, f"Exactly one MCP dependency required: {name}")
        dep = dependencies[0]
        require(dep.get("type") == "mcp" and dep.get("value") == "datafinansial" and dep.get("transport") == "streamable_http" and dep.get("url") == ENDPOINT, f"MCP dependency mismatch: {name}")
        ui = descriptor.get("interface", {})
        require(25 <= len(ui.get("short_description", "")) <= 64, f"Skill UI summary length: {name}")
        require(f"${name}" in ui.get("default_prompt", ""), f"Skill prompt must name ${name}")
        require(descriptor.get("policy", {}).get("allow_implicit_invocation", True) is True, f"Automatic skill selection required: {name}")
        for field in ("icon_small", "icon_large"):
            if field not in ui:
                continue
            value = ui[field]
            require(isinstance(value, str) and bool(value.strip()), f"Skill {field}: non-empty relative path required: {name}")
            relative = Path(value)
            require(
                not relative.is_absolute() and ".." not in relative.parts and ":" not in value and "\\" not in value,
                f"Skill icon must resolve within independently imported skill: {name}/{field}",
            )
            icon = (skill / relative).resolve()
            require(icon.is_relative_to(skill.resolve()) and icon.is_file(), f"Missing or escaping skill icon: {name}/{field}")

        skill_files = [path for path in skill.rglob("*") if path.is_file()]
        require(len(skill_files) <= 100 and sum(path.stat().st_size for path in skill_files) <= 5 * 1024 * 1024, f"Skill import limits exceeded: {name}")
        for path in skill_files:
            if path != entrypoint:
                require(path.stat().st_size <= 1024 * 1024, f"Skill supporting resource exceeds 1 MiB: {path.name}")
            if path.suffix != ".md":
                continue
            for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if "://" in link or link.startswith("#"):
                    continue
                target = link.split("#", 1)[0]
                linked = (path.parent / target).resolve()
                require(linked.is_relative_to(skill.resolve()), f"Skill reference must resolve within independently imported skill: {name}/{link}")
                # In the authoring tree, shared references live once under root/references/ and
                # are bundled into each skill/references/ by build.py.
                if check_authoring and not linked.is_file() and linked.parent == (skill / "references").resolve() and linked.name in REFERENCE_NAMES:
                    shared = root / "references" / linked.name
                    require(shared.is_file() and not shared.is_symlink(), f"Missing shared reference: {linked.name}")
                else:
                    require(linked.is_file(), f"Skill reference must resolve within independently imported skill: {name}/{link}")
        for reference in REFERENCE_NAMES:
            bundled = skill / "references" / reference
            if check_authoring:
                source = root / "references" / reference
                require(source.is_file() and not source.is_symlink(), f"Missing shared reference: {reference}")
                require(not SECRET_PATTERN.search(source.read_text(encoding="utf-8")), f"Possible credential in references/{reference}")
                if bundled.exists():
                    require(bundled.read_bytes() == source.read_bytes(), f"Stale shared reference; delete checked-in copy or re-sync: {name}/{reference}")
            else:
                require(bundled.is_file(), f"Missing bundled reference: {name}/{reference}")

    return {"name": manifest["name"], "version": manifest["version"], "skills": list(SKILL_NAMES), "files": len(files), "bytes": sum(path.stat().st_size for path in files)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=PLUGIN_ROOT)
    parser.add_argument("--sync-references", action="store_true")
    parser.add_argument("--installed", action="store_true", help="Validate a package without authoring-only shared references")
    args = parser.parse_args()
    if args.sync_references:
        require(not args.installed, "Installed-package validation must not mutate files")
        sync_references(args.root)
    print(json.dumps(validate(args.root, check_authoring=not args.installed), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValidationError, OSError, yaml.YAMLError) as error:
        raise SystemExit(f"Plugin validation failed: {error}") from error
