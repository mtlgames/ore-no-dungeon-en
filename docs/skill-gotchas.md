# Skill gotchas

One line each: the skill file it belongs in, then the fact.

- `SKILL.md` Step 0.3 (GUI keyboard check): an unattended run can't do it. `orca computer press-key` refuses unless PPSSPP is in front, and bringing it forward takes the user's keyboard; `emu.py --selfcheck` proves headless input only.
- `scripts/psp.py` main() (bug, not fixed in the skill): `t_start` is set before `Run()`, which blocks in `emu_slot()`, so queue time counts against `--timeout`: a smoke that queued 9 minutes exited 124 without running a route step. Fix: set `t_start` after `Run()` returns. Worked around with `--timeout 3600`.
- `references/platform-psp.md`: `SYSDIR/BOOT.BIN` can be the plain ELF (here, sections and relocations included), so look there before decrypting EBOOT.BIN.
- `references/emulator-qa.md` §Debug tool (PSP): a warp that forces the title scene out skips its audio shutdown and a movie started afterwards ends at once; reach movies through the title's own New Game with the movie id patched.
- `references/platform-psp.md`: REA has no MIPS provider on Windows (Ghidra lane is PE only); capstone plus lui/addiu tracking over the PRX (base 0) is enough (`tools/mips.py` in ore-no-dungeon-en).
- `references/platform-psp.md`: PRX relocations can group several HI16 sites before a shared LO16 (three at BOOT.BIN string 0x8fe34). Pair every pending high half with the signed low half, including across branches.
