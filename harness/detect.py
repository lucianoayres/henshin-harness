#!/usr/bin/env python3
"""Classify a repository for setup: empty (new project), young, or existing.

    python3 detect.py --repo .   ->  {"mode", "git", "commits", "source_files", "test_cmd"}

empty     no source files yet (only docs, licence, config): setup scaffolds a new project
young     some code but little history (< 15 commits and < 40 source files)
existing  everything else: setup reads the history, hotspots and tests
"""
import argparse
import json
import os
import subprocess
from pathlib import Path

NOT_SOURCE_DIRS = (".henshin/", ".claude/", ".github/", ".git/", ".agents/", ".codex/")
NOT_SOURCE_NAMES = {"license", "licence", "copying", ".gitignore", ".gitattributes", ".editorconfig"}
NOT_SOURCE_EXT = (".md", ".txt", ".rst")
YOUNG_COMMITS, YOUNG_FILES = 15, 40


def _git(repo, *args):
    p = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def _files(repo):
    listed = _git(repo, "ls-files", "--cached", "--others", "--exclude-standard")
    if listed is not None:
        return [l for l in listed.splitlines() if l]
    out = []
    for root, dirs, names in os.walk(repo):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        out += [str(Path(root, n).relative_to(repo)) for n in names]
    return out


def is_source(rel):
    name = rel.rsplit("/", 1)[-1].lower()
    return not (rel.startswith(NOT_SOURCE_DIRS) or name.split(".")[0] in NOT_SOURCE_NAMES
                or name in NOT_SOURCE_NAMES or name.endswith(NOT_SOURCE_EXT))


def guess_test_cmd(repo, files):
    repo = Path(repo)
    pkg = repo / "package.json"
    if pkg.exists():
        try:
            test = json.loads(pkg.read_text()).get("scripts", {}).get("test", "")
        except ValueError:
            test = ""
        if test and "no test specified" not in test:
            return "npm test"
    pyproject = repo / "pyproject.toml"
    if ((pyproject.exists() and "pytest" in pyproject.read_text()) or (repo / "pytest.ini").exists()
            or any(f.rsplit("/", 1)[-1].startswith("test_") and f.endswith(".py") for f in files)):
        return "python3 -m pytest -q"
    if (repo / "go.mod").exists():
        return "go test ./..."
    if (repo / "Cargo.toml").exists():
        return "cargo test"
    return ""


def detect(repo):
    repo = str(Path(repo).resolve())
    is_git = _git(repo, "rev-parse", "--show-toplevel") is not None
    commits = int(_git(repo, "rev-list", "--count", "HEAD") or 0) if is_git else 0
    files = _files(repo)
    source = [f for f in files if is_source(f)]
    if not source:
        mode = "empty"
    elif commits < YOUNG_COMMITS and len(source) < YOUNG_FILES:
        mode = "young"
    else:
        mode = "existing"
    return {"mode": mode, "git": is_git, "commits": commits, "source_files": len(source),
            "test_cmd": guess_test_cmd(repo, files)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".")
    print(json.dumps(detect(ap.parse_args().repo), indent=2))
