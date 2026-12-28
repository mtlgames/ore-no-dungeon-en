"""Build and measure a signed marker disc for the single-byte text engine."""
import argparse
import json
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import build
import check_rom
import engine
import extract
import iso9660
import latin
import windows
from PIL import Image

OUT = Path("work/qa/marker")
ISO = Path("build/marker.iso")
LIMITS = windows.limits()
METADATA = {"disc_title", "save_title"}


def rows():
    """The phase 5 baseline stays the same when translators edit en/status."""
    for file in sorted(extract.SCRIPT.glob("*.json")):
        for row in json.loads(file.read_text(encoding="utf-8")):
            offset = int(row["id"].split("_")[-1], 16)
            if extract.classify(offset, row["box"], row["jp"])[0] == "todo":
                yield row


def marker(r):
    name, jp, key = r["box"], r["jp"], r["id"]
    field = windows.group(r)
    if name in METADATA:
        return "Ore no Dungeon"
    n = LIMITS[field][0]

    def fill(width):
        line = f"[{key}] The quick brown fox jumps over a lazy dog. " + "0123456789" * 4
        if width < 8:
            return key[-width:]
        return line[:width - 1] + "X" if width > 8 else line[:8]

    special = {
        "08FE60": " ", "08FE50": "Yes     No", "08FDD8": "OK      Back",
        "0B11A8": "{p}{n}[0B11A8] Test", "0B11C0": "F", "0B11CC": "G",
        "0B0FFC": "D", "090150": "G", "090028": "/", "08FE48": "X",
        "090020": "ON", "09002C": "OFF", "090034": "OK", "0B0F84": " ",
        "0B11D0": ">", "0B121C": "{a}{n}[0B121C] text{n}placement",
        "0B120C": "{a}{n}[0B120C]", "08FE34": "[08FE34] Saves ",
        "08E75C": "[08E75C] %s", "08E77C": "[08E77C] Test",
        "08F010": "ClimaxX", "0B169C": "Rival", "0B0D90": "[0B0D90]",
    }
    if key in special:
        return special[key]
    if field == "save_warning":
        return "\n".join([fill(30)] * 4)
    if name == "vertical_tab":
        return "{n}".join((key + "TESTS")[:jp.count("{n}") + 1]) + "{e}"
    if field == "digit":
        return chr(ord(jp) - 0xfee0)
    if field == "choice":
        prefix, choice, tail = jp.split("{q}")
        return (key + "{n}" if prefix else "") + "{q}" + "{sep}".join(
            fill(n - 1) + str(i) for i in range(1, 2 + choice.count("{sep}"))) + "{q}" + tail
    if name == "tutorial":
        n = min(n, 255 // (jp.count("{n}") + 1) - 1)
    if field == "dialogue":
        # Shared 1024-byte dialogue arena for consecutive pages. Stress the full
        # two-line limit independently in the viewer instead of overflowing it.
        n = 38
    if field == "popup" and jp.count("{n}") > 1:
        n = 35
    if name == "counter":
        n = 3
    if name == "menu" and key in ("0B0F68", "0B0F70", "0B0F78"):
        n = 8
    parts = re.split(r"(\{(?:n|lf|ask|e)\})", jp.rstrip())
    return "".join(part if i % 2 else (fill(n) if part else "") for i, part in enumerate(parts))


def encode(text):
    controls = {c: c.encode() for c in "nadefghimpqsy"}
    controls.update(lf=b"\n", sep=b"|", ask=b"?")
    return b"".join(controls[part[1:-1]] if part.startswith("{")
                    else latin.encode(part) for part in re.split(r"(\{[a-z]+\})", text) if part)


def prepare(files):
    boot = bytearray(files[extract.BOOT])
    extra = latin.bitmaps()
    engine.patch(boot)
    index = {}
    for r in rows():
        key = r["id"]
        text = marker(r)
        if r["codec"] == "utf8":
            sfo = bytearray(files[extract.SFO])
            pos, size = extract.title_slot(sfo)
            sfo[pos:pos + size] = text.encode().ljust(size, b"\0")
            for i in range(extract.word(sfo, 16)):
                header = 20 + i * 16
                if extract.word(sfo, header + 12) + extract.word(sfo, 12) == pos:
                    engine.put(sfo, header + 4, len(text) + 1)
            files[extract.SFO] = sfo
            continue
        raw = (text.encode() if r["box"].startswith("save_") and r["box"] != "save_prompt"
               else encode(text))
        pos = int(key, 16)
        if len(raw) <= r["max"]:
            boot[pos:pos + r["max"] + 1] = raw.ljust(r["max"] + 1, b"\0")
            target = pos - 128
        else:
            if "ptr" not in r:
                raise ValueError((key, text, r["max"]))
            target = engine.BASE + len(extra)
            extra.extend(raw + b"\0")
            extra.extend(bytes(-len(extra) % 4))
            for ref in r["ptr"]:
                if isinstance(ref, str):
                    engine.put(boot, int(ref, 16), target)
                else:
                    hi, lo = (int(x, 16) for x in ref)
                    struct.pack_into("<H", boot, hi, (target + 32768) >> 16)
                    struct.pack_into("<H", boot, lo, target & 65535)
        index[key] = target
    return engine.extend(boot, extra), index


def make():
    check_rom.check()
    files = build.unpack()
    elf, index = prepare(files)
    files[engine.EBOOT] = engine.signed(elf)
    ISO.parent.mkdir(exist_ok=True)
    iso9660.patch(build.ISO, ISO, files)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.json").write_text(json.dumps(index), encoding="utf-8")
    print(f"{ISO}: {len(index)} EBOOT markers plus PARAM.SFO")


def text_rows():
    for r in rows():
        key = r["id"]
        if r["box"] in METADATA or key == "08E75C":
            # XMB and savedata metadata are passed to the OS. Only the short
            # file label (08E77C) appears on the game save confirmation.
            if key == "08E75C":
                assert marker(r).count("%s") == 1 and len(marker(r)) + 10 <= r["max"]
            else:
                assert marker(r) == "Ore no Dungeon"
            continue
        jp, en = windows.visible(r["jp"]), windows.visible(marker(r))
        group = windows.group(r)
        groups = [group]
        if group == "item_name":
            groups.append("equipment")
        if key == "0B0D64":
            groups.append("dungeon_menu")
        for i, field in enumerate(groups):
            width, height = LIMITS[field]
            # The parser pages every two lines. Choices occupy two columns.
            if field == "choice":
                assert en.count("\n") < 4
            elif field not in ("popup", "dialogue"):
                assert len(en.splitlines()) <= height, (key, field, height)
            assert all(len(line) <= width for line in en.splitlines()), (key, field, en)
            yield (key + ("#2" if i else ""), field, jp, en)


def export():
    table = OUT / "text.tsv"
    entries = list(text_rows())
    assert {r[1] for r in entries} == set(LIMITS)
    with table.open("w", encoding="utf-8", newline="\n") as stream:
        for fields in entries:
            assert all("\t" not in value for value in fields)
            print(*(value.replace("\n", r"\n") for value in fields), sep="\t", file=stream)
    print(f"{len(entries)} placements, {len(LIMITS)} boxes", flush=True)
    subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "boxes.py", str(table),
                    str(windows.BOXES)], check=True)


def verify_line(shot, text, top, center=240, white=False):
    """Check native six-pixel advances, including the gap after every glyph."""
    with Image.open(OUT / (shot + ".png")) as im:
        luma = im.convert("L")
    left = center - 3 * len(text)
    for i, char in enumerate(text):
        rows = bytes.fromhex(latin.GLYPHS[ord(char) - 32]).ljust(8, b"\0")
        for y, row in enumerate(rows):
            for x in range(6):
                pixel = luma.getpixel((left + 6*i + x, top + y))
                ink = pixel > 205 if white else pixel < 100
                assert ink == bool(row & (16 >> x)), (shot, i, char, x, y)


def check():
    """Compare the signed disc to a fresh marker link, then require current shots and fit."""
    original, param = extract.originals()
    expected = extract.extract(original, param)
    wanted = {r["id"] for group in expected.values() for r in group if r["status"] == "todo"}
    assert {r["id"] for r in rows()} == wanted
    files = {extract.BOOT: original, extract.SFO: param}
    elf, index = prepare(files)
    assert json.loads((OUT / "index.json").read_text()) == index
    with ISO.open("rb") as disc, tempfile.TemporaryDirectory() as td:
        seen = set()
        for path, lba, size, _ in iso9660.listing(disc):
            if path not in (engine.EBOOT, extract.SFO, extract.BOOT):
                continue
            disc.seek(lba * 2048)
            data = disc.read(size)
            if path == engine.EBOOT:
                signed = Path(td) / "EBOOT.BIN"
                plain = Path(td) / "check.elf"
                assert data[:4] == b"~PSP"
                signed.write_bytes(data)
                engine.pyeboot.decrypt(str(signed), str(plain))
                assert plain.read_bytes() == elf, "stale marker build"
            else:
                assert files[path] == data
            seen.add(path)
        assert len(seen) == 3
    export()
    shots = {Path(line.split("\t")[3]) for line in windows.BOXES.read_text().splitlines()
             if not line.startswith("#")}
    shots.update(OUT / shot for shot in ["ascii0.png", "ascii1.png", "right.png", "no.png",
                                          "longlesson.png", "smoke/final.png"])
    for shot in shots:
        assert shot.stat().st_mtime_ns >= ISO.stat().st_mtime_ns, f"stale shot {shot}"
        with Image.open(shot) as im:
            lo, hi = im.convert("L").getextrema()
            assert im.size == (480, 272) and hi - lo > 64, shot
    for i, codes in enumerate([range(32, 80), range(80, 127)]):
        verify_line(f"ascii{i}", "".join(map(chr, codes)) + "  A  B", 236)
    for top in (236, 252):
        verify_line("page", "[0ABB74] " + "1234567890"*5 + "ABCDEFGHX", top)
    # The engine centers both lines together at the longer line's left edge.
    verify_line("variables", "ClimaxX met [0DEC08] The quX!  ", 236)
    verify_line("variables", "Check [0C1C90] The quick X now.", 252)
    verify_line("storage", "[0B0D70] ThX", 50, center=432, white=True)
    print(f"Signed marker build verified. {len(wanted)} entries, {len(shots)} current proof shots.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["build", "check", "export"])
    args = ap.parse_args()
    {"build": make, "check": check, "export": export}[args.cmd]()
