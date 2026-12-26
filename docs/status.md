# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started (phase 0 setup done 2026-12-27). No build yet.
- **Done:** repo wired (pre-commit hook, `rom.sha1`, `tools/check.py`, `tools/routes/boot.txt`), emulators fetched, headless
  boot and input proven on the original, guard hook active in Claude Code. First look at the disc: `docs/re/README.md`.
- **Next:** phase 1. Search for earlier patches, trace the text reader
  (suspected inline `n`/`e` control codes), decode `data.pck`, survey graphics text into `docs/re/graphics.md`.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`) is
  unverified, because testing it takes over the screen. The window opens and runs the game; press Space (Start) on the title once.
