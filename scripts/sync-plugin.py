#!/usr/bin/env python3
"""Validate and install or refresh the situ2001 plugin across local agent CLIs."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
PLUGIN_NAME = "situ2001"
CLAUDE_MARKETPLACE = "situ2001-plugins"
AGENTS = ("codex", "claude-code", "antigravity-cli")
AGENT_BINARIES = {
    "codex": "codex",
    "claude-code": "claude",
    "antigravity-cli": "agy",
}
ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "disable-model-invocation",
    "allowed-tools",
    "license",
    "metadata",
}


def run(*command, capture_output=False):
    return subprocess.run(
        command, cwd=ROOT, check=True, text=True, capture_output=capture_output
    ).stdout


def parse_frontmatter(skill_md):
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{skill_md}: missing YAML frontmatter start")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise ValueError(f"{skill_md}: unterminated YAML frontmatter")

    fields = {}
    current_key = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace():
            if current_key is None:
                raise ValueError(f"{skill_md}: unexpected indented line in frontmatter")
            fields[current_key] = (fields[current_key] + " " + line.strip()).strip()
            continue
        if ":" not in line:
            raise ValueError(f"{skill_md}: invalid frontmatter line: {line}")
        key, value = line.split(":", 1)
        current_key = key.strip()
        fields[current_key] = value.strip()
    return fields


def validate_skill_dir(skill_dir):
    path = Path(skill_dir)
    if not path.is_absolute():
        path = ROOT / path
    skill_md = path / "SKILL.md"
    if not skill_md.is_file():
        raise ValueError(f"{path}: missing SKILL.md")

    fields = parse_frontmatter(skill_md)
    unknown = sorted(set(fields) - ALLOWED_FRONTMATTER_KEYS)
    if unknown:
        raise ValueError(f"{skill_md}: unexpected frontmatter keys: {', '.join(unknown)}")
    if fields.get("name") != path.name:
        raise ValueError(f"{skill_md}: frontmatter name {fields.get('name')!r} != directory {path.name!r}")
    if not fields.get("description"):
        raise ValueError(f"{skill_md}: description must be non-empty")
    disable = fields.get("disable-model-invocation")
    if disable is not None and disable not in ("true", "false"):
        raise ValueError(f"{skill_md}: disable-model-invocation must be true or false")


def validate_repo(skill_dirs):
    manifests = {}
    for rel in (
        ".codex-plugin/plugin.json",
        ".claude-plugin/plugin.json",
        ".antigravity-plugin/plugin.json",
    ):
        manifests[rel] = json.loads((ROOT / rel).read_text(encoding="utf-8"))

    for rel in (".claude-plugin/marketplace.json", "hooks.json", "hooks/hooks.json"):
        json.loads((ROOT / rel).read_text(encoding="utf-8"))

    releases = {rel: data["version"].split("+", 1)[0] for rel, data in manifests.items()}
    if len(set(releases.values())) != 1:
        raise ValueError(f"Release version mismatch across manifests: {releases}")

    descriptions = {rel: data["description"] for rel, data in manifests.items()}
    if len(set(descriptions.values())) != 1:
        raise ValueError(f"Description mismatch across manifests: {descriptions}")

    targets = (
        [Path(d) for d in skill_dirs]
        if skill_dirs
        else sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    )
    for target in targets:
        validate_skill_dir(target)

    run("git", "diff", "--check", "HEAD")
    print(f"Validated manifests, hooks, and {len(targets)} skills.")


def list_codex_plugins(marketplace, *options):
    result = run(
        "codex", "plugin", "list", "--marketplace", marketplace, "--json", *options,
        capture_output=True,
    )
    return json.loads(result)


def configure_codex_marketplace(home, marketplace_path, marketplace):
    plugins = marketplace.setdefault("plugins", [])
    entry = next((plugin for plugin in plugins if plugin["name"] == PLUGIN_NAME), None)
    local_path = home / "plugins" / PLUGIN_NAME

    if entry is not None:
        source = entry["source"]
        if source["source"] != "local":
            sys.exit(f"{PLUGIN_NAME} already has a non-local source in {marketplace_path}.")
        configured_path = home / source["path"]
        if configured_path.resolve() == ROOT:
            return
        if configured_path != local_path:
            sys.exit(f"{PLUGIN_NAME} already points to {configured_path}. Expected {ROOT}.")

    if local_path.resolve() != ROOT:
        local_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            local_path.symlink_to(ROOT, target_is_directory=True)
        except FileExistsError:
            sys.exit(f"{local_path} already exists. Expected it to point to {ROOT}.")

    if entry is not None:
        return

    plugins.append(
        {
            "name": PLUGIN_NAME,
            "source": {"source": "local", "path": f"./plugins/{PLUGIN_NAME}"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
            "category": "Productivity",
        }
    )
    destination = marketplace_path.resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp_dir:
        temporary_path = Path(temp_dir) / destination.name
        temporary_path.write_text(
            json.dumps(marketplace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        temporary_path.replace(destination)


def sync_codex(*, setup=False, validate_only=False):
    if validate_only:
        print("[codex] Manifest validated.")
        return

    home = Path.home()
    marketplace_path = home / ".agents/plugins/marketplace.json"
    try:
        manifest = json.loads(marketplace_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        if not setup:
            sys.exit(f"[codex] No personal marketplace at {marketplace_path}. Run with --setup.")
        manifest = {"name": CLAUDE_MARKETPLACE, "interface": {"displayName": "situ2001 Plugins"}}

    marketplace = manifest["name"]
    if setup:
        configure_codex_marketplace(home, marketplace_path, manifest)

    selector = f"{PLUGIN_NAME}@{marketplace}"
    plugins = list_codex_plugins(marketplace, "--available")
    source = next(
        (
            plugin["source"]
            for plugin in plugins["installed"] + plugins["available"]
            if plugin["pluginId"] == selector
        ),
        None,
    )
    if source is None or source["source"] != "local" or Path(source["path"]).resolve() != ROOT:
        sys.exit(f"[codex] {selector} must point to this checkout ({ROOT}). Run with --setup.")

    run(sys.executable, ROOT / "scripts/refresh-plugin-version.py")
    version = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))["version"]

    run("codex", "plugin", "add", selector)
    installed = list_codex_plugins(marketplace)["installed"]
    if not any(
        plugin["pluginId"] == selector and plugin["version"] == version and plugin["enabled"]
        for plugin in installed
    ):
        sys.exit(f"[codex] Did not report {selector} as enabled at version {version}.")

    print(f"[codex] Installed and enabled {selector} {version}. Start a new Codex task to load it.")


def sync_claude(*, setup=False, validate_only=False):
    run("claude", "plugin", "validate", ".claude-plugin/plugin.json")
    run("claude", "plugin", "validate", ".claude-plugin/marketplace.json")
    if validate_only:
        print("[claude-code] Manifests validated.")
        return

    marketplaces = json.loads(run("claude", "plugin", "marketplace", "list", "--json", capture_output=True))
    entry = next((m for m in marketplaces if m.get("name") == CLAUDE_MARKETPLACE), None)
    if entry is None:
        if not setup:
            sys.exit(f"[claude-code] Marketplace {CLAUDE_MARKETPLACE} is not registered. Run with --setup.")
        run("claude", "plugin", "marketplace", "add", str(ROOT))
    else:
        location = entry.get("path") or entry.get("installLocation")
        if location and Path(location).resolve() != ROOT:
            sys.exit(f"[claude-code] Marketplace {CLAUDE_MARKETPLACE} points to {location}, expected {ROOT}.")
        run("claude", "plugin", "marketplace", "update", CLAUDE_MARKETPLACE)

    selector = f"{PLUGIN_NAME}@{CLAUDE_MARKETPLACE}"
    installed = json.loads(run("claude", "plugin", "list", "--json", capture_output=True))
    existing = next((p for p in installed if p.get("id") == selector), None)
    scope = existing.get("scope", "user") if existing else "user"
    if existing is not None:
        # `claude plugin update` skips recopying local directory changes when the release version is unchanged.
        run("claude", "plugin", "uninstall", selector, "--scope", scope, "--keep-data")
    run("claude", "plugin", "install", selector, "--scope", scope)

    refreshed = json.loads(run("claude", "plugin", "list", "--json", capture_output=True))
    record = next((p for p in refreshed if p.get("id") == selector), None)
    if record is None or not record.get("enabled"):
        sys.exit(f"[claude-code] Did not report {selector} as enabled.")

    install_path = record.get("installPath")
    if install_path:
        expected_skills = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
        actual_skills = sorted(p.name for p in (Path(install_path) / "skills").iterdir() if p.is_dir())
        if actual_skills != expected_skills:
            sys.exit(
                f"[claude-code] Installed cache skills mismatch in {install_path}: "
                f"missing={sorted(set(expected_skills) - set(actual_skills))}, "
                f"extra={sorted(set(actual_skills) - set(expected_skills))}"
            )

    print(f"[claude-code] Installed and enabled {selector} ({record.get('version')}). Restart Claude Code to load changes.")


def sync_antigravity(*, validate_only=False):
    run("agy", "plugin", "validate", str(ROOT))
    if validate_only:
        print("[antigravity-cli] Plugin validated.")
        return

    run("agy", "plugin", "install", str(ROOT))
    installed = json.loads(run("agy", "plugin", "list", "--json", capture_output=True))
    record = next((p for p in installed if p.get("name") == PLUGIN_NAME), None)
    if record is None or not record.get("enabled"):
        sys.exit(f"[antigravity-cli] Did not report {PLUGIN_NAME} as enabled.")

    expected_skills = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
    actual_skills = sorted(record.get("skills", []))
    if actual_skills != expected_skills:
        sys.exit(
            f"[antigravity-cli] Installed skills mismatch: "
            f"missing={sorted(set(expected_skills) - set(actual_skills))}, "
            f"extra={sorted(set(actual_skills) - set(expected_skills))}"
        )

    print(f"[antigravity-cli] Installed and enabled {PLUGIN_NAME} ({len(actual_skills)} skills). Start a new agy conversation to load it.")


def resolve_agents(requested):
    if not requested:
        detected = [agent for agent in AGENTS if shutil.which(AGENT_BINARIES[agent])]
        if not detected:
            sys.exit("No supported agent CLI (codex, claude, agy) found on PATH.")
        return detected

    selected = []
    for item in requested:
        targets = AGENTS if item == "all" else (item,)
        for agent in targets:
            if agent not in selected:
                selected.append(agent)

    missing = [agent for agent in selected if not shutil.which(AGENT_BINARIES[agent])]
    if missing:
        sys.exit(f"Requested agent CLI not found on PATH: {', '.join(missing)}")
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--agent",
        choices=(*AGENTS, "all"),
        action="append",
        help="target client (repeatable, or 'all'; default: all detected clients on PATH)",
    )
    parser.add_argument(
        "--setup",
        action="store_true",
        help="configure local marketplaces on first-time setup before installing",
    )
    parser.add_argument(
        "--third-party",
        action="store_true",
        help="also install locked third-party skills for the selected agents",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="validate manifests, skills, and CLI checks without installing",
    )
    parser.add_argument(
        "skills",
        nargs="*",
        metavar="SKILL_DIR",
        help="specific skill directories to validate (default: all under skills/)",
    )
    args = parser.parse_args()

    validate_repo(args.skills)
    agents = resolve_agents(args.agent)

    for agent in agents:
        if agent == "codex":
            sync_codex(setup=args.setup, validate_only=args.validate_only)
        elif agent == "claude-code":
            sync_claude(setup=args.setup, validate_only=args.validate_only)
        elif agent == "antigravity-cli":
            sync_antigravity(validate_only=args.validate_only)

    if args.third_party and not args.validate_only:
        command = [sys.executable, str(ROOT / "scripts/install-third-party-skills.py")]
        for agent in agents:
            command.extend(["--agent", agent])
        run(*command)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError) as error:
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            print(error.stderr.strip(), file=sys.stderr)
        sys.exit(str(error))
