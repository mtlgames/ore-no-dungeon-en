# Skill gotchas

One line each: the skill file it belongs in, then the fact.

- `SKILL.md` Step 0.3 (GUI keyboard check): an unattended run can't do it. `orca computer press-key` refuses unless PPSSPP is in front, and bringing it forward takes the user's keyboard; `emu.py --selfcheck` proves headless input only.
- `references/platform-psp.md`: `SYSDIR/BOOT.BIN` can be the plain ELF (here, sections and relocations included), so look there before decrypting EBOOT.BIN.
