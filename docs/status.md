# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started (phases 0-1 done). No build yet.
- **Done:** recon in `docs/re/` (text engine, data.pck and texture format, graphics-text survey). `tools/pckimg.py`
  dumps every data.pck image to `work/gfx/pck/` (`work/` is rebuilt from the ISO; unpack with `iso9660.py x`).
  No earlier patch found (web search 2026-12-28).
- **Next:** phase 2: find the scene/state variables in BOOT.BIN and write warps (`tools/debug/scenes.tsv`,
  `scene_states.py`), including a string viewer; confirm the draw routine (0x2d25c) with a breakpoint while there.
- **Big items later:** single-byte VWF text patch (text.md); 5 story movies with Japanese burned into the video
  (graphics.md), need video re-encode; 64-byte fixed name slots.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`) is
  unverified, because testing it takes over the screen. The window opens and runs the game; press Space (Start) on the
  title once.
