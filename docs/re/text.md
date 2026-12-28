# Text engine and strings (BOOT.BIN; file offset = vaddr + 0x80)

## Encoding and draw (verified by disassembly; not yet by a breakpoint)
- Shift-JIS, NUL-terminated. Draw routine at vaddr 0x2d25c (30 callers), line count 0x2d19c, widest line in bytes
  0x2d1ec, string width 0x2d0cc.
- Newline is byte `0x0a` **or ASCII `n`** (all three routines). `e` ends a dialogue message (guess, from the data; not
  handled in the draw routine).
- A byte < 0x80 or 0xa0-0xdf is first looked up in a substitution list (pointer at vaddr 0xb760c, 0x20-byte entries,
  code at +0x1c) whose string is drawn recursively; otherwise the draw reads **two bytes** as one SJIS code. So ASCII
  does not draw as ASCII: English needs an engine patch.
- Advance is fixed: x += char width (global) + window spacing (struct +0x14). No per-glyph width.

## Font
- The game's own PGF font in `data.pck` at 0x1b0d800, drawn through libfont (`sceLibFont`).
- Glyphs are pre-rendered at load (vaddr 0x2d500) into an atlas from the SJIS character list at vaddr 0x8f1f0
  (pointer at 0xb75e8, 913 characters), with a SJIS-code -> glyph-index table (pointer at 0xb7614).
- Plan (guess, phase 5): patch draw and the width routines to read ASCII as one byte and advance by glyph width,
  add ASCII to the list, and replace `n`/`e` handling with non-letter codes.

## Extracted script (verified against the original ISO by tests/test_extract.py)

Run `python -X utf8 tools/extract.py --out work/fresh-script` to compare a fresh dump. The default destination
is `script/`. The command refuses to overwrite any group. `--lang` selects the blank translation field (default `en`).
IDs are hexadecimal **file offsets**. Subtract 0x80 for the virtual addresses used by the BOOT.BIN viewer.
The one exception is `SFO_000158`, the UTF-8 TITLE in PSP_GAME/PARAM.SFO (128 bytes including NUL).

- 728 strings in .rodata (28,391 payload bytes). See `POOLS` for the exact half-open ranges. The early pools
  at 0x8e398–0x942af include save messages, menus, counters and developer screens. The contiguous pool
  [0xab858, 0xb26c0) includes dialogue, tutorials, the name keyboard, UI fragments and control-only strings.
- `ptr` contains every relocation site in file offsets. A single hex string denotes a 32-bit little-endian
  address (828 references). A two-element array denotes a LUI/ADDIU pair with a signed low half (76 pairs).
  Preserve shared low halves when repointing. For example, 08FE34 has three high halves and one low half.
  No relocation points into a payload. Each fixed table has references to its base only.
- 1,899 inline fields in .data (41,390 payload bytes). `record` is the start of the containing record,
  `index` its zero-based position. Keep both item names. The second has explicit line breaks in 197 cases.
  The two spellings for item 373 (0xd3960) differ by an ASCII space vs a line break.

| Table base | Records | Stride (bytes) | Offset from record start and field capacity including NUL |
|---|---:|---:|---|
| 0xbc6f0 | 61 | 356 | +4 title 32, +36 objective 64, +100 request 256 |
| 0xc1bc8 | 506 | 196 | +4 name 32, +36 menu label 32, +68 description 128 |
| 0xd9f30 | 63 | 64 | +4 plate name 32 |
| 0xdebe0 | 67 | 36 | +4 monster name 32 |
| 0xdf550 | 60 | 172 | +4 tablet riddle 128 |
| 0xe28a8 | 8 | 48 | +4 dungeon name 32 |

`max` is the in-place byte budget excluding NUL, including verified zero padding. `box` is provisional until
the marker tour. Keep every ID even when strings repeat. For batch translation use `status=todo` (2,564 entries).
Handle `layout` (32 rows of five selectable glyphs) with the name input code. Keep `control` (3 strings of parser
commands) and `data` (29 placeholders, comparison strings, kana conversions, save identifier and logs) intact.
The save/load routines all pass 吉ダン to 0x4cd34, so treat it as an identifier pending in-game verification.

### Codec

The extractor builds two `tbl.Table` instances from the 913 SJIS glyphs at file 0x8f270. The identical UTF-16LE
sequence at 0xb6f40 is the parallel font map. The font tests also use 憂鬱■符号. The `plain` codec keeps ASCII
and printf placeholders literal. Both codecs expose a real line feed as `{lf}`. The `game` codec also marks
ASCII n, e, p, q, d, m, i, s, a, g, h and y with braces, `?` as `{ask}` and `|` as `{sep}`. Preserve these pending
the parser trace. Only NUL ends a stored string. 0xafc98 includes `{e}{lf}` and 0xbcf6c lacks a final `{e}`.
All source characters decode without hex escapes. Unknown bytes would round-trip as `[XX]`.

### Coverage and limitations

The test reads the verified ISO, compares the committed Japanese and references to a fresh extraction, and
re-encodes every slot including NUL and padding. It independently scans [0x8ded0, 0xe5cf0) at every byte for
consecutive atlas glyphs and kana, including inside binary records. All hits fall in the script or SJIS atlas.
The seven remaining isolated NUL-terminated glyph matches are four relocated addresses, two 0x4890 file sizes
and the middle of a float table. See [data.md](data.md) for the separate data.pck sweep. Graphics and movie frames
are tracked in [graphics.md](graphics.md). The scan cannot prove that all entries display, or detect every
runtime-assembled string. Check both in the marker build.

## Patching the executable (verified in setup)
- BOOT.BIN is the plain ELF of EBOOT.BIN; patch BOOT.BIN, re-sign with `pyeboot`, write to EBOOT.BIN.

## Free space
- Fixed slots have only their zero padding. For longer pointer-referenced strings and new code, extend the ELF (a new
  segment or the `.bss` segment with file bytes): see platform-psp.md "Growing it" (guess, unproven here).
