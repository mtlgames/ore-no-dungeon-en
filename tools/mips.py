"""BOOT.BIN (PSP PRX, base 0) disassembly helper. PPSSPP loads it at BASE.
    python -X utf8 tools/mips.py dis ADDR [N]     annotated disassembly from ADDR's function (or N instructions from ADDR)
    python -X utf8 tools/mips.py xref ADDR        code (lui pairs, jal) and data words referring to ADDR
    python -X utf8 tools/mips.py calls ADDR       jal targets inside ADDR's function
"""
import bisect, struct, sys
import capstone

BASE = 0x08804000
DATA = open('work/disc/PSP_GAME/SYSDIR/BOOT.BIN', 'rb').read()
TEXT_END = 0x8cfb0
END = 0x140f3c


def word(a):
    return struct.unpack_from('<I', DATA, a + 0x80)[0] if a + 0x84 <= len(DATA) and a < 0xe5c80 else 0


def string(a):
    if not 0x8d8e0 <= a < 0xe5c80:
        return None
    b = DATA[a + 0x80:a + 0x80 + 64].split(b'\0')[0]
    try:
        s = b.decode('cp932')
    except UnicodeDecodeError:
        return None
    return s if len(s) > 1 and s.isprintable() else None


def scan():
    """(refs {target: [site]}, function starts). A lui's value is followed until the register is rewritten."""
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 + capstone.CS_MODE_LITTLE_ENDIAN)
    md.skipdata = True
    refs, starts, hi, note = {}, {0}, {}, {}
    for a in range(0, TEXT_END, 4):
        w = word(a)
        op, rs, rt, imm = w >> 26, w >> 21 & 31, w >> 16 & 31, w & 0xffff
        simm = imm - 0x10000 if imm & 0x8000 else imm
        t = None
        if op == 3:
            t = (w & 0x3ffffff) << 2
            starts.add(t)
        elif op == 15:
            hi[rt] = imm << 16
        elif rs in hi and (op in (9, 13) or 32 <= op <= 46 or op in (49, 57)):
            t = hi[rs] | imm if op == 13 else (hi[rs] + simm) & 0xffffffff
            if op in (9, 13) or 32 <= op <= 38:
                hi.pop(rt, None)
        if t is not None:
            refs.setdefault(t, []).append(a)
            note[a] = t
        if w == 0x03e00008:
            hi = {}
    for a in range(0x8d8e0, 0xe5c80, 4):
        w = word(a)
        if 0 < w < END:
            refs.setdefault(w, []).append(a)
            if w < TEXT_END and w % 4 == 0 and word(w) >> 16 == 0x27bd:  # function pointer: addiu sp
                starts.add(w)
    return refs, sorted(s for s in starts if s < TEXT_END), note


def func(starts, a):
    i = bisect.bisect_right(starts, a) - 1
    return starts[i], starts[i + 1] if i + 1 < len(starts) else TEXT_END


def main(cmd, addr, n=None):
    refs, starts, note = scan()
    addr = int(addr, 16)
    if cmd == 'xref':
        for s in refs.get(addr, []):
            print(hex(s), 'in fn', hex(func(starts, s)[0]) if s < TEXT_END else 'data')
        return
    lo, hi = func(starts, addr)
    if n:
        lo, hi = addr, addr + int(n) * 4
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 + capstone.CS_MODE_LITTLE_ENDIAN)
    md.skipdata = True
    for i in md.disasm(DATA[lo + 0x80:hi + 0x80], lo):
        t = note.get(i.address)
        if cmd == 'calls':
            if i.mnemonic == 'jal':
                print(hex(i.address), hex(t))
            continue
        extra = ''
        if t is not None:
            extra = f'  ; {t:#x}' + (f' "{string(t)}"' if string(t) else '')
        print(f'{i.address:x} {i.mnemonic} {i.op_str}{extra}')


if __name__ == '__main__':
    main(*sys.argv[1:])
