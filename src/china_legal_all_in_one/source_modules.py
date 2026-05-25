"""Setup helpers for optional upstream source repositories."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def print_json(data: object) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def load_modules(root: Path) -> dict:
    with (root / "references" / "modules.json").open("r", encoding="utf-8") as handle:
        return json.load(handle)["modules"]


def source_root(root: Path) -> Path:
    return root / "source-repos"


def git_executable() -> str | None:
    return shutil.which("git")


def select_modules(all_modules: dict, names: list[str]) -> dict:
    if not names or names == ["all"]:
        return all_modules
    unknown = sorted(set(names) - set(all_modules))
    if unknown:
        raise ValueError(f"unknown module(s): {', '.join(unknown)}")
    return {name: all_modules[name] for name in names}


def module_status(root: Path, modules: dict) -> dict:
    src_root = source_root(root)
    src_root.mkdir(exist_ok=True)
    return {
        "source_root": str(src_root),
        "git": git_executable(),
        "modules": {
            name: {
                "url": meta["url"],
                "path": str(src_root / name),
                "exists": (src_root / name).exists(),
                "is_git_checkout": (src_root / name / ".git").exists(),
                "non_empty": (src_root / name).exists() and any((src_root / name).iterdir()),
                "runtime": meta.get("runtime"),
                "role": meta.get("role"),
            }
            for name, meta in modules.items()
        },
    }


def run_git(root: Path, args: list[str], dry_run: bool) -> dict:
    command = [git_executable() or "git", *args]
    if dry_run:
        return {"command": command, "status": "dry-run"}
    completed = subprocess.run(
        command,
        cwd=root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return {
        "command": command,
        "status": "ok" if completed.returncode == 0 else "error",
        "returncode": completed.returncode,
        "stdout": completed.stdout.strip(),
        "stderr": completed.stderr.strip(),
    }


def clone_modules(root: Path, modules: dict, *, dry_run: bool) -> dict:
    if not git_executable() and not dry_run:
        return {
            "status": "error",
            "error": "git executable not found on PATH",
            "hint": "Install Git or run this command in an environment with git available.",
        }
    src_root = source_root(root)
    src_root.mkdir(exist_ok=True)
    results = {}
    for name, meta in modules.items():
        target = src_root / name
        if target.exists() and any(target.iterdir()):
            results[name] = {
                "status": "skipped-existing",
                "path": str(target),
                "message": "Directory already exists and is not empty.",
            }
            continue
        results[name] = run_git(root, ["clone", meta["url"], str(target)], dry_run)
    return {"status": "ok", "mode": "fetch", "results": results}


def add_submodules(root: Path, modules: dict, *, dry_run: bool) -> dict:
    if not git_executable() and not dry_run:
        return {
            "status": "error",
            "error": "git executable not found on PATH",
            "hint": "Install Git or run this command in an environment with git available.",
        }
    if not (root / ".git").exists() and not dry_run:
        return {
            "status": "error",
            "error": "repository is not initialized as git",
            "hint": "Run git init before adding submodules.",
        }
    src_root = source_root(root)
    src_root.mkdir(exist_ok=True)
    results = {}
    for name, meta in modules.items():
        target = src_root / name
        if target.exists() and any(target.iterdir()):
            results[name] = {
                "status": "skipped-existing",
                "path": str(target),
                "message": "Directory already exists and is not empty.",
            }
            continue
        results[name] = run_git(root, ["submodule", "add", meta["url"], str(target)], dry_run)
    return {"status": "ok", "mode": "submodule", "results": results}


def run_command(root: Path, command: str, modules: list[str], *, dry_run: bool = False) -> tuple[int, dict]:
    all_modules = load_modules(root)
    try:
        selected = select_modules(all_modules, modules)
    except ValueError as exc:
        return 2, {"status": "error", "error": str(exc), "known_modules": sorted(all_modules)}

    if command == "status":
        return 0, {"status": "ok", **module_status(root, selected)}
    if command == "fetch":
        result = clone_modules(root, selected, dry_run=dry_run)
        return (0 if result["status"] == "ok" else 2), result
    if command == "submodule":
        result = add_submodules(root, selected, dry_run=dry_run)
        return (0 if result["status"] == "ok" else 2), result
    raise ValueError(f"unknown source module command: {command}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Set up optional source repositories")
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status", help="Show source module local status")
    status.add_argument("modules", nargs="*", default=["all"], help="Module names or all")

    fetch = sub.add_parser("fetch", help="Clone missing source modules")
    fetch.add_argument("modules", nargs="*", default=["all"], help="Module names or all")
    fetch.add_argument("--dry-run", action="store_true")

    submodule = sub.add_parser("submodule", help="Add missing source modules as Git submodules")
    submodule.add_argument("modules", nargs="*", default=["all"], help="Module names or all")
    submodule.add_argument("--dry-run", action="store_true")

    return parser


def main(root: Path, argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    exit_code, payload = run_command(
        root,
        args.command,
        args.modules,
        dry_run=getattr(args, "dry_run", False),
    )
    print_json(payload)
    return exit_code
