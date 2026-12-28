"""Original 5x7 bitmap designs, one extra row for descenders. Hex rows, MSB left."""
import re

GLYPHS = """
00000000000000 04040404040004 0a0a0a00000000 0a0a1f0a1f0a0a
040f140e051e04 19190204081313 0c12140815120d 04040800000000
02040808080402 08040202020408 0004150e150400 0004041f040400
0000000000040408 0000001f000000 00000000000c0c 01010204081010
0e11131519110e 040c040404040e 0e11010204081f 1e01010e01011e
02060a121f0202 1f10101e01011e 0608101e11110e 1f010204080808
0e11110e11110e 0e11110f01020c 00000c0c000c0c 00000c0c00040408
02040810080402 00001f001f0000 08040201020408 0e110102040004
0e11151716100e 0e11111f111111 1e11111e11111e 0e11101010110e
1e11111111111e 1f10101e10101f 1f10101e101010 0e11101711110f
1111111f111111 0e04040404040e 0702020202120c 11121418141211
1010101010101f 111b1515111111 11191915131311 0e11111111110e
1e11111e101010 0e11111115120d 1e11111e141211 0f10100e01011e
1f040404040404 1111111111110e 11111111110a04 1111111515150a
11110a040a1111 11110a04040404 1f01020408101f 0e08080808080e
10100804020101 0e02020202020e 040a1100000000 0000000000001f
08040200000000 00000e010f110f 10101e1111111e 00000e1110110e
01010f1111110f 00000e111f100e 0609081c080808 00000f11110f010e
10101e11111111 04000c0404040e 020006020202120c 10101214181412
0c04040404040e 00001a15151515 00001e11111111 00000e1111110e
00001e11111e1010 00000f11110f0101 00001619101010 00000f100e011e
08081c08080906 0000111111110f 00001111110a04 0000111115150a
0000110a040a11 00001111110f010e 00001f0204081f 02040408040402
04040404040404 08040402040408 00000815020000
""".split()

# Literal spellings of command characters use otherwise unused low bytes.
# Keep 0A for the original line feed. The choice parser also reserves '?' and '|'.
ESCAPE = dict(zip(b"adefghimnpqsy?|", range(0x10, 0x1f), strict=True))


def encode(text):
    """ASCII, plus the game's own full-width capitals: they fill the 12px column of a vertical tab."""
    table = bytes.maketrans(bytes(ESCAPE), bytes(ESCAPE.values()))
    return b"".join(c.encode("cp932") if "Ａ" <= c <= "Ｚ" else c.encode("ascii").translate(table) for c in text)


def encode_script(text):
    """Script text with {command} tokens to game bytes."""
    controls = {c: c.encode() for c in "nadefghimpqsy"}
    controls.update(lf=b"\n", sep=b"|", ask=b"?")
    return b"".join(controls[part[1:-1]] if part.startswith("{") else encode(part)
                    for part in re.split(r"(\{[a-z]+\})", text) if part)


def bitmaps():
    assert len(GLYPHS) == 95
    result = bytearray(128 * 512)
    for code, design in enumerate(GLYPHS, 32):
        rows = bytes.fromhex(design)
        assert len(rows) in (7, 8) and max(rows) <= 31
        offset = ESCAPE.get(code, code) * 512
        for y, row in enumerate(rows, 2):
            for x in range(5):
                if row & (16 >> x):
                    result[offset + 16 * y + x // 2] |= 15 << (4 * (x % 2))
    return result
