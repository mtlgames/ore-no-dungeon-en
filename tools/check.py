"""check.py: the repo's one-command check (the pre-commit hook runs it). Runs its steps side by side, prints each
step's result, exits 1 if any step fails.

    python -X utf8 tools/check.py             tests and lint
    python -X utf8 tools/check.py --build     and build/ore-no-dungeon_en.iso, read back"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]


def steps():
    yield "dump", PY + ["tools/check_rom.py"]
    yield "lint", PY + ["tools/batches.py", "lint"]
    yield "textures", PY + ["tools/gfx.py", "check"]
    yield "movies", PY + ["tools/movie.py", "check"]
    yield "polish list", PY + ["-c", r"import re; assert not re.search(r'^\s*- \[ \]', "
                                     "open('docs/polish.md', encoding='utf-8').read(), re.M), 'open items'"]
    if "--build" in sys.argv:
        yield "English disc", PY + ["tools/build.py"]
    for test in sorted((ROOT / "tests").glob("test_*.py")):
        yield test.name, PY + ["-m", "pytest", "-q", "-p", "no:cacheprovider", str(test)]


def run(step):
    name, cmd = step
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return name, p.returncode, (p.stdout + p.stderr).strip()


if __name__ == "__main__":
    bad = 0
    with ThreadPoolExecutor(4) as pool:
        for name, code, out in pool.map(run, steps()):
            print(f"{'PASS' if code == 0 else 'FAIL'} {name}")
            if code:
                bad += 1
                print(out)
    sys.exit(1 if bad else 0)
