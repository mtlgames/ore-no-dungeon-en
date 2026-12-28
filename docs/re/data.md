# data.pck (100,155,392 bytes)

No file-name index inside; entries are at 0x800-sector boundaries. Where the game keeps its offset table is not yet
known (not needed while every replaced asset keeps its size).

| Range / kind | Content |
|---|---|
| 0x0 - 0xc800 | game data tables (61-entry directory of 32-byte records, then tables) |
| `OMG.00.1PSP` x150 | GMO models; textures are embedded BMP files |
| `TIM2` x54 | effect and model textures |
| 0x1b0d800 | PGF font |
| `PSMF` x6 (0x1c34800, 0x2561000, 0x2e7a000, 0x30f3800, 0x3c85800, 0x4952000) | movies (H.264 + private stream 0xBD audio) |
| 0x5548800 | 80-entry sound bank (guess: ADPCM-like nibbles) |
| `RIFF` x143 | ATRAC3+ audio |
| 0x5bf0000 - end | 2D textures (below) |

## 2D texture format (verified: decodes to readable art)
16-byte header: u8 GE format (5 = T8), u8 CLUT format (3 = 8888), u16 width, u16 height, u16 CLUT bytes, u32 data
bytes, u32 0. Then swizzled indices (16-byte x 8-row tiles), then the palette. 112 textures, dumped by
`tools/pckimg.py` to `work/gfx/pck/` (also writes the BMP and TIM2 images).

## Script coverage (phase 4)

In the first 0xc800 bytes, all matches for the game's SJIS glyphs occur in two eight-byte spans at 0x8ab8
and 0x8ac4 repeated every 264 bytes through 0xc067 (`test_pck_table_fragments`). They include incomplete
multibyte characters and fragments of source syntax such as a brace followed by an item number, a comma
and an opening quote. These look like uninitialised padding. Leave them intact. A full-file search for
NUL-terminated item, plate and monster names of at least four bytes found only 壊せる壁 at 0x9a30, in one
of those spans.

A separate sweep for four consecutive kana found 1,677 runs. Two are in those initial tables, 1,368 in the
model region, 43 between the font and the 2D textures, and 264 in the texture region. Samples include model
texture paths beginning with a drive letter and repeating pixel bytes. No additional script pool identified.
Check the graphics survey and marker tour for text rendered as images.
