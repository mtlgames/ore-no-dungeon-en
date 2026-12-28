# Ore no Dungeon - English translation v{VERSION}

Unofficial English fan translation of Ore no Dungeon (己のダンジョン, PSP, ULJM-05167, Climax Entertainment / Sega, 2008).
This zip holds a patch only. You need your own dump of the Japanese disc.

## Applying the patch

Your ISO must be:

    {BASE}

- Windows: open `Ore_no_Dungeon_EN_v{VERSION}.xdelta` and your ISO in Delta Patcher.
- Any system: `xdelta3 -d -s "Ore no Dungeon.iso" Ore_no_Dungeon_EN_v{VERSION}.xdelta "Ore no Dungeon (English).iso"`

The patched ISO is:

    {PATCHED}

If the patcher reports a wrong checksum, your ISO is a different dump (or a CSO: decompress it to ISO first).

## Playing

- Tested in PPSSPP. Not tested on a real PSP; there it needs custom firmware, like any patched ISO.
- Start the game from a cold boot, not from a savestate made with the Japanese version: a savestate brings the Japanese
  text back. Normal saves from the Japanese version load; their old title stays until you save again.

## What is translated

| Part | Status |
|---|---|
| Story, dialogue, quests, lessons | English |
| Menus, items, monsters, system messages | English |
| Movies | English captions in place of the Japanese ones |
| Text drawn as graphics | English, except the title logo, which stays Japanese |
| Name entry | Letters, digits and the original kana pages |

## Known issues

- Names you type are drawn in the game's wide letters.
- The ad hoc (two-player) menus are translated, but playing with a second PSP is untested.

Found a bug? https://github.com/mtlgames/ore-no-dungeon-en/issues

## Credits

Translation and hacking: minhnhattonthat, made with extensive AI assistance (Claude by Anthropic, review by Codex).
Movie captions use Liberation Sans (SIL Open Font License).
Ore no Dungeon is (c) 2008 Climax Inc., published by Sega. This project is not affiliated with them. Please do not share
pre-patched ISOs.
