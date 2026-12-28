# Ore no Dungeon - English translation v{VERSION}

Unofficial English fan translation of Ore no Dungeon (己のダンジョン, PSP, ULJM-05167, Climax Entertainment / Sega).
This zip holds a patch only. You need your own dump of the Japanese disc.

## Applying the patch

Check your Japanese Ore no Dungeon ISO (disc version 1.01) against these values before patching.
[Search Redump by CRC32](http://redump.org/discs/quicksearch/9c704bf6/).

    {BASE}
    MD5 6d784df7c4c7f8a5db723d0e1ce7105f

- Windows: open `Ore_no_Dungeon_EN_v{VERSION}.xdelta` and your ISO in Delta Patcher.
- Any system: `xdelta3 -d -B 144736256 -s "Ore no Dungeon.iso" Ore_no_Dungeon_EN_v{VERSION}.xdelta "Ore no Dungeon (English).iso"`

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
| Name entry | Capital and lowercase letters and digits first; L switches to the kana |
| Audio | Original audio throughout. No separate song lyrics or staff roll were found in the survey. |

## Known issues

- Names you type are drawn in the game's wide letters.
- The ad hoc (two-player) menus are translated, but playing with a second PSP is untested.

Found a bug? https://github.com/mtlgames/ore-no-dungeon-en/issues

## Credits

Translation and hacking: minhnhattonthat, made with extensive AI assistance (Claude by Anthropic, review by Codex).
Movie captions and menus use Liberation Sans. Banners use Lilita One. Both fonts use the SIL Open Font License.
Ore no Dungeon belongs to Climax Inc. and Sega. This project is unaffiliated. Please do not share
pre-patched ISOs.
