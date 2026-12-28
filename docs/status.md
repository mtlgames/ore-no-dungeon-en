# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translation batches pending (phases 0-5 done).
- **Marker gate:** `python -X utf8 tools/marker.py check` verified the signed `build/marker.iso`, 2,969
  placements across 41 layouts and 31 current shots. PPSSPP cold boot passed (1,206 frames, 8.3 seconds).
  The marker disc is a diagnostic build. See [marker.md](re/marker.md) for build and tour commands,
  input controls, byte limits, reclassified rows and coverage gaps. No release or translation yet.
- **Extraction:** `tools/extract.py` produced 2,628 entries in 37 groups in `script/` from the verified disc.
  `tests/test_extract.py` passes byte-exact round trips, reference and coverage checks. See `docs/re/text.md`
  for file offsets, field sizes and parser tokens. 2,466 rows are in scope. 98 are marked unused.
- **Identity build:** `python -X utf8 tools/build.py` checks the dump, reads all 13 files into memory and repacks
  them with the local `tools/iso9660.py`. The ISO at `build/ore-no-dungeon_en.iso` is still Japanese.
  `tests/test_identity.py` compares every byte and checks that a test edit reaches sector 27 in a temporary ISO.
  Cold boot passed on 2026-12-28 (title screen at frame 1206 in `work/qa/identity/final.png`).
- **Debug tool:** `tools/debug/warp.py` (rows in `tools/debug/scenes.tsv`, notes in `docs/re/scenes.md`): scenes,
  menus and all 6 movies from a cold boot; `view` shows any string in the dialogue box. Not yet covered: a save editor
  (phase 8 stress saves), dungeon popups (level up, trap, status tags), scene24 unidentified.
  Scene18 is savedata. `tools/debug/measure.py` covers the width tour, including filled HUD slots and
  the PSP low-space warning. Marker viewer addresses are in `work/qa/marker/index.json`.
- **Done:** recon in `docs/re/` (text engine, data.pck and texture format, graphics-text survey). `tools/pckimg.py`
  dumps every data.pck image to `work/gfx/pck/` (`work/` is rebuilt from the ISO; unpack with `iso9660.py x`).
  No earlier patch found (web search 2026-12-28).
- **Next:** Set up batches, briefs and glossary. Use `tools/windows.py` with `docs/boxes.tsv` for actual
  layouts and `tools/marker.py` for literal and command encoding. The English font advances six pixels.
  Enforce the 255-byte tutorial limit, the shared dialogue arena, all fixed field sizes and expanded variables.
  Translate the script and graphics, run independent Codex reviews and the story gate.
- **Big items later:** 5 movies with Japanese burned into the video (graphics.md), 32-byte fixed name slots,
  and coverage of all message contexts in the translated game. No PSP hardware test.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`) is
  unverified, because testing it takes over the screen. The window opens and runs the game; press Space (Start) on the
  title once.
