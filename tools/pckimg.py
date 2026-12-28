"""Dump every image in data.pck (embedded BMP, TIM2), one PNG per unique picture, for the graphics survey.
Usage: python -X utf8 tools/pckimg.py [OUTDIR]  -> OUTDIR/<offset>_WxH.png and index.tsv (offset, kind, copies)."""
import hashlib, io, pathlib, re, struct, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
PCK = ROOT / "work/disc/PSP_GAME/USRDIR/data.pck"


def tim2(d, p):
    fmt = d[p + 5]
    h = p + (16 if fmt == 0 else 128)
    _, clut, img, hsz, ncol, _, _, ct, it, w, height = struct.unpack_from("<IIIHHBBBBHH", d, h)
    if it not in (4, 5) or ct & 0x3F != 3:
        raise ValueError(f"TIM2 image type {it} clut type {ct}")
    px = d[h + hsz:h + hsz + img]
    pal = d[h + hsz + img:h + hsz + img + clut]
    colours = [tuple(pal[i:i + 4]) for i in range(0, len(pal), 4)]
    if it == 4:
        idx = [n for b in px for n in (b & 15, b >> 4)]
    else:
        idx = list(px)
        if not ct & 0x80:  # CSM1 swizzled 256-colour palette
            colours = [colours[(i & ~0x18) | ((i & 8) << 1) | ((i & 16) >> 1)] for i in range(len(colours))]
    out = Image.new("RGBA", (w, height))
    out.putdata([colours[i] for i in idx[:w * height]])
    return out


def gtex(d, p):
    """The game's own UI texture: 16-byte header (GE format 5 = T8, CLUT format 3 = 8888, w, h, clut bytes, data
    bytes, 0), swizzled indices, then the palette."""
    _, _, w, h, clut, size = struct.unpack_from("<BBHHHI", d, p)
    pal = d[p + 16 + size:p + 16 + size + clut]
    out = Image.frombytes("P", (w, h), unswizzle(d[p + 16:p + 16 + size], w, h))
    out.putpalette(pal, "RGBA")
    return out.convert("RGBA")


def unswizzle(px, w, h):
    """PSP swizzle: tiles 16 bytes wide, 8 rows high."""
    out, i = bytearray(w * h), 0
    for by in range(0, h, 8):
        for bx in range(0, w, 16):
            for y in range(8):
                o = (by + y) * w + bx
                out[o:o + 16] = px[i:i + 16]
                i += 16
    return bytes(out)


def gtex_headers(d):
    for m in re.finditer(rb"\x05\x03(?=.{10}\0\0\0\0)", d, re.S):
        p = m.start()
        _, _, w, h, clut, size = struct.unpack_from("<BBHHHI", d, p)
        if p % 16 == 0 and clut == 1024 and w and size == w * h:
            yield p


def images(d):
    for p in gtex_headers(d):
        yield p, "gtex", lambda p=p: gtex(d, p)
    for m in re.finditer(rb"BM(?=.{4}\0\0\0\0.{4}\x28\0\0\0)", d, re.S):
        p = m.start()
        size = struct.unpack_from("<I", d, p + 2)[0]
        yield p, "bmp", lambda p=p, size=size: Image.open(io.BytesIO(d[p:p + size])).convert("RGBA")
    for m in re.finditer(b"TIM2", d):
        yield m.start(), "tim2", lambda p=m.start(): tim2(d, p)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "work/gfx/pck")
    out.mkdir(parents=True, exist_ok=True)
    seen, bad = {}, []
    for off, kind, load in sorted(images(PCK.read_bytes()), key=lambda x: x[0]):
        try:
            im = load()
        except Exception as e:
            bad.append(f"{off:#x} {kind}: {e}")
            continue
        key = hashlib.md5(repr(im.size).encode() + im.tobytes()).hexdigest()
        if key not in seen:
            seen[key] = [off, kind, im.size, 0]
            im.save(out / f"{off:08x}_{im.width}x{im.height}.png")
        seen[key][3] += 1
    rows = [f"{o:08x}\t{k}\t{w}x{h}\t{n}" for o, k, (w, h), n in seen.values()]
    (out / "index.tsv").write_text("offset\tkind\tsize\tcopies\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(rows)} unique, {sum(v[3] for v in seen.values())} total, {len(bad)} failed")
    print("\n".join(bad[:10]))


if __name__ == "__main__":
    main()
