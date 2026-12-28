"""English versions of the UI textures with Japanese lettering (docs/re/graphics.md) -> gfx/ui/<offset>.png.

    python -X utf8 tools/gfx.py          draw them (and work/gfx/compare.png, original beside English)
    python -X utf8 tools/gfx.py check    the stored pictures are current and change only the declared rects

Every texture keeps its size and palette: new pixels take the nearest palette colour. `encode(pck)` returns
{data.pck offset: bytes} for the build.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import latin  # noqa: E402
import pckimg  # noqa: E402

OUT = ROOT / "gfx/ui"
BOLD = str(ROOT / "fonts/LiberationSans-Bold.ttf")
FAT = str(ROOT / "fonts/LilitaOne-Regular.ttf")
CREAM, NAVY, PINK, RED = (245, 245, 203, 255), (7, 36, 123, 255), (252, 190, 188, 255), (252, 89, 89, 255)

# text, gradient top, gradient bottom, outline: colours of the Japanese lettering
BANNERS = {
    0x5C89000: ("LEVEL UP!", (255, 214, 60), (232, 120, 16), (200, 24, 24), (0, 0, 244, 48)),
    0x5C8E000: ("LEVEL DOWN", (40, 70, 255), (0, 0, 150), (250, 240, 60), (0, 0, 248, 48)),
    0x5CA4000: ("TRAP!", (250, 225, 225), (170, 120, 125), (200, 16, 40), (4, 0, 196, 52)),
}
MENU = [("New Game", 72), ("Continue", 88)]
# loading-screen speech: width the game draws (sprite records at BOOT.BIN vaddr 0x995f0-0x997fc), y, text
SPEECH = [(112, 144, "Making dungeon..."), (160, 160, "Sorry to keep you waiting."),
          (160, 176, "Loading... Time is money,"), (216, 192, "they say, but do waste a bit of it."),
          (224, 208, "Back to town! Time spent on this game"), (104, 224, " won't come back.")]
# 16x16 status tags: (x, y) in 0x5C78000, rows of 3x5 letters. The Japanese is the first letter of the item or attack
# behind the effect: poison-proof, comeback (attack x10), invincible, taurine (attack x2), rock (defense x1.5), perfume
# (never shown), deodorant (Smell stops rising), lucky leek (traps), poison, reversed controls, flash, blind, Reaper's
# Eyeball (monster levels). Read from the status page's code: docs/re/graphics.md.
TAGS = {(48, 120): "NO PSN", (64, 120): "ATK X10", (80, 120): "NO DMG", (96, 120): "ATK X2", (112, 120): "DEF UP",
        (128, 120): "PER FUM", (144, 120): "NO SML", (160, 120): "LUC KY", (176, 120): "POI SON", (104, 136): "REV",
        (136, 136): "FLA SH", (152, 136): "BLI ND", (168, 136): "SEE LV"}
TINY = dict(zip("ABCDEFGHIKLMNOPRSTUVXY0123", (
    "25755 65656 34443 65556 74647 74644 34553 55755 72227 55655 44447 57755 75555 75557 65644 65655 34216 72222 55557 55522 55255 55222 "
    "75557 26227 71747 71317").split()))


def fit(size, text, font_path, room, spacing=0):
    """The largest font at most `size` px whose text is no wider than room."""
    while ImageFont.truetype(font_path, size).getlength(text) + spacing > room:
        size -= 1
    return ImageFont.truetype(font_path, size)


def banner(im, text, top, bottom, edge, box):
    x0, y0, x1, y1 = box
    font = fit(48, text, FAT, x1 - x0 - 8)
    big = Image.new("L", (im.width * 4, im.height * 4))
    font = font.font_variant(size=font.size * 4)
    centre = ((x0 + x1) * 2, (y0 + y1) * 2)
    ImageDraw.Draw(big).text(centre, text, font=font, fill=255, anchor="mm")
    outer = Image.new("L", big.size)
    ImageDraw.Draw(outer).text(centre, text, font=font, fill=255, anchor="mm", stroke_width=12)
    ink, rim = (np.asarray(m.resize(im.size, Image.BOX), float)[..., None] / 255 for m in (big, outer))
    rows = np.nonzero(ink.any((1, 2)))[0]
    t = np.clip((np.arange(im.height) - rows[0]) / (rows[-1] - rows[0]), 0, 1)[:, None, None]
    fill = np.array(top) * (1 - t) + np.array(bottom) * t
    rgb = fill * ink + np.array(edge) * (1 - ink)
    out = np.dstack([np.broadcast_to(rgb, (im.height, im.width, 3)), rim[..., 0] * 255])
    im.paste(Image.fromarray(out.round().astype(np.uint8)))


def menu(im):
    font = min((fit(14, t, BOLD, 60) for t, _ in MENU), key=lambda f: f.size)
    for text, y in MENU:
        for x, colour in ((0, (255, 255, 255, 255)), (64, (255, 252, 0, 255))):
            cell = Image.new("L", (64, 16))
            draw = ImageDraw.Draw(cell)
            draw.fontmode = "1"
            draw.text((3, 12), text, font=font, fill=255, anchor="ls")
            rim = cell.filter(ImageFilter.MaxFilter(3))
            tile = Image.new("RGBA", (64, 16), (0, 255, 0, 0))
            tile.paste((0, 0, 0, 255), mask=rim)
            tile.paste(colour, mask=cell)
            im.paste(tile, (x, y))


def speech(im):
    for width, y, text in SPEECH:
        assert 1 + 6 * len(text) <= width + 1, text
        im.paste(CREAM, (0, y, width, y + 16))
        top = y + (2 if y == 160 else 4)    # the game draws this strip 2px lower than the one beside it
        for i, c in enumerate(text):
            for row, bits in enumerate(bytes.fromhex(latin.GLYPHS[ord(c) - 32])):
                for col in range(5):
                    if bits & 16 >> col:
                        im.putpixel((1 + 6 * i + col, top + row), (0, 0, 0, 255))


def tags(im):
    frame = im.crop((48, 120, 64, 136))  # the Japanese runs over the bevel on some tags, not on this one
    frame.paste(NAVY, (2, 2, 14, 14))
    for (x, y), text in TAGS.items():
        im.paste(frame, (x, y))
        words = text.split()
        top = y + (2 if len(words) == 2 else 5)
        for n, word in enumerate(words):
            left = x + 2 + (12 - (4 * len(word) - 1)) // 2
            for i, c in enumerate(word):
                for row, bits in enumerate(TINY[c]):
                    for col in range(3):
                        if int(bits) & 4 >> col:
                            colour = PINK if n else (245, 241, 225, 255)
                            im.putpixel((left + 4 * i + col, top + 6 * n + row), colour)


JOBS = {o: (lambda im, a=a: banner(im, *a), [a[4]]) for o, a in BANNERS.items()}
JOBS[0x5CF0000] = (menu, [(0, 72, 128, 104)])
JOBS[0x5CAC000] = (speech, [(0, y, w, y + 16) for w, y, _ in SPEECH])
JOBS[0x5C78000] = (tags, [(x, y, x + 16, y + 16) for x, y in TAGS])


def swizzle(px, w, h):
    out = bytearray()
    for by in range(0, h, 8):
        for bx in range(0, w, 16):
            for y in range(8):
                o = (by + y) * w + bx
                out += px[o:o + 16]
    return bytes(out)


def split(pck, offset):
    """Header, index array and palette of a texture."""
    head = pck[offset:offset + 16]
    w, h = int.from_bytes(head[2:4], "little"), int.from_bytes(head[4:6], "little")
    px = pckimg.unswizzle(pck[offset + 16:offset + 16 + w * h], w, h)
    pal = np.frombuffer(pck, np.uint8, 1024, offset + 16 + w * h).reshape(256, 4)
    return np.frombuffer(px, np.uint8).reshape(h, w), pal


def indexed(pck, offset):
    """The English texture as palette indices; unchanged pixels keep their index."""
    index, pal = split(pck, offset)
    old = Image.fromarray(pal[index])
    new = old.copy()
    draw, _ = JOBS[offset]
    draw(new)
    a, b = np.asarray(old, int), np.asarray(new, int)
    changed = (a != b).any(2)
    want = b[changed].astype(float)
    # compare what is seen: colour weighted by alpha, then alpha itself
    flat = np.hstack([want[:, :3] * want[:, 3:] / 255, want[:, 3:]])
    table = pal.astype(float)
    table = np.hstack([table[:, :3] * table[:, 3:] / 255, table[:, 3:]])
    out = index.copy()
    out[changed] = ((flat[:, None] - table[None]) ** 2).sum(2).argmin(1)
    return out, pal, index


def encode(pck):
    out = {}
    for offset in JOBS:
        index, _, _ = indexed(pck, offset)
        out[offset + 16] = swizzle(index.tobytes(), index.shape[1], index.shape[0])
    return out


def main(cmd="draw"):
    pck = pckimg.PCK.read_bytes()
    OUT.mkdir(parents=True, exist_ok=True)
    pairs = []
    for offset, (_, rects) in JOBS.items():
        new, pal, old = indexed(pck, offset)
        assert swizzle(old.tobytes(), old.shape[1], old.shape[0]) == pck[offset + 16:offset + 16 + old.size]
        outside = new != old
        for x0, y0, x1, y1 in rects:
            outside[y0:y1, x0:x1] = False
        assert not outside.any(), f"{offset:#x}: pixels changed outside {rects}"
        path = OUT / f"{offset:08x}.png"
        picture = Image.fromarray(pal[new])
        if cmd == "check":
            assert np.array_equal(np.asarray(Image.open(path)), pal[new]), f"{path.name} is out of date: run tools/gfx.py"
        else:
            picture.save(path)
            pairs.append((Image.fromarray(pal[old]), picture))
    if pairs:
        sheet = Image.new("RGBA", (1056, sum(p.height * 2 + 8 for p, _ in pairs)), (90, 60, 120, 255))
        y = 0
        for pair in pairs:
            for x, p in zip((0, 528), pair):
                sheet.alpha_composite(p.resize((p.width * 2, p.height * 2), 0), (x, y))
            y += pair[0].height * 2 + 8
        sheet.save(ROOT / "work/gfx/compare.png")
    print(f"{len(JOBS)} textures {'current' if cmd == 'check' else 'drawn'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
