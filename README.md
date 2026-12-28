# Ore no Dungeon English translation

Unofficial English fan translation of **Ore no Dungeon** (己のダンジョン), developed by Climax Entertainment and
[released by Sega in 2006](https://www.play-asia.com/en/ore-no-dungeon/13/701l0a) for the PSP.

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
| Name entry | Capital and lowercase letters and digits first; the kana are on the second page |
| Audio | Original audio throughout. No separate song lyrics or staff roll were found in the survey. |

Names you enter use wide letters. Ad hoc play with a second PSP is untested.
See [the QA notes](docs/status.md) for coverage and limitations.

## Check your disc

Use the Japanese **Ore no Dungeon** disc, ULJM-05167, version 1.01. You can look up the
[serial number and CRC32](https://renascene.com/psp/list/name/O) or
[search Redump by CRC32](http://redump.org/discs/quicksearch/9c704bf6/).

| Original ISO | Value |
|---|---|
| Size | 144,736,256 bytes |
| CRC32 | `9C704BF6` |
| MD5 | `6d784df7c4c7f8a5db723d0e1ce7105f` |
| SHA-1 | `548edf172e886f6e91c472fe215c25cd3911d394` |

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
pip install pyeboot keystone-engine numpy pillow opencv-python pytest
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
the translation can be checked against it. Ore no Dungeon belongs to Climax Inc. and Sega. This project is unaffiliated.
Do not share patched ISOs.

Translation and hacking by minhnhattonthat with extensive AI assistance from Claude and Codex.
See [font credits and licences](docs/fonts.md). Corrections are very welcome.
