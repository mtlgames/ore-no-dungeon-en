# Signed marker disc and measured text boxes

From the repo root with Python 3.12, pyeboot 0.3.0, keystone-engine, Pillow and the headless emulator installed,
run each command separately and require exit 0. Keep the ISO closed during the build. The tour takes shared
emulator slots and may queue. Run it in the background.

```
python -X utf8 tools/marker.py build
python -X utf8 tools/skill.py emu.py build/marker.iso --out work/qa/marker/smoke --route tools/routes/boot.txt --smoke --timeout 3600
python -X utf8 tools/debug/measure.py
python -X utf8 tools/marker.py check
```

The identity command stays independent. The marker build reads the verified disc, patches a copy of the ELF
in memory, signs it, checks its decrypted bytes and replaces only EBOOT.BIN and PARAM.SFO. The original
BOOT.BIN stays untouched. No debug code is installed in the game. The PRX has two PT_LOAD headers. Extend
the second with zero fill, bitmap data at 0x140f40 and strings starting at 0x150f40. Shift the section table
and the trailing file offsets, leaving relocation sites in place. Repoint both word and split references.
`work/qa/marker/index.json` maps file IDs to **new virtual addresses** for the warp viewer.

## Reading the gate

- [boxes.tsv](../boxes.tsv) records the line width, screenshot, line count and geometry for each layout.
  `stored` and `none` count six-pixel cells. `px` uses the project fit check in `tools/marker.py` before boxes.py.
  For PSP utility text reserve 12px per ASCII character. A raw Japanese line can exceed a new English budget
  where the engine changed pitch, where two menu buttons have different spaces or where a shared message has
  both a wide and a narrow window. Use the narrower English limit.
- `tools/windows.py` maps script IDs to layouts. For item names enforce both shop and equipped widths.
  0B0D64 appears in both the town plaque and the dungeon menu. The 2,969 placements cover 2,463 text rows
  plus these shared uses. Three more rows have OS metadata checks. The marker sets the disc and savedata
  title to Ore no Dungeon and preserves the savedata description's %s. The short save label is visible in
  saving.png. The XMB and the long metadata fields are outside the in-game tour.
- The check links a fresh ELF and compares the decrypted marker disc, verifies the complete source ID set,
  exports the marker text to work/qa/marker/text.tsv, runs boxes.py, rejects stale shots and compares the
  two alphabet shots, the 68-cell two-line page, substitutions and storage heading against actual bitmap pixels.
  The other measurements come from reading the cold-boot shots. Rebuilding invalidates prior shots.
- The screenshots prove examples of layouts. They cannot prove that every string was visited, that all
  combinations of variables fit or that every runtime string was extracted. Phase 8 still needs full
  coverage, visual review, populated stress saves and the graphics and movie tour. Tested in PPSSPP only.

## What the tour exercises

`tools/debug/measure.py` also accepts individual route names. `glyphs` temporarily uses a quest buffer
for the elder greeting. It sends all printable ASCII, consecutive spaces, a full page, an odd-length
player name and monster/item variables, then a real riddle through the message renderer. `equip` fills
the live stock and equipment fields. `shop`, `elder_house` and `quest` shorten the introductory pages to
their IDs for deterministic advance timing. The shop route moves to the right column and the No button.
The tutorial includes a nine-line stress page. `warning` forces the low-space path in RAM only.

## Engine notes for insertion

- English literals go through `latin.encode`. Reserve bytes 0x10–0x1e for literal spellings of command
  characters, including f. Keep the original unescaped control bytes. `marker.encode` takes braced
  controls. Use ordinary ASCII and actual LF for firmware strings. The 913 PGF glyphs stay
  for the keyboard and names, except 24 unused kanji that became lowercase letters ([text.md](text.md), Name
  entry). Preserve the five-glyph rows, kana comparisons and two-byte names, so saves stay compatible.
- The variable table built by 0x5b8b8 contains p, y, i, m, s, d, f, a and g. 0x2d0cc and 0x2d25c
  recursively measure and draw substitutions. The new fallback indexes the extra 128 atlas slots by
  single byte. Advance is 6px for English and 12px plus original spacing for two-byte characters.
  The entry at 0x2d610 allocates 1,024 sprite records through 0x3e554. The original limit of 384
  dropped later glyphs in 0x3e770 when storage drew several overlapping item lists.
- 0x37e60 handles n, LF, e, ? and q...|...q. It has a 1,024-byte arena and 32 line pointers for the
  entire concatenated sequence. English choices have four cells of cursor space between columns.
  Preserve question/choice placement, original page counts, and the original printf conversions.
  The tutorial copies a whole entry into 256 bytes at 0x2b090. Limit to 255 encoded bytes. Fixed
  records include the NUL in capacity. The shop upgrade has a second, 16-byte buffer at 0x4255c.
  Preserve single ASCII numerals and the minus sign in the digit table used at 0x61a4.
- Most markers end in X so clipping is visible. Tiny fields use ID suffixes or functional labels.
  Multi-page conversations use shorter samples to leave arena space. Markers stand in for variables
  except in the substitution probes. For translation, measure actual expansions in context and test
  whole sequences. Keep the empty padding after the terminator in 0ABD74 out of the visible text.

## Reclassified records

The 98 unused rows remain in the byte-exact extraction. The developer font, message and network
screens account for 30. Two text labels are set up at 0xbbe4 but the title draws the menu as a texture
even on the marker build. Three reserved message entries are a repeated LOSＴ placeholder and two
spares. Both references to the 63 plate records (0x5a94 and 0x3bc74) read layout bytes starting at
+0x25. The in-game names are in the item table. Revisit these classifications if later coverage finds
another reader. Graphics text stays in [the graphics survey](graphics.md).
