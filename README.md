# Ore no Dungeon English translation

Unofficial English fan translation of **Ore no Dungeon** (己のダンジョン, PSP, developed by Climax Entertainment, published by Sega, 2008): the source text and tools
that build the patch.

The patch goes on the [releases page](../../releases) once it is published. This repository holds no game data you can
play; you need your own dump of the Japanese game. Tested in PPSSPP, not yet on a real PSP. Start from a cold boot, not
from a savestate of the Japanese version; normal saves from it load.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue, quests, lessons | English |
| Menus, items, monsters, system messages | English |
| Movies | English captions in place of the Japanese ones |
| Graphics with text | English, except the title logo, which stays Japanese |
| Name entry | Letters and digits, beside the original kana pages |

Current progress: [docs/status.md](docs/status.md).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite. |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ISO

Needs Python 3.12+, ffmpeg with libx264, and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/ore-no-dungeon-en
cd ore-no-dungeon-en
git config core.hooksPath tools/hooks
# copy your dump to: rom/Ore no Dungeon.iso
#   (144,736,256 bytes, SHA-1 548edf172e886f6e91c472fe215c25cd3911d394; the build refuses any other dump, see rom.sha1)
pip install pyeboot numpy pillow opencv-python pytest
python -X utf8 tools/iso9660.py x "rom/Ore no Dungeon.iso" work/disc
python -X utf8 tools/pmf.py extract
python -X utf8 tools/movie.py                          # captions into the movies, a few minutes
python -X utf8 tools/build.py                          # -> build/ore-no-dungeon_en.iso
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` belongs to its rights holders and is included only so
the translation can be checked against it. Ore no Dungeon is (c) 2008 Climax Inc., published by Sega; this project is not affiliated with them.
Do not share patched ISOs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
