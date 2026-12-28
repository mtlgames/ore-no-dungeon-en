# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started (phases 0-2 done). No build yet.
- **Debug tool:** `tools/debug/warp.py` (rows in `tools/debug/scenes.tsv`, notes in `docs/re/scenes.md`): scenes,
  menus and all 6 movies from a cold boot; `view` shows any string in the dialogue box. Not yet covered: a save editor
  (none needed yet; phase 8 stress saves), other text boxes in the viewer (item descriptions etc., needed for phase 5
  widths), dungeon popups (level up, trap, status tags), loading-screen speech, scene18/scene24 unidentified.
- **Done:** recon in `docs/re/` (text engine, data.pck and texture format, graphics-text survey). `tools/pckimg.py`
  dumps every data.pck image to `work/gfx/pck/` (`work/` is rebuilt from the ISO; unpack with `iso9660.py x`).
  No earlier patch found (web search 2026-12-28).
- **Next:** phase 3: unpack and repack the disc with no edits, byte-identical, as a test (`tests/test_identity.py`,
  `tools/build.py`). Confirm the draw routine (0x2d25c) with a breakpoint in phase 5.
- **Big items later:** single-byte VWF text patch (text.md); 5 story movies with Japanese burned into the video
  (graphics.md), need video re-encode; 64-byte fixed name slots.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`) is
  unverified, because testing it takes over the screen. The window opens and runs the game; press Space (Start) on the
  title once.
