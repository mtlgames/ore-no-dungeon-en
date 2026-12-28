# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release (phases 0-8 done). `build/ore-no-dungeon_en.iso` is the full English disc.
- **Next (phase 9):** `python -X utf8 tools/release.py --version 1.0` until it exits 0. Publishing is the user's call.
- **Build:** `tools/build.py` = `insert.link` (engine patch, strings, PARAM.SFO) + `gfx.encode` + `pmf.swap`, signed, read
  back. BOOT.BIN on the disc stays the original; the game runs EBOOT.BIN. `tests/test_build.py` checks the write ranges
  and that every pointer reaches its English. Signing is random, so two builds differ; `build/boot_en.elf` doesn't.
- **Movies:** the English streams are not in git (game footage). Rebuild: `tools/pmf.py extract`, then `tools/movie.py`
  (about 5 minutes). A caption edit needs `tools/movie.py ID..`; 8e and 8f replay the opening's lines. Quantiser 17 keeps
  the patch's own data at 15.7 MB, under the audit's 16.
- **Translation:** 2,628 entries, lint clean; glossary in `glossary.md`, voices in `docs/style-reference.md`, plot in
  `docs/synopsis.md`. Codex reviewed all 17 batches and 8 story chapters; findings are fixed or waived (`docs/polish.md`).
  Edit through a TSV: `tools/wrap.py IN OUT`, then `tools/batches.py fix OUT --since none`. A script edit re-opens its
  story chapter: `batches.py chapters`, `qa_gate.py init`, review, `qa_gate.py verdict`; gate `tools/translated.py`.
- **Marker gate:** `python -X utf8 tools/marker.py check`; build, tour and byte limits in [marker.md](re/marker.md). An
  engine edit makes the marker disc stale.
- **QA:** `tools/tour.py` shows every scene, menu, movie and message on both discs (43 cases); `tour.py check` is the gate:
  2,429 of 2,464 strings shown, 35 waived with reasons (`docs/text_unshown.tsv`), 237 sheets passed by codex. The stress
  state (six-W name, 999,999,999 gold, level 99, longest item names everywhere) goes through every menu, and saves and
  loads (`work/saves/stress_full`). A save from the Japanese disc loads too.
- **Debug tool:** `tools/debug/warp.py` (rows in `tools/debug/scenes.tsv`, notes in `docs/re/scenes.md`).
- **Not tested:** a real PSP; ad hoc play with a second PSP; the DROP tab (never seen, see `docs/text_unshown.tsv`); a
  playthrough from start to end.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`) is
  unverified, because testing it takes over the screen. The window opens and runs the game; press Space (Start) on the
  title once.
