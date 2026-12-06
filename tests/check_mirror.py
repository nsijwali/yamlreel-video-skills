#!/usr/bin/env python3
"""Check that this repo is an exact mirror of the skill bundled in yamlreel (the source of truth).

Usage: tests/check_mirror.py [--smoke] [--skill-dir DIR]
Finds the bundled skill with `yamlreel skill path` ($YAMLREEL_BIN, else `yamlreel` on PATH) unless --skill-dir is given.
Lists every file that differs, is missing, or is extra among SKILL.md, references/, scripts/ and examples/.
--smoke also previews examples/code-tip-python.yaml (vertical) with scripts/render.py and requires exit 0.
Stdlib only, Python 3.10+. Exit 0 when identical (and the smoke render passes), 1 otherwise.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = ("SKILL.md", "references", "scripts", "examples")


def bundled_dir() -> Path:
    ym = os.environ.get("YAMLREEL_BIN") or shutil.which("yamlreel")
    if not ym:
        sys.exit("yamlreel not found: install it, or set $YAMLREEL_BIN, or pass --skill-dir")
    r = subprocess.run([ym, "skill", "path"], capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not r.stdout.strip():
        sys.exit("`%s skill path` failed (exit %d): %s" % (ym, r.returncode, (r.stderr or r.stdout).strip()))
    return Path(r.stdout.strip())


def files_of(base: Path) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for part in PARTS:
        p = base / part
        items = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file()) if p.is_dir() else []
        for f in items:
            rel = f.relative_to(base)
            if "__pycache__" not in rel.parts and f.suffix != ".pyc":
                found[rel.as_posix()] = f
    return found


def compare(source: Path, mirror: Path) -> list[str]:
    a, b = files_of(source), files_of(mirror)
    problems = ["missing here: %s" % n for n in sorted(a.keys() - b.keys())]
    problems += ["extra here: %s" % n for n in sorted(b.keys() - a.keys())]
    problems += ["differs: %s" % n for n in sorted(a.keys() & b.keys()) if a[n].read_bytes() != b[n].read_bytes()]
    return problems


def smoke() -> int:
    with tempfile.TemporaryDirectory(prefix="mirror-smoke-") as tmp:
        cmd = [sys.executable, str(ROOT / "scripts" / "render.py"), str(ROOT / "examples" / "code-tip-python.yaml"),
               "--stage", "preview", "--format", "vertical", "--out", str(Path(tmp) / "out")]
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, env=env)
        if r.returncode != 0:
            print("smoke render failed (exit %d)\n%s\n%s" % (r.returncode, r.stdout[-2000:], r.stderr[-2000:]))
        else:
            print("smoke render ok")
        return r.returncode


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--smoke", action="store_true", help="also preview examples/code-tip-python.yaml")
    ap.add_argument("--skill-dir", type=Path, help="compare with this folder instead of asking `yamlreel skill path`")
    args = ap.parse_args()
    source = args.skill_dir or bundled_dir()
    problems = compare(source, ROOT)
    for p in problems:
        print(p)
    if problems:
        print("not a mirror of %s: %d problem(s); copy that folder's SKILL.md, references, scripts and examples here" % (source, len(problems)))
        return 1
    print("mirror ok: identical to %s" % source)
    return smoke() if args.smoke else 0


if __name__ == "__main__":
    sys.exit(main())
