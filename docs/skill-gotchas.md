# Skill gotchas

One line each: the skill file it belongs in, then the fact.

- `references/pipeline.md` Release. Random PSP signing invalidates the ISO hash on every rebuild. Reuse the toured signed EBOOT only after comparing its decrypted ELF to a fresh link and comparing the entire rebuilt ISO byte for byte.
- `scripts/qa_gate.py` scope uses the sheet ID before the first slash as the log directory. For flat numbered sheets, export a directory per sheet with the union of the contributing case logs.
- `scripts/review_agent.py` PowerShell. Join multiple Get-Content -Raw results before adding them to a prompt array, or the reviewer gets the literal System.Object[] instead of the glossary.

- `SKILL.md` Step 0.3 (GUI keyboard check): an unattended run can't do it. `orca computer press-key` refuses unless PPSSPP is in front, and bringing it forward takes the user's keyboard; `emu.py --selfcheck` proves headless input only.
- `scripts/psp.py` main() (bug, not fixed in the skill): `t_start` is set before `Run()`, which blocks in `emu_slot()`, so queue time counts against `--timeout`: a smoke that queued 9 minutes exited 124 without running a route step. Fix: set `t_start` after `Run()` returns. Worked around with `--timeout 3600`.
- `references/platform-psp.md`: `SYSDIR/BOOT.BIN` can be the plain ELF (here, sections and relocations included), so look there before decrypting EBOOT.BIN.
- `references/emulator-qa.md` §Debug tool (PSP): a warp that forces the title scene out skips its audio shutdown and a movie started afterwards ends at once; reach movies through the title's own New Game with the movie id patched.
- `references/platform-psp.md`: REA has no MIPS provider on Windows (Ghidra lane is PE only); capstone plus lui/addiu tracking over the PRX (base 0) is enough (`tools/mips.py` in ore-no-dungeon-en).
- `references/platform-psp.md`: PRX relocations can group several HI16 sites before a shared LO16 (three at BOOT.BIN string 0x8fe34). Pair every pending high half with the signed low half, including across branches.
- `references/pipeline.md` §Width gate. A heading clipped despite a complete draw object. Shortening unrelated list entries restored it. Check the shared per-frame sprite allocation (384 glyphs at 0x2d610 here).
- `references/platform-psp.md` A shared string can pass slot and width checks but overflow a later strcpy. The shop copies 090134 to +0x5f0, immediately before a pointer at +0x600.
- `references/pipeline.md` §Marker. A runtime substitution byte can be absent from the extracted script. The game registers ASCII f even though no source string uses it.
