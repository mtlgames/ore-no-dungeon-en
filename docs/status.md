# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release 1.0 built and verified locally on 2026-12-28. Unpublished.
- **After 1.0 (not packaged):** name entry has lowercase letters: page 1 letters and digits, page 2 kana; glyphs draw 4
  rows taller for the tails (`insert.keyboard`, `engine.py` 0x2D44C, [text.md](re/text.md)). `check.py` passes. Tour cases
  name_entry, pause and save_load reran and were looked at; a lowercase name saves, loads and shows in dialogue.
  `build/ore-no-dungeon_en.iso` is this build, so the package, hashes, tour, verdicts and marker disc below are 1.0's.
  Next: full tour with sheets and verdicts, marker build and tour, then `tools/release.py`.
- **Package:** `release/Ore_no_Dungeon_EN_v1.0.zip` (12,997,811 bytes) contains the xdelta patch and README.
  The release command passed, including the PPSSPP smoke test, clean reapplication and patch audit.
  Reapplying the ZIP's own patch also reproduced the English ISO byte for byte. Publishing is the user's call.
  The first verified ZIP had SHA-256 `f25868f45b2940118f51d1fb73c3e905148b9e45603d3b1dbdad2305c823866b`.
  Rerunning the gate updates ZIP timestamps.
- **Disc:** `build/ore-no-dungeon_en.iso` (146,311,168 bytes), CRC32 `7613030F`,
  SHA-1 `3da1fb4670b3e86469bf75588ddad1d7547d0143`. Repeat the release gate with
  `python -X utf8 tools/release.py --version 1.0 --force`. This overwrites the local package.
- **Build:** `tools/build.py` = `insert.link` (engine patch, strings, PARAM.SFO) + `gfx.encode` + `pmf.swap`, signed, read
  back. BOOT.BIN on the disc stays the original; the game runs EBOOT.BIN. `tests/test_build.py` checks the write ranges
  and that every pointer reaches its English. Signing is random, so two builds differ; `build/boot_en.elf` doesn't.
  The release step uses `tools/build.py --check-toured` to rebuild with the reviewed signed executable. It checks
  the decrypted program against a fresh link and compares the entire ISO before running the other gates.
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
- **Release changes:** One tablet riddle and five lesson strings changed after the first candidate. The two linked
  programs differ by 213 bytes, all in those six slots. Both scenes ran again from a cold boot. Codex reviewed all
  ten changed sheets twice. All eight story reviews are current. `qa_gate.py scope` lists zero scenes.
- **Future text edits:** Run `tools/tour.py index` on the reviewed build before editing. It associates each sheet
  with the combined text logs of its cases. For in-place riddle or lesson edits, `tour.py run --lang en --jobs 4`
  checks the recorded case hashes and reruns affected cases. Use `tour.py sheets tablets lessons` to regenerate
  those two groups, then `tour.py index` and review the new verdict queue. For other edits use the full tour.
- **Debug tool:** `tools/debug/warp.py` (rows in `tools/debug/scenes.tsv`, notes in `docs/re/scenes.md`).
- **Playtests:** Opening, town, shop, Elder's Home, dungeon and pause menus. The six dungeon-clear checkpoints
  reached the Judge, the Material Plate rewards and the transition to the English ending. See [bugs.md](bugs.md)
  for the three wording rulings and the limits of the runs. All three findings are closed.
- **Not tested:** a real PSP; ad hoc play with a second PSP; the DROP tab (never seen, see `docs/text_unshown.tsv`); a
  playthrough from start to end.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`) is
  unverified, because testing it takes over the screen. The window opens and runs the game; press Space (Start) on the
  title once.
