"""Disc-independent English font checks and a link against the verified original ELF."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import engine
import extract
import latin
import marker
import windows


def test_literal_alphabet():
    text = "".join(map(chr, range(32, 127)))
    data = latin.encode(text)
    assert len(set(data)) == len(text) == 95
    assert not set(data).intersection(b"\x00\nadefghimnpqsy?|")
    pixels = latin.bitmaps()
    assert len(pixels) == 128 * 512
    for code in data:
        tile = pixels[code*512:(code+1)*512]
        assert any(tile) == (code != 32)
        for offset in range(0, 512, 16):
            assert tile[offset + 2] < 16 and not any(tile[offset + 3:offset + 16])
    assert marker.encode("{p}END{n}{q}Yes{sep}No{q}{e}") == b"pENDnqY" + latin.encode("es") + b"|Noqe"
    assert marker.encode("{lf}{ask}{e}") == b"\n?e"


def test_marker_link():
    original, param = extract.originals()
    files = {extract.BOOT: original, extract.SFO: param}
    elf, index = marker.prepare(files)
    assert len(index) == 2465
    pos, size = extract.title_slot(files[extract.SFO])
    assert files[extract.SFO][pos:pos + size].rstrip(b"\0") == b"Ore no Dungeon"
    assert files[extract.BOOT] == original
    assert not any(elf[0xE5CF0:engine.BASE + 128])
    assert extract.word(elf, 0x2D610 + 128) == 0x34050400
    assert elf[engine.BASE + 128:engine.BASE + 128 + 65536] == latin.bitmaps()
    file_size, memory_size = struct.unpack_from("<II", elf, 100)
    assert file_size == memory_size >= engine.BASE + 65536 - 0xE58C0
    refs = extract.references(elf)
    moved = 0
    for r in marker.rows():
        if r["codec"] == "utf8":
            continue
        target = index[r["id"]] + 128
        if "ptr" in r:
            assert refs[target] == r["ptr"]
        else:
            assert target == int(r["id"], 16)
        if target != int(r["id"], 16):
            assert target >= engine.BASE + 128 + 65536
            moved += 1
        text = marker.marker(r)
        raw = elf[target:elf.index(0, target)]
        assert raw == (text.encode() if r["box"] in ("save_title", "save_detail", "save_warning")
                       else marker.encode(text)), r["id"]
        if r["box"] == "tutorial":
            assert len(raw) <= 255
    assert moved > 0


def test_layout_coverage():
    rows = list(marker.text_rows())
    assert len(rows) == len({key for key, *_ in rows}) == 2969
    assert {row[1] for row in rows} == windows.limits().keys()
    assert sum(key.endswith("#2") for key, *_ in rows) == 506
