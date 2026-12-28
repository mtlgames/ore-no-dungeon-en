# Ore no Dungeon (己のダンジョン, PSP, ULJM-05167) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Clone setup: `git config core.hooksPath tools/hooks`
- Build:    `python -X utf8 tools/build.py`  -> `build/ore-no-dungeon_en.iso` (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Markers: `python -X utf8 tools/marker.py build`, smoke and tour per `docs/re/marker.md`, then `python -X utf8 tools/marker.py check`
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/ore-no-dungeon_en.iso --out work/qa/smoke --route tools/routes/boot.txt --smoke --timeout 3600`- Debug:    `python -X utf8 tools/debug/warp.py regen` (every scene/menu/movie in `tools/debug/scenes.tsv`, states + shots); `... go NAME`, `... view ADDR,ADDR` (strings in the dialogue box); `--iso build/...`
- Tour:     `python -X utf8 tools/tour.py run --lang en --jobs 4` (only cases whose program, textures or movie changed; after editing a case, `run CASE --lang en|jp --force`), then `sheets`, `qa_gate.py init`/`todo`, `vqa.py`, `tour.py check`
- Release:  `python -X utf8 tools/release.py --version X.Y` (patch + verify; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original: `rom/Ore no Dungeon.iso` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Unpacked disc: `work/disc/` (`iso9660.py x`).
- Emulator: headless PPSSPP QA fork `qa-4`, one install per machine in `%LOCALAPPDATA%/translate-retro-game/ppsspp-headless/` (`fetch_emu.py ppsspp-headless`); windowed PPSSPP v2.0.2 in `tools/ppsspp/` (URL in its `SOURCE.txt`). `tools/xdelta3/` v3.1.0. No Lua on PSP: debug tools are Python over `psp.py`'s WebSocket.
- Text: `script/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`. Savestates: `work/states/`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: use the plugin's agent types (translator, reviewer, visual-qa, playtester, graphics) as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Emulator slots are shared with other projects on this machine: run emulator jobs in the background, never raise `EMU_SLOTS`, stop only your own PIDs. Pass `--timeout 3600` to `emu.py`: the PSP driver counts the wait for a slot, so a long queue otherwise exits 124 like a hang.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
