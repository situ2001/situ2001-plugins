#!/usr/bin/env python3
"""Install the locked third-party skills, or refresh the lock from upstream."""

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "skills-lock.json"
CLI = ("npx", "--yes", "skills@1.10.1")
AGENTS = ("codex", "claude-code", "antigravity-cli")
CONFIG_DIR_ENV = {
    "codex": "CODEX_HOME",
    "claude-code": "CLAUDE_CONFIG_DIR",
}
UPSTREAM = (
    ("mattpocock/skills", "*"),
    ("herdrdev/herdr", "herdr"),
    ("anthropics/skills", "frontend-design"),
)


@dataclass(frozen=True)
class AgentTarget:
    agent: str
    config_dir: Path | None = None

    @property
    def label(self) -> str:
        return f"{self.agent} ({self.config_dir})" if self.config_dir else self.agent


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


def add_skills(source, names, agents, *, cwd, globally=False, extra_env=None):
    args = [*CLI, "add", source, "--skill", *names, "--agent", *agents, "--yes", "--json"]
    if globally:
        args.append("--global")
    env = {**os.environ, "SKILLS_NO_CONFIG": "1", **(extra_env or {})}
    result = subprocess.run(
        args, cwd=cwd, env=env,
        stdout=subprocess.PIPE, text=True, check=True,
    )
    installed = {}
    for skill in json.loads(result.stdout):
        if skill["status"] != "installed":
            raise ValueError(f"{source}: {skill['name']} was not installed")
        installed[skill["name"]] = skill["hash"]
    if not installed:
        raise ValueError(f"{source}: no requested skills were installed")
    return installed


def locked_sources(path):
    lock = json.loads(path.read_text(encoding="utf-8"))
    if lock["version"] != 2 or not lock["skills"]:
        raise ValueError(f"{path.name} must be a nonempty skills lockfile v2")

    batches = {}
    for name, skill in lock["skills"].items():
        if skill["sourceType"] != "github" or not skill.get("commit") or not skill.get("computedHash"):
            raise ValueError(f"{name}: expected a GitHub source with a locked commit and content hash")
        batches.setdefault((skill["source"], skill["commit"]), {})[name] = skill["computedHash"]
    return batches


def refresh_lock():
    previous_skills = set(json.loads(LOCK.read_text(encoding="utf-8")).get("skills", {})) if LOCK.exists() else set()
    # The CLI writes its portable lockfile only for project-scoped installs.
    with TemporaryDirectory(prefix="situ2001-skills-") as directory:
        workspace = Path(directory)
        for source, selection in UPSTREAM:
            add_skills(source, [selection], ["codex"], cwd=workspace)
        generated = workspace / LOCK.name
        locked_sources(generated)
        new_skills = set(json.loads(generated.read_text(encoding="utf-8"))["skills"])
        LOCK.write_bytes(generated.read_bytes())
    added = sorted(new_skills - previous_skills)
    removed = sorted(previous_skills - new_skills)
    print(f"Refreshed {LOCK.name}. Review its diff before installing.")
    if added:
        print(f"Added upstream skills: {', '.join(added)}")
    if removed:
        print(f"Removed upstream skills (remove from global stores if installed): {', '.join(removed)}")


def install_batch(batches, agents, *, label, extra_env=None):
    for (repo, commit), expected in batches.items():
        source = f"https://github.com/{repo}/tree/{commit}"
        installed = add_skills(source, expected, agents, cwd=ROOT, globally=True, extra_env=extra_env)
        if installed != expected:
            mismatches = sorted(name for name in expected.keys() | installed.keys()
                                if expected.get(name) != installed.get(name))
            raise ValueError(f"{source}: installation does not match the lock: {', '.join(mismatches)}")
        print(f"[{label}] Installed and verified {len(expected)} skills from {repo}@{commit[:12]}.")


def install_locked(targets: list[AgentTarget]):
    batches = locked_sources(LOCK)
    default_agents = [t.agent for t in targets if t.config_dir is None]
    if default_agents:
        install_batch(batches, default_agents, label=", ".join(default_agents))

    for target in targets:
        if target.config_dir is None:
            continue
        if not target.config_dir.is_dir():
            print(f"[{target.label}] Skipped: config dir does not exist.")
            continue
        if target.agent == "codex":
            print(f"[{target.label}] Note: npx skills installs Codex skills into shared ~/.agents/skills (read by all CODEX_HOME profiles).")
        install_batch(
            batches,
            [target.agent],
            label=target.label,
            extra_env={CONFIG_DIR_ENV[target.agent]: str(target.config_dir)},
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--agent",
        action="append",
        metavar="CLIENT[=DIR]",
        help="installation target (codex, claude-code, antigravity-cli, or all; optionally =<config_dir> for codex/claude-code; repeatable; default: codex)",
    )
    mode.add_argument("--refresh-lock", action="store_true", help="resolve the upstream selections without installing global skills")
    args = parser.parse_args()

    if args.refresh_lock:
        refresh_lock()
    else:
        requested = args.agent or ["codex"]
        targets = list(dict.fromkeys(target for spec in requested for target in parse_agent_spec(spec)))
        install_locked(targets)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
