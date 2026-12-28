"""ULJM-05167 single-byte English patch. Addresses are module-relative, before PRX relocation."""
import struct
import tempfile
from pathlib import Path

import keystone
import pyeboot

BASE = 0x140F40
BIAS = 0x80
EBOOT = "/PSP_GAME/SYSDIR/EBOOT.BIN"
ASM = keystone.Ks(keystone.KS_ARCH_MIPS, keystone.KS_MODE_MIPS32 | keystone.KS_MODE_LITTLE_ENDIAN)


def put(data, offset, value):
    struct.pack_into("<I", data, offset, value)


def extend(boot, extra):
    """Back the zero-fill segment with file bytes. The original ELF has only two PT_LOAD headers."""
    start = 0xE5CF0
    blob = bytes(BASE + BIAS - start) + extra
    blob += bytes(-len(blob) % 16)
    out = boot[:start] + blob + boot[start:]
    sections = struct.unpack_from("<I", boot, 32)[0]
    put(out, 32, sections + len(blob))
    for i in range(62):
        pos = sections + 40 * i + 16
        old = struct.unpack_from("<I", boot, pos)[0]
        if old >= start and i != 58:
            put(out, pos + len(blob), old + len(blob))
    for member in (16, 20):
        put(out, 52 + 32 + member, start + len(blob) - 0xE5940)
    return out


def patch(boot):
    def emit(pc, code, end=None):
        lines = [s.strip() for s in code.strip().splitlines()]
        buf = bytes(ASM.asm(".set noreorder\n" + "\n".join(lines), pc)[0])
        assert len(buf) == 4 * sum(not s.endswith(":") for s in lines), hex(pc)
        assert pc + len(buf) <= (end or pc + 4), hex(pc + len(buf))
        boot[pc + BIAS:pc + BIAS + len(buf)] = buf

    def branch(pc, dest, op=0x1000):
        assert -0x8000 <= (dest - pc - 4) // 4 <= 0x7fff
        put(boot, pc + BIAS, op << 16 | ((dest - pc - 4) // 4 & 0xffff))

    # Reserve 128 more atlas entries, leaving every SJIS glyph and the keyboard in place.
    emit(0x2D558, "ori $s5, $zero, 1041")
    # The storage scene draws three overlapping lists. 0x3e554 allocates
    # 84 bytes per queued glyph and stores this count for 0x3e770's bounds check.
    emit(0x2D610, "ori $a1, $zero, 1024")
    emit(0x2D664, "slti $a2, $a0, 913")
    emit(0x2D950, "ori $a0, $zero, 6")
    # For the original 16-byte pitch the PSP swizzle is just a flat 512-byte copy.
    # The extra glyphs use the same layout, relative to the last PGF map entry.
    delta = BASE - (0xB6EC0 + 912 * 2)
    emit(0x2D828, f"""
        slti $a1, $s2, 913
        bnez $a1, original
        move $a2, $zero
        lui $t0, {delta >> 16}
        ori $t0, $t0, {delta & 65535}
        addu $t0, $t0, $s3
        addiu $t1, $s2, -913
        sll $t1, $t1, 9
        b copy
        addu $t3, $t0, $t1
    original:
        move $t3, $s1
    copy:
        addu $t0, $t3, $a2
        lw $t1, 0($t0)
        addu $t2, $a0, $a2
        sw $t1, 0($t2)
        addiu $a2, $a2, 4
        bne $a2, $fp, copy
        nop
    """, 0x2D870)
    branch(0x2D870, 0x2D8E0)
    emit(0x2D874, "nop")
    # The extra glyphs have no libfont records. Keep s3 at the end of the Unicode list.
    branch(0x2D924, 0x2D8C0, 0x1480)
    emit(0x2D8C0, "slti $a0, $s2, 913")
    branch(0x2D8C4, 0x2D7A4, 0x1480)
    emit(0x2D8C8, "nop")
    branch(0x2D8CC, 0x2D804)
    emit(0x2D8D0, "addiu $s3, $s3, -2")

    # Width and typewriter count: unmatched single bytes now occupy one cell.
    # Substitutions still recurse through the game's own variable table.
    for pc, op in [(0x2D128, 0x50A0), (0x2D134, 0x5090), (0x2D160, 0x1000)]:
        branch(pc, 0x2D1CC, op)
    # A two-byte player name occupies two cells per full-width character.
    branch(0x2D114, 0x2D89C, 0x1480)
    branch(0x2D11C, 0x2D8A0, 0x5080)
    emit(0x2D89C, "addiu $s2, $s2, 1")
    branch(0x2D8A0, 0x2D16C)
    emit(0x2D8A4, "addiu $s3, $s3, 1")
    emit(0x2D19C, """
        lw $a0, 0($a0)
        ori $v0, $zero, 1
    next:
        lbu $a1, 0($a0)
        addiu $a0, $a0, 1
        xori $a2, $a1, 10
        xori $a3, $a1, 110
        movz $a2, $zero, $a3
        sltiu $a2, $a2, 1
        bnez $a1, next
        addu $v0, $v0, $a2
        jr $ra
        nop
    """, 0x2D1CC)
    emit(0x2D1CC, """
        xori $a0, $a2, 101
        xori $a1, $a2, 110
        movz $a0, $zero, $a1
        xori $a1, $a2, 10
        movz $a0, $zero, $a1
        sltu $a0, $zero, $a0
    """, 0x2D1E4)
    branch(0x2D1E4, 0x2D170)
    emit(0x2D1E8, "addu $s3, $s3, $a0")
    # Widest stored line, and spare instructions for the draw fallback.
    emit(0x2D1EC, """
        lw $a0, 0($a0)
        move $v0, $zero
        move $a1, $zero
    next:
        lbu $a2, 0($a0)
        addiu $a0, $a0, 1
        xori $a3, $a2, 10
        xori $t0, $a2, 110
        movz $a3, $zero, $t0
        addiu $a1, $a1, 1
        movz $a3, $zero, $a2
        movz $a1, $zero, $a3
        slt $a3, $v0, $a1
        bnez $a2, next
        movn $v0, $a1, $a3
        jr $ra
        nop
    """, 0x2D22C)
    for pc, op in [(0x2D384, 0x50A0), (0x2D390, 0x10D0), (0x2D3EC, 0x1000)]:
        branch(pc, 0x2D22C, op)
    emit(0x2D394, "nop")
    emit(0x2D3F0, "nop")
    emit(0x2D22C, """
        addiu $v0, $a0, 913
        lw $a1, 0($s4)
        lw $a2, 0($s6)
        ori $a3, $zero, 6
    """, 0x2D23C)
    branch(0x2D23C, 0x2D430)
    emit(0x2D240, "addiu $s1, $s1, -1")
    emit(0x2D414, "ori $a3, $zero, 12")
    # Glyphs were drawn only as tall as a capital. 4 more rows show the tails of lowercase letters in names.
    emit(0x2D44C, "addiu $t0, $t0, 4")
    branch(0x2D49C, 0x2D878)
    emit(0x2D878, """
        lw $a0, 4($sp)
        lw $a2, 0x14($s2)
        slti $a0, $a0, 913
        addu $a2, $a2, $a1
        movn $a0, $a2, $a0
    """, 0x2D88C)
    branch(0x2D88C, 0x2D4A8)
    emit(0x2D890, "lw $a2, 0($s4)")
    emit(0x2DD2C, "move $v0, $zero")
    for pc in [0x2DDA8, 0x2DDEC, 0x2DE2C]:
        emit(pc, "move $a0, $zero")
    # Status page: the tags start six cells in, less 14px. Six cells are now 36px, not 72: keep the original x of 220.
    emit(0x45F18, "addiu $a0, $a0, 22")
    # Its numbers end 12 cells from the labels' edge: 18 of the 6px cells end at the same x, 306.
    emit(0x45C80, "ori $s7, $zero, 18")
    # My Dungeon: centre "Record So Far" in its plaque.
    emit(0x40E20, "addiu $a2, $a2, 5")

    # q...|...q options: byte stride and lengths. Keep a 24px cursor gutter.
    emit(0x384F0, "addiu $a2, $a2, 4")
    emit(0x38228, "ori $a2, $zero, 8")
    # Also change the sign/digit memcpy sizes and offsets in the number formatter.
    for pc in (0x38440, 0x38448, 0x38458, 0x623C, 0x625C, 0x626C, 0x6274):
        struct.pack_into("<H", boot, pc + BIAS, 1)
    for pc, code in [(0x384EC, "move $a2, $a0"), (0x3858C, "move $a0, $v0"),
                     (0x37F5C, "move $a0, $v0")]:
        emit(pc, code)


def signed(elf):
    with tempfile.TemporaryDirectory() as td:
        source, prx, check = (Path(td) / name for name in ("app.elf", "EBOOT.BIN", "check.elf"))
        source.write_bytes(elf)
        pyeboot.sign(str(source), str(prx), "1")
        pyeboot.decrypt(str(prx), str(check))
        if check.read_bytes() != elf:
            raise ValueError("signed PRX does not match patched ELF")
        return prx.read_bytes()
