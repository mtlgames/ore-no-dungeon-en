"""Write English text into the game's files: engine patch, strings in place or moved behind the font, PARAM.SFO title."""
import struct

import engine
import extract
import latin

PLAQUE = 0xDDC5C  # pointer to the first line of the town's Item Storage plaque
GRID = 0xDDB70  # name entry: 40 pointers to rows of five letters. Page 1 left, page 1 right, page 2 left, page 2 right
LOWER = "ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ"
NEW = LOWER.replace("ｓ", "").replace("ｖ", "")  # the game's font already loads these two
SPARE = 872  # first of 24 atlas glyphs, all kanji that no text on the English disc uses
SJIS, UNICODE = (at + 2 * SPARE for at in (0x8F270, 0xB6F40))  # the same glyphs in the atlas's two character lists


def raw(row, text):
    """The bytes the game reads. The savedata dialog belongs to the firmware, so its strings stay plain ASCII."""
    plain = row["box"].startswith("save_") and row["box"] != "save_prompt"
    return text.replace("{lf}", "\n").encode("ascii") if plain else latin.encode_script(text)


def title(sfo, text):
    sfo = bytearray(sfo)
    pos, size = extract.title_slot(sfo)
    assert len(text) < size
    sfo[pos:pos + size] = text.encode().ljust(size, b"\0")
    for i in range(extract.word(sfo, 16)):
        header = 20 + i * 16
        if extract.word(sfo, header + 12) + extract.word(sfo, 12) == pos:
            engine.put(sfo, header + 4, len(text) + 1)
    return sfo


def keyboard(boot, extra):
    """Name entry: A-Z, a-z, digits and small kana on page 1, the other kana on page 2. Names stay two-byte codes."""
    for at, codec in ((SJIS, "cp932"), (UNICODE, "utf-16le")):
        boot[at:at + 2 * len(NEW)] = NEW.encode(codec)
    old = struct.unpack_from("<40I", boot, GRID)
    added = []
    for i in range(0, 35, 5):
        added.append(engine.BASE + len(extra))
        extra.extend(LOWER[i:i + 5].ljust(5, "\u3000").encode("cp932") + b"\0\0")
    grid = old[12:20] + old[10:12] + (*added, added[-1]) + old[30:32] + old[:10] + old[20:30]
    struct.pack_into("<40I", boot, GRID, *grid)


def link(files, texts):
    """(row, English) pairs -> (the patched ELF, {id: virtual address}). Replaces PARAM.SFO in files, not BOOT.BIN."""
    boot = bytearray(files[extract.BOOT])
    extra = latin.bitmaps()
    engine.patch(boot)
    index = {}
    for row, text in texts:
        key = row["id"]
        if row["codec"] == "utf8":
            files[extract.SFO] = title(files[extract.SFO], text)
            continue
        data = raw(row, text)
        pos = int(key, 16)
        if len(data) <= row["max"]:
            boot[pos:pos + row["max"] + 1] = data.ljust(row["max"] + 1, b"\0")
            target = pos - engine.BIAS
        else:
            if "ptr" not in row:
                raise ValueError(f"{key}: {len(data)} bytes, room for {row['max']}: {text!r}")
            target = engine.BASE + len(extra)
            extra.extend(data + b"\0")
            extra.extend(bytes(-len(extra) % 4))
            for ref in row["ptr"]:
                if isinstance(ref, str):
                    engine.put(boot, int(ref, 16), target)
                else:
                    hi, lo = (int(x, 16) for x in ref)
                    struct.pack_into("<H", boot, hi, (target + 32768) >> 16)
                    struct.pack_into("<H", boot, lo, target & 65535)
        index[key] = target
        if (key, text) == ("0B0D64", "Items"):   # the town's plaque shares the pause menu's word: "Item / Storage"
            boot[pos + 6:pos + 11] = latin.encode_script("Item") + b"\0"
            engine.put(boot, PLAQUE, target + 6)
    keyboard(boot, extra)
    return engine.extend(boot, extra), index
