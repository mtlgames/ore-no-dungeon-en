"""Dump the verified ULJM-05167 disc to script/*.json. All addresses are file offsets."""
import argparse
import json
import struct
from collections import defaultdict
from pathlib import Path

import build
import check_rom
import iso9660
from tbl import Table

SCRIPT = check_rom.ROOT / "script"  # build.py imports this module: use build only inside functions
BOOT = "/PSP_GAME/SYSDIR/BOOT.BIN"
SFO = "/PSP_GAME/PARAM.SFO"
BIAS = 0x80
GLYPHS = 0x8F270

# Half-open pools in .rodata. Every string start (even the empty strings) has
# at least one relocation. Split by use, not by deduplicated Japanese spelling.
POOLS = [
    (0x8E398, 0x8E694, "save_warning"),
    (0x8E73C, 0x8E74C, "save_title"),
    (0x8E758, 0x8E790, "save_detail"),
    (0x8E828, 0x8E880, "name_entry"),
    (0x8E880, 0x8E8A0, "title"),
    (0x8F010, 0x8F020, "default_name"),
    (0x8F18C, 0x8F198, "counter"),
    (0x8F1BC, 0x8F1FC, "difficulty"),
    (0x8FBA4, 0x8FBF0, "memory_log"),
    (0x8FDD4, 0x8FDEC, "item_prompt"),
    (0x8FE34, 0x8FE64, "save_prompt"),
    (0x90020, 0x90040, "options"),
    (0x90134, 0x90158, "shop"),
    (0x90290, 0x902A8, "network_role"),
    (0x902E8, 0x904D8, "network_test"),
    (0x94138, 0x941E0, "message_test"),
    (0x94254, 0x942B0, "font_test"),
    (0xAB858, 0xAC1C8, "town_dialogue"),
    (0xAC1C8, 0xAC95C, "messages"),
    (0xAC95C, 0xAD850, "elder_dialogue"),
    (0xAD850, 0xAEE3C, "messages"),
    (0xAEE3C, 0xB049C, "tutorial"),
    (0xB049C, 0xB0A80, "messages"),
    (0xB0A80, 0xB0C00, "keyboard"),
    (0xB0C00, 0xB0D38, "kana_map"),
    (0xB0D38, 0xB0E28, "menu"),
    (0xB0E28, 0xB0E94, "vertical_tab"),
    (0xB0E94, 0xB1244, "menu"),
    (0xB1244, 0xB169C, "tutorial_index"),
    (0xB169C, 0xB16AC, "menu"),
    (0xB16AC, 0xB26C0, "messages"),
]

# Base, stride, number of records, (field offset, field size including NUL, group).
# Non-text portions (id, plate layout, treasure conditions, floor stats) are not slots.
RECORDS = [
    (0xBC6F0, 356, 61, [(4, 32, "quest_title"), (36, 64, "quest_goal"), (100, 256, "quest_body")]),
    (0xC1BC8, 196, 506, [(4, 32, "item_name"), (36, 32, "item_label"), (68, 128, "item_help")]),
    (0xD9F30, 64, 63, [(4, 32, "plate")]),
    (0xDEBE0, 36, 67, [(4, 32, "monster")]),
    (0xDF550, 172, 60, [(4, 128, "riddle")]),
    (0xE28A8, 48, 8, [(4, 32, "dungeon")]),
]


def originals():
    """Read only the source files needed, never the editable work/disc tree."""
    check_rom.check()
    files = {}
    with build.ISO.open("rb") as disc:
        for path, lba, size, _ in iso9660.listing(disc):
            if path in (BOOT, SFO):
                disc.seek(lba * 2048)
                files[path] = disc.read(size)
    return files[BOOT], files[SFO]


def word(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def addr(offset):
    return f"{offset:06X}"


def references(boot):
    """PRX relocation sites by target, restricted to references into segment 0."""
    refs = defaultdict(list)
    sections = word(boot, 32)
    stride, count = struct.unpack_from("<HH", boot, 46)
    for section in range(sections, sections + count * stride, stride):
        if word(boot, section + 4) != 0x700000A0:
            continue
        start, size = struct.unpack_from("<II", boot, section + 16)
        high = []
        for pos in range(start, start + size, 8):
            offset, info = struct.unpack_from("<II", boot, pos)
            if info >> 16:  # target segment 1 (.sdata / .bss)
                continue
            segment = (info >> 8) & 255
            site = word(boot, word(boot, 28) + 32 * segment + 4) + offset
            kind = info & 255
            if kind == 2:  # R_MIPS_32
                refs[word(boot, site) + BIAS].append(addr(site))
            elif kind == 5:
                high.append(site)
            elif kind == 6:
                # Several HI16 relocations can share a single signed LO16.
                low = struct.unpack_from("<h", boot, site)[0]
                for hi in high:
                    target = ((word(boot, hi) & 0xFFFF) << 16) + low + BIAS
                    refs[target].append([addr(hi), addr(site)])
                high.clear()
        if high:
            raise ValueError("unpaired PRX HI16")
    return refs


def codecs(boot):
    """Use the game's own SJIS atlas plus the developer font-test glyphs."""
    glyphs = boot[GLYPHS:boot.index(0, GLYPHS)].decode("cp932")
    common = [f"{c.encode('cp932').hex()}={c}" for c in glyphs + "憂鬱■符号"]
    common += ["00={end}", "0A={lf}", r"20=\s"]
    # Outside the game parser (e.g. PSP utility prompts), letters and %s are literal.
    controls = {c: c for c in "nepqdmisaghy"}
    controls.update({"?": "ask", "|": "sep"})
    tables = {}
    for name in ("plain", "game"):
        lines = common.copy()
        for code in range(33, 127):
            char = chr(code)
            value = "{" + controls[char] + "}" if name == "game" and char in controls else char
            lines.append(f"{code:02X}={value}")
        tables[name] = Table(lines)
    return tables


UNUSED = {
    "font_test": "Unreachable developer font test",
    "network_role": "Unreachable developer network test",
    "network_test": "Unreachable developer network test",
    "message_test": "Unreachable developer message test",
    "plate": "Plate metadata. Only the layout is read. Visible names use item_name.",
    "title": "Unused text object. Title menu is a texture.",
}


def classify(offset, box, jp):
    if box in UNUSED:
        return "unused", UNUSED[box]
    if offset in (0xAC1C8, 0xB0A78, 0xB26B8):
        return "unused", "Reserved message placeholder"
    if not jp:
        return "data", "Empty placeholder"
    if offset == 0x8E788:
        return "data", "Save identifier shared by save/load operations. Preserve verbatim."
    if offset == 0x8E690:
        return "data", "Numeric save size"
    if 0x8E870 <= offset < 0x8E880 or box == "kana_map":
        return "data", "Name input comparison or kana conversion table"
    if box == "memory_log":
        return "data", "Developer memory log"
    if box == "keyboard":
        return "layout", "Five selectable input glyphs. Change with the keyboard code."
    if offset in (0xAC914, 0xAEBDC, 0xAECC0):
        return "control", "Control bytes only"
    return "todo", ""


def title_slot(sfo):
    keys, data, count = struct.unpack_from("<III", sfo, 8)
    for n in range(count):
        key, fmt, length, size, off = struct.unpack_from("<HHIII", sfo, 20 + 16 * n)
        if sfo.startswith(b"TITLE\0", keys + key) and fmt == 0x204:
            if sfo.index(0, data + off) + 1 != data + off + length:
                raise ValueError("wrong SFO title length")
            return data + off, size
    raise ValueError("no SFO title")


def extract(boot, sfo, lang="en"):
    tables = codecs(boot)
    refs = references(boot)
    groups = defaultdict(list)

    def add(offset, size, box, codec, **storage):
        data = sfo if codec == "utf8" else boot
        raw = data[offset:offset + size]
        text, nul, padding = raw.partition(b"\0")
        if len(raw) != size or not nul or any(padding):
            raise ValueError(f"{box} at {offset:#x}: missing NUL, interior reference or uncovered bytes")
        if codec == "utf8":
            jp = text.decode("utf-8")
        else:
            jp, _ = tables[codec].decode(text, length=len(text))
        status, notes = classify(offset, box, jp)
        key = ("SFO_" if codec == "utf8" else "") + addr(offset)
        row = dict(id=key, **storage, codec=codec, jp=jp, max=size - 1, box=box, status=status, notes=notes)
        if not lang.isidentifier() or lang in row:
            raise ValueError(f"invalid target language field: {lang}")
        row[lang] = ""
        groups[box].append(row)

    targets = sorted(refs)
    for start, end, box in POOLS:
        offsets = [p for p in targets if start <= p < end]
        if not offsets or offsets[0] != start:
            raise ValueError(f"missing reference at {start:#x}")
        codec = "game" if start >= 0xAB858 or box in ("message_test", "font_test") else "plain"
        for pos, stop in zip(offsets, offsets[1:] + [end]):
            add(pos, stop - pos, box, codec, ptr=refs[pos])

    for base, stride, count, fields in RECORDS:
        for index in range(count):
            record = base + index * stride
            for relative, size, box in fields:
                add(record + relative, size, box, "game", record=addr(record), index=index)
    add(*title_slot(sfo), "disc_title", "utf8")
    return dict(groups)


def dump(groups, directory=SCRIPT):
    directory.mkdir(parents=True, exist_ok=True)
    paths = {box: directory / f"{box}.json" for box in groups}
    for path in paths.values():
        if path.exists():
            raise FileExistsError(f"refusing to overwrite {path}. Use --out with an empty directory.")
    for box, path in paths.items():
        with path.open("x", encoding="utf-8", newline="\n") as out:
            json.dump(groups[box], out, ensure_ascii=False, indent=1)
            out.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", default="en")
    parser.add_argument("--out", type=Path, default=SCRIPT)
    args = parser.parse_args()
    groups = extract(*originals(), lang=args.lang)
    dump(groups, args.out)
    print(f"{sum(map(len, groups.values()))} entries in {len(groups)} groups at {args.out}")
