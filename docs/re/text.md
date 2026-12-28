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

## Where strings live
- About 2,400 Japanese strings (~34k characters), file 0xab000-0xe2000 (`.data`), plus the glyph list in `.rodata`.
- About 660 are referenced by relocations (`R_MIPS_32` 784 refs, `hi16/lo16` 44): these can be repointed.
- The rest sit inline in fixed-stride records (e.g. 64-byte item/skill name and description slots from 0xc8000):
  an English string must fit its slot unless the record stride or its readers are patched.
- `data.pck` holds no live Japanese text: the kana runs there are model texture paths and uninitialised struct padding.

## Patching the executable (verified in setup)
- BOOT.BIN is the plain ELF of EBOOT.BIN; patch BOOT.BIN, re-sign with `pyeboot`, write to EBOOT.BIN.

## Free space
- Fixed slots have only their zero padding. For longer pointer-referenced strings and new code, extend the ELF (a new
  segment or the `.bss` segment with file bytes): see platform-psp.md "Growing it" (guess, unproven here).
