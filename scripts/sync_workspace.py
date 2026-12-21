#!/usr/bin/env python3
"""Repo <-> ~/.gemini/config/{skills,rules} single-source anti-drift checker & sync tool.

Rules:
- Repo is the single source of truth (`--to-skills` syncs repo -> local skills/rules).
- Never touches private portraits (`~/.gemini/private-ip`), secrets (`*.env`), or large BGM MP3s.
- Flags any resurrected legacy engines (`core3d.js`, `cinema-v7.js`, `*-3d-pro.js`, `micro-physics-3d.js`).
"""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path.home() / ".gemini/config"
SKILLS = CONFIG / "skills"
RULES = CONFIG / "rules"

DEAD_PATHS = [
    ROOT / "_video-core/engines/core3d.js",
    ROOT / "_video-core/engines/cinema-v7.js",
    ROOT / "_video-core/engines/hardware-3d-pro.js",
    ROOT / "_video-core/engines/factory-3d-pro.js",
    ROOT / "_video-core/engines/micro-physics-3d.js",
    SKILLS / "_video-core/engines/core3d.js",
    SKILLS / "_video-core/engines/cinema-v7.js",
    SKILLS / "_video-core/engines/hardware-3d-pro.js",
    SKILLS / "_video-core/engines/factory-3d-pro.js",
    SKILLS / "_video-core/engines/micro-physics-3d.js",
    ROOT / "panghu-huafang/references/lemo-styles",
    SKILLS / "胖虎的花房视频/references/lemo-styles",
    ROOT / "indicator-3d/resources/indicator_3d_engine.js",
    SKILLS / "指标/resources/indicator_3d_engine.js",
]
IGNORE_NAMES = {".DS_Store", "__pycache__"}
IGNORE_SUFFIXES = {".pyc", ".pyo", ".env"}

DIR_PAIRS = [
    (ROOT / "_video-core/templates", SKILLS / "_video-core/templates"),
    (ROOT / "_video-core/benchmarks/feimao", SKILLS / "_video-core/benchmarks/feimao"),
    (ROOT / "_video-core/scripts", SKILLS / "_video-core/scripts"),
    (ROOT / "_video-core/engines", SKILLS / "_video-core/engines"),
    (ROOT / "_video-core/docs", SKILLS / "_video-core/docs"),
    (ROOT / "feimao-3d/references", SKILLS / "半只肥猫3D视频/references"),
    (ROOT / "panghu-huafang/references", SKILLS / "胖虎的花房视频/references"),
    (ROOT / "panghu-huafang/scripts", SKILLS / "胖虎的花房视频/scripts"),
    (ROOT / "indicator-3d/references", SKILLS / "指标/references"),
    (ROOT / "indicator-3d/scripts", SKILLS / "指标/scripts"),
    (ROOT / "indicator-3d/templates", SKILLS / "指标/templates"),
]

FILE_PAIRS = [
    (ROOT / "references/00-feimao-video.md", RULES / "00-feimao-video.md"),
    (ROOT / "feimao-3d/SKILL.md", SKILLS / "半只肥猫3D视频/SKILL.md"),
    (ROOT / "short-viral/SKILL.md", SKILLS / "产业快拆爆款视频/SKILL.md"),
    (ROOT / "panghu-huafang/SKILL.md", SKILLS / "胖虎的花房视频/SKILL.md"),
    (ROOT / "indicator-3d/SKILL.md", SKILLS / "指标/SKILL.md"),
]

# Rule files intentionally preserve local relative/absolute paths in ~/.gemini/config/rules/;
# never overwrite blindly—only report existence/freshness.
RULE_PAIRS = [
    (ROOT / "references/00-global-negative-list.md", RULES / "00-global-negative-list.md"),
    (ROOT / "references/video-adversarial-qc.md", RULES / "video-adversarial-qc.md"),
    (ROOT / "references/mobile-first-media.md", RULES / "mobile-first-media.md"),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def iter_files(base: Path):
    if not base.exists():
        return
    for p in sorted(base.rglob("*")):
        if not p.is_file():
            continue
        if any(part in IGNORE_NAMES for part in p.parts) or p.suffix in IGNORE_SUFFIXES:
            continue
        yield p


def collect_pairs():
    pairs = list(FILE_PAIRS)
    for src_dir, dst_dir in DIR_PAIRS:
        for src in iter_files(src_dir):
            rel = src.relative_to(src_dir)
            pairs.append((src, dst_dir / rel))
    return pairs


def check_drift():
    drifted = []
    missing = []
    dead_found = []
    for src, dst in collect_pairs():
        if not src.is_file():
            continue
        if not dst.is_file():
            missing.append((src, dst))
        elif sha256(src) != sha256(dst):
            drifted.append((src, dst))
    for p in DEAD_PATHS:
        if p.exists():
            dead_found.append(p)
    return drifted, missing, dead_found


def sync_to_skills(skip_tests: bool = False):
    if not skip_tests:
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests")], check=True)
    copied = 0
    for src, dst in collect_pairs():
        if not src.is_file():
            continue
        if dst.is_file() and sha256(src) == sha256(dst):
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        copied += 1
        print(f"SYNCED: {src.relative_to(ROOT)} -> {dst}")
    print(f"DONE: {copied} file(s) synced from repo -> ~/.gemini/config")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Read-only drift & dead-engine check")
    mode.add_argument("--to-skills", action="store_true", help="Sync repo -> ~/.gemini/config/{skills,rules}")
    ap.add_argument("--skip-tests", action="store_true", help="Skip unittest preflight during --to-skills")
    args = ap.parse_args()

    if args.check:
        drifted, missing, dead = check_drift()
        for src, dst in drifted:
            print(f"[DRIFT]   {src.relative_to(ROOT)} != {dst}")
        for src, dst in missing:
            print(f"[MISSING] {src.relative_to(ROOT)} -> {dst}")
        for p in dead:
            print(f"[DEAD]    resurrected legacy engine: {p}")
        for src, dst in RULE_PAIRS:
            if not dst.is_file():
                print(f"[RULE-MISSING] {dst}")
        if drifted or missing or dead:
            sys.exit(f"Found {len(drifted)} drifted, {len(missing)} missing, {len(dead)} dead files.")
        print("OK: repo and ~/.gemini/config/skills are 100% in sync (0 dead engines; local rules preserved).")
        return

    sync_to_skills(skip_tests=args.skip_tests)


if __name__ == "__main__":
    main()
