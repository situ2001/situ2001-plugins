#!/usr/bin/env python3
"""Validate and install or refresh the situ2001 plugin across local agent CLIs."""

import argparse
from dataclasses import dataclass
import json
import os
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
CONFIG_DIR_ENV = {
    "codex": "CODEX_HOME",
    "claude-code": "CLAUDE_CONFIG_DIR",
}
ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "disable-model-invocation",
    "allowed-tools",
    "license",
    "metadata",
}


@dataclass(frozen=True)
class AgentTarget:
    agent: str
    config_dir: Path | None = None

    @property
    def label(self) -> str:
        return f"{self.agent} ({self.config_dir})" if self.config_dir else self.agent

    @property
    def cli_arg(self) -> str:
        return f"{self.agent}={self.config_dir}" if self.config_dir else self.agent

    def env(self) -> dict[str, str] | None:
        if self.config_dir is None:
            return None
        return {**os.environ, CONFIG_DIR_ENV[self.agent]: str(self.config_dir)}


def run(*command, capture_output=False, env=None):
    return subprocess.run(
        command, cwd=ROOT, env=env, check=True, text=True, capture_output=capture_output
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


def list_codex_plugins(marketplace, *options, env=None):
    result = run(
        "codex", "plugin", "list", "--marketplace", marketplace, "--json", *options,
        capture_output=True, env=env,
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


def check_target_dir(target: AgentTarget) -> bool:
    if target.config_dir is not None and not target.config_dir.is_dir():
        print(f"[{target.label}] Skipped: config dir does not exist.")
        return False
    return True


def sync_codex(target: AgentTarget, *, setup=False, validate_only=False, refreshed_version: str | None = None) -> str | None:
    if not check_target_dir(target):
        return refreshed_version
    if validate_only:
        print(f"[{target.label}] Manifest validated.")
        return refreshed_version

    env = target.env()
    home = Path.home()
    marketplace_path = home / ".agents/plugins/marketplace.json"
    try:
        manifest = json.loads(marketplace_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        if not setup:
            sys.exit(f"[{target.label}] No personal marketplace at {marketplace_path}. Run with --setup.")
        manifest = {"name": CLAUDE_MARKETPLACE, "interface": {"displayName": "situ2001 Plugins"}}

    marketplace = manifest["name"]
    if setup:
        configure_codex_marketplace(home, marketplace_path, manifest)

    selector = f"{PLUGIN_NAME}@{marketplace}"
    plugins = list_codex_plugins(marketplace, "--available", env=env)
    source = next(
        (
            plugin["source"]
            for plugin in plugins["installed"] + plugins["available"]
            if plugin["pluginId"] == selector
        ),
        None,
    )
    if source is None or source["source"] != "local" or Path(source["path"]).resolve() != ROOT:
        sys.exit(f"[{target.label}] {selector} must point to this checkout ({ROOT}). Run with --setup.")

    if refreshed_version is None:
        run(sys.executable, ROOT / "scripts/refresh-plugin-version.py")
        refreshed_version = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))["version"]

    run("codex", "plugin", "add", selector, env=env)
    installed = list_codex_plugins(marketplace, env=env)["installed"]
    if not any(
        plugin["pluginId"] == selector and plugin["version"] == refreshed_version and plugin["enabled"]
        for plugin in installed
    ):
        sys.exit(f"[{target.label}] Did not report {selector} as enabled at version {refreshed_version}.")

    print(f"[{target.label}] Installed and enabled {selector} {refreshed_version}. Start a new Codex task to load it.")
    return refreshed_version


def sync_claude(target: AgentTarget, *, setup=False, validate_only=False):
    if not check_target_dir(target):
        return
    env = target.env()
    run("claude", "plugin", "validate", ".claude-plugin/plugin.json", env=env)
    run("claude", "plugin", "validate", ".claude-plugin/marketplace.json", env=env)
    if validate_only:
        print(f"[{target.label}] Manifests validated.")
        return

    marketplaces = json.loads(
        run("claude", "plugin", "marketplace", "list", "--json", capture_output=True, env=env)
    )
    entry = next((m for m in marketplaces if m.get("name") == CLAUDE_MARKETPLACE), None)
    if entry is None:
        if not setup:
            sys.exit(f"[{target.label}] Marketplace {CLAUDE_MARKETPLACE} is not registered. Run with --setup.")
        run("claude", "plugin", "marketplace", "add", str(ROOT), env=env)
    else:
        location = entry.get("path") or entry.get("installLocation")
        if location and Path(location).resolve() != ROOT:
            sys.exit(f"[{target.label}] Marketplace {CLAUDE_MARKETPLACE} points to {location}, expected {ROOT}.")
        run("claude", "plugin", "marketplace", "update", CLAUDE_MARKETPLACE, env=env)

    selector = f"{PLUGIN_NAME}@{CLAUDE_MARKETPLACE}"
    installed = json.loads(run("claude", "plugin", "list", "--json", capture_output=True, env=env))
    existing = next((p for p in installed if p.get("id") == selector), None)
    scope = existing.get("scope", "user") if existing else "user"
    if existing is not None:
        # `claude plugin update` skips recopying local directory changes when the release version is unchanged.
        run("claude", "plugin", "uninstall", selector, "--scope", scope, "--keep-data", env=env)
    run("claude", "plugin", "install", selector, "--scope", scope, env=env)

    refreshed = json.loads(run("claude", "plugin", "list", "--json", capture_output=True, env=env))
    record = next((p for p in refreshed if p.get("id") == selector), None)
    if record is None or not record.get("enabled"):
        sys.exit(f"[{target.label}] Did not report {selector} as enabled.")

    install_path = record.get("installPath")
    if install_path:
        expected_skills = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
        actual_skills = sorted(p.name for p in (Path(install_path) / "skills").iterdir() if p.is_dir())
        if actual_skills != expected_skills:
            sys.exit(
                f"[{target.label}] Installed cache skills mismatch in {install_path}: "
                f"missing={sorted(set(expected_skills) - set(actual_skills))}, "
                f"extra={sorted(set(actual_skills) - set(expected_skills))}"
            )

    print(f"[{target.label}] Installed and enabled {selector} ({record.get('version')}). Restart Claude Code to load changes.")


def sync_antigravity(target: AgentTarget, *, validate_only=False):
    run("agy", "plugin", "validate", str(ROOT))
    if validate_only:
        print(f"[{target.label}] Plugin validated.")
        return

    run("agy", "plugin", "install", str(ROOT))
    installed = json.loads(run("agy", "plugin", "list", "--json", capture_output=True))
    record = next((p for p in installed if p.get("name") == PLUGIN_NAME), None)
    if record is None or not record.get("enabled"):
        sys.exit(f"[{target.label}] Did not report {PLUGIN_NAME} as enabled.")

    expected_skills = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
    actual_skills = sorted(record.get("skills", []))
    if actual_skills != expected_skills:
        sys.exit(
            f"[{target.label}] Installed skills mismatch: "
            f"missing={sorted(set(expected_skills) - set(actual_skills))}, "
            f"extra={sorted(set(actual_skills) - set(expected_skills))}"
        )

    print(f"[{target.label}] Installed and enabled {PLUGIN_NAME} ({len(actual_skills)} skills). Start a new agy conversation to load it.")


def parse_agent_spec(spec: str) -> list[AgentTarget]:
    if "=" in spec:
        name, raw_dir = spec.split("=", 1)
    else:
        name, raw_dir = spec, None

    if name == "all":
        if raw_dir is not None:
            raise ValueError("'all' cannot take a config dir; specify per-agent targets like claude-code=~/.tclaude")
        return [AgentTarget(agent) for agent in AGENTS]

    if name not in AGENTS:
        raise ValueError(f"Unsupported agent {name!r}; expected one of {', '.join((*AGENTS, 'all'))}")

    if raw_dir is None:
        return [AgentTarget(name)]

    if not raw_dir.strip():
        raise ValueError(f"{spec!r}: config dir cannot be empty")
    if name not in CONFIG_DIR_ENV:
        raise ValueError(f"{name} does not support a custom config dir")
    return [AgentTarget(name, Path(raw_dir).expanduser().resolve())]


def resolve_targets(requested: list[str] | None) -> list[AgentTarget]:
    if not requested:
        detected = [AgentTarget(agent) for agent in AGENTS if shutil.which(AGENT_BINARIES[agent])]
        if not detected:
            sys.exit("No supported agent CLI (codex, claude, agy) found on PATH.")
        return detected

    selected = list(dict.fromkeys(target for spec in requested for target in parse_agent_spec(spec)))
    missing = sorted({t.agent for t in selected if not shutil.which(AGENT_BINARIES[t.agent])})
    if missing:
        sys.exit(f"Requested agent CLI not found on PATH: {', '.join(missing)}")
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--agent",
        action="append",
        metavar="CLIENT[=DIR]",
        help="target client (codex, claude-code, antigravity-cli, or all; optionally =<config_dir> for codex/claude-code; repeatable; default: all detected CLIs on PATH)",
    )
    parser.add_argument(
        "--setup",
        action="store_true",
        help="configure local marketplaces on first-time setup before installing",
    )
    parser.add_argument(
        "--third-party",
        action="store_true",
        help="also install locked third-party skills for the selected targets",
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
    targets = resolve_targets(args.agent)

    codex_version: str | None = None
    for target in targets:
        if target.agent == "codex":
            codex_version = sync_codex(
                target,
                setup=args.setup,
                validate_only=args.validate_only,
                refreshed_version=codex_version,
            )
        elif target.agent == "claude-code":
            sync_claude(target, setup=args.setup, validate_only=args.validate_only)
        elif target.agent == "antigravity-cli":
            sync_antigravity(target, validate_only=args.validate_only)

    if args.third_party and not args.validate_only:
        command = [sys.executable, str(ROOT / "scripts/install-third-party-skills.py")]
        for target in targets:
            command.extend(["--agent", target.cli_arg])
        run(*command)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError) as error:
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            print(error.stderr.strip(), file=sys.stderr)
        sys.exit(str(error))
