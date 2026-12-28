# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| (this file, below) | first look at the disc during setup | mostly verified by reading the files |
| [text.md](text.md) | text encoding, draw routine, font, string locations, free space | verified by disassembly and signed marker tour |
| [marker.md](marker.md) | width gate, control bytes, memory limits and test routes | measured in PPSSPP |
| [data.md](data.md) | data.pck layout and 2D texture format | verified except sound bank |
| [scenes.md](scenes.md) | scene manager, movies, dialogue pointers, debug tool | verified by warps |
| [graphics.md](graphics.md) | every Japanese element drawn as graphics or video | static sweep, no on-screen tour yet |

## First look (setup, 2026-12-27; phase 1 starts here)

- **Disc** (read from the ISO): ULJM-05167, version 1.01, PARAM.SFO title 己のダンジョン, firmware 2.71. Files: `SYSDIR/BOOT.BIN`,
  `SYSDIR/EBOOT.BIN`, `USRDIR/data.pck` (100,155,392 bytes), `libfont.prx`, `libmt19937.prx`, `psmf.prx`, `ICON0.PNG`,
  `PIC1.PNG` (title logo; furigana おれ, so the reading "Ore no Dungeon" is the game's own; tagline "Desire and adventurous spirit.").
- **BOOT.BIN is a plain ELF** (verified: `tests/test_iso_layout.py`), 62 sections, relocations kept (`.rel.text`, `.rel.rodata`,
  `.rel.data`), no symbol table seen. EBOOT.BIN is `~PSP` encrypted and decrypts to exactly BOOT.BIN (verified:
  `pyeboot.decrypt`, all 1,124,629 bytes equal), so BOOT.BIN is the base to patch and re-sign. A PSP boots EBOOT.BIN, not BOOT.BIN.
  `.rodata` 0x8ded0 (0x2604c bytes), `.data` 0xb3f20 (0x319da bytes), file offset = vaddr + 0x80.
- **Text is Shift-JIS in BOOT.BIN** (verified by decoding): about 2,170 runs, roughly 0xac000-0xe2000: dialogue, help pages, quests,
  item, enemy and trap names.
- **Control codes** (guess, from the strings): inside dialogue a bare ASCII `n` looks like a line break and `e` the end of the
  message (`...という事は、nまだ、...という事かe`), while item names use a real `\n` byte. If so, English letters n and e collide with
  the codes: the text reader needs an engine patch or a different code byte. Trace the reader first.
- **data.pck** starts with a table of 32-bit words (first words 61, 32); format unknown. Marker counts, unverified as real
  files: `OMG.00` 150, `RIFF` 143, `PSMF` 7. No `MIG.00` (GIM) found uncompressed.
- **Boot flow** (seen, headless original, `work/qa/boot0`): Sega and Climax logos, title by frame 1080, start opens
  はじめから / つづきから under the logo, circle on はじめから starts the narrated intro (white text under the picture band, typed
  out, two lines; the picture band also shows an English "TREASURE HUNTER" banner). Circle confirms.
- **libfont.prx is on the disc**, so text may be drawn with a system font (guess).
