# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator (phases 0-7 done). `build/ore-no-dungeon_en.iso` is the full English disc.
- **Next (phase 8):** English tour of every scene, menu, movie and message beside the Japanese one, codex visual QA,
  stress saves, text coverage; then phase 9 (`tools/release.py`).
- **Build:** `tools/build.py` = `insert.link` (engine patch, strings, PARAM.SFO) + `gfx.encode` + `pmf.swap`, signed, read
  back. BOOT.BIN on the disc stays the original; the game runs EBOOT.BIN. `tests/test_build.py` checks the write ranges
  and that every pointer reaches its English.
- **Movies:** the English streams are not in git (game footage). Rebuild: `tools/pmf.py extract`, then `tools/movie.py`
  (about 3 minutes). A caption edit needs `tools/movie.py ID..`; 8e and 8f replay the opening's lines.
- **Translation:** 2,628 entries, lint clean; glossary in `glossary.md`, voices in `docs/style-reference.md`, plot in
  `docs/synopsis.md`. Codex reviewed all 17 batches and 8 story chapters; findings are fixed or waived (`docs/polish.md`).
  The harness's phase 6 review is answered: equipment help is unabbreviated and bracketed, movie 93's captions are
  shorter, and `tools/translated.py` fails when a reviewed chapter no longer matches the script.
  Edit through a TSV: `tools/wrap.py IN OUT`, then `tools/batches.py fix OUT --since none`. A script edit re-opens its
  story chapter: `batches.py chapters`, `qa_gate.py init`, review, `qa_gate.py verdict`; gate `tools/translated.py`.
- **Marker gate:** `python -X utf8 tools/marker.py check`; build, tour and byte limits in [marker.md](re/marker.md).
- **Debug tool:** `tools/debug/warp.py` (rows in `tools/debug/scenes.tsv`, notes in `docs/re/scenes.md`): scenes,
  menus and all 6 movies from a cold boot; `view` shows any string in the dialogue box. Not yet covered: a save editor
  (phase 8 stress saves), dungeon popups (level up, trap, status tags), scene24 unidentified.
- **Check in phase 8:** the meaning of the status tags (inferred; the one marked "F" is unknown), the movies' look and
  sync in the emulator, all message contexts, 32-byte name slots. No PSP hardware test.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`) is
  unverified, because testing it takes over the screen. The window opens and runs the game; press Space (Start) on the
  title once.
