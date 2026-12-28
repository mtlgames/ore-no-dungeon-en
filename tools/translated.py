"""Phase 6 gate: script, story reviews, textures and movie captions, side by side. Exits 1 if any step fails.

    python -X utf8 tools/translated.py

The movies are rebuilt from the disc with `tools/pmf.py extract` and `tools/movie.py`; they are not in git."""
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import batches
import check

STORY = "work/qa/story"
STEPS = {
    "script": ["tools/batches.py", "check"],
    "lint": ["tools/batches.py", "lint"],
    "story reviews": ["tools/skill.py", "qa_gate.py", "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts"],
    "textures": ["tools/gfx.py", "check"],
    "movies": ["tools/movie.py", "check"],
}

def stale_chapters():
    """Chapters whose reviewed export differs from the script as it is now."""
    with tempfile.TemporaryDirectory() as tmp:
        if batches.chapters(check.ROOT / "docs/synopsis.md", Path(tmp)):
            return ["export failed"]
        now, reviewed = ({p.name: p.read_bytes() for p in Path(d).glob("*.txt")} for d in (tmp, check.ROOT / STORY / "chapters"))
    return sorted(n for n in now.keys() | reviewed.keys() if now.get(n) != reviewed.get(n))


if __name__ == "__main__":
    stale = stale_chapters()
    print(f"FAIL chapters changed since their review: {stale}" if stale else "PASS chapters match the script")
    bad = len(stale)
    with ThreadPoolExecutor(len(STEPS)) as pool:
        for name, code, out in pool.map(check.run, [(n, check.PY + c) for n, c in STEPS.items()]):
            print(f"{'PASS' if code == 0 else 'FAIL'} {name}: {out if code else out.splitlines()[-1]}")
            bad += code != 0
    sys.exit(bool(bad))
