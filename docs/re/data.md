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
