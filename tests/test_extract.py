"""Phase 4 gate. Use the original disc even when build/ or work/disc has been edited."""
import json
import re
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import extract  # noqa: E402

BOOT, SFO = extract.originals()
TABLES = extract.codecs(BOOT)
GROUPS = extract.extract(BOOT, SFO)
ROWS = {int(r["id"], 16): r for group in GROUPS.values() for r in group if r["codec"] != "utf8"}


def test_script_roundtrip():
    """Check the dump on disk as well as the decoder. Ignore later translation edits."""
    count = 0
    occupied = set()
    for group, expected in GROUPS.items():
        path = extract.SCRIPT / f"{group}.json"
        actual = json.loads(path.read_text(encoding="utf-8"))
        assert len(actual) == len(expected), group
        for row, source in zip(actual, expected):
            for field in ("id", "jp", "codec", "ptr", "record", "index"):
                assert row.get(field) == source.get(field), (source["id"], field)
            assert isinstance(row["en"], str)
            assert row["id"] not in occupied
            occupied.add(row["id"])
            if row["codec"] == "utf8":
                assert row["id"] == "SFO_000158"
                data, start = SFO, 0x158
                encoded = row["jp"].encode("utf-8")
            else:
                data, start = BOOT, int(row["id"], 16)
                encoded = TABLES[row["codec"]].encode(row["jp"])
            size = source["max"] + 1
            assert len(encoded) < size
            assert encoded.ljust(size, b"\0") == data[start:start + size], row["id"]
            count += 1
    assert count == 2628


def test_coverage_and_references():
    """Tile each pool exactly. Resolve every address independently of the dumper."""
    used = bytearray(len(BOOT))
    direct = pairs = 0
    for offset, row in ROWS.items():
        end = offset + row["max"] + 1
        assert not any(used[offset:end]), row["id"]
        used[offset:end] = b"\1" * (end - offset)
        for ptr in row.get("ptr", []):
            if isinstance(ptr, list):
                hi, lo = (int(s, 16) for s in ptr)
                assert extract.word(BOOT, hi) >> 26 == 15  # lui
                assert extract.word(BOOT, lo) >> 26 == 9   # addiu
                upper = struct.unpack_from("<H", BOOT, hi)[0]
                lower = struct.unpack_from("<h", BOOT, lo)[0]
                target = (upper << 16) + lower
                pairs += 1
            else:
                target = extract.word(BOOT, int(ptr, 16))
                direct += 1
            assert target + 0x80 == offset, ptr
    assert (direct, pairs) == (828, 76)
    assert sum("ptr" in row for row in ROWS.values()) == 728
    for start, end, _ in extract.POOLS:
        assert all(used[start:end]), hex(start)
    assert all(used[0xAB858:0xB26C0])

    refs = extract.references(BOOT)
    for base, stride, count, fields in extract.RECORDS:
        assert [p for p in refs if base <= p < base + stride * count] == [base]
        for n in range(count):
            record = base + stride * n
            number = extract.word(BOOT, record)
            if base == 0xE28A8:
                assert number == (1, 2, 3, 4, 5, 6, 0, 8)[n]
            else:
                assert number == n + (base == 0xDF550)
            assert not any(used[record:record + 4])
            for rel, size, box in fields:
                pos = record + rel
                assert ROWS[pos]["box"] == box and ROWS[pos]["index"] == n
                assert all(used[pos:pos + size])
            last, length, _ = fields[-1]
            assert not any(used[record + last + length:record + stride])


def test_unmasked_glyph_and_kana_sweep():
    """Scan at both parities, including record metadata, beyond all declared pools."""
    covered = bytearray(len(BOOT))
    for pos in ROWS:
        end = BOOT.index(0, pos)
        covered[pos:end] = b"\1" * (end - pos)

    # Two parallel font lookup tables, not script. The SJIS one also supplies
    # the candidate alphabet, independent of the list of extracted strings.
    atlas = BOOT[0x8F270:BOOT.index(0, 0x8F270)]
    glyphs = {atlas[n:n + 2] for n in range(0, len(atlas), 2)}
    assert len(glyphs) == 913
    assert atlas.decode("cp932").encode("utf-16le") == BOOT[0xB6F40:0xB7662]
    covered[0x8F270:0x8F270 + len(atlas)] = b"\1" * len(atlas)
    start, stop = 0x8DED0, 0xE5CF0  # .rodata through end of the second file-backed segment
    singles = set()
    for pos in range(start, stop):
        if BOOT[pos:pos + 2] not in glyphs:
            continue
        if BOOT[pos + 2:pos + 4] in glyphs:
            assert all(covered[pos:pos + 4]), hex(pos)
        elif not BOOT[pos + 2] and not all(covered[pos:pos + 2]):
            singles.add(pos)
    # Four relocated addresses, two texture sizes and the middle of a float table.
    assert singles == {0x8E7E8, 0x8E9E8, 0x8EAD8, 0xE51AC, 0xB6640, 0xB6648, 0xE407A}
    sites = {int(p, 16) for refs in extract.references(BOOT).values() for p in refs if isinstance(p, str)}
    assert singles & sites == {0x8E7E8, 0x8E9E8, 0x8EAD8, 0xE51AC}
    assert extract.word(BOOT, 0xB6640) == extract.word(BOOT, 0xB6648) == 0x4890
    kana = re.compile(rb"(?:\x82[\x9F-\xF1]|\x83[\x40-\x7E\x80-\x96]){2,}")
    for run in kana.finditer(BOOT, start, stop):
        assert all(covered[run.start():run.end()]), hex(run.start())


def test_pck_table_fragments():
    """Source fragments in the two unused eight-byte areas documented in data.md."""
    with extract.build.ISO.open("rb") as disc:
        lba = next(lba for path, lba, *_ in extract.iso9660.listing(disc)
                   if path == "/PSP_GAME/USRDIR/data.pck")
        disc.seek(lba * 2048)
        data = disc.read(0xC800)
    glyphs = {BOOT[i:i + 2] for i in range(0x8F270, 0x8F270 + 1826, 2)}
    hits = [i for i in range(len(data)) if data[i:i + 2] in glyphs]
    assert hits
    for pos in hits:
        relative = (pos - 0x8AB8) % 264
        assert 0x8AB8 <= pos < 0xC068 and (relative < 7 or 12 <= relative < 19), hex(pos)


def test_controls_padding_and_mixed_text():
    assert ROWS[0x8E75C]["jp"].endswith("%sのダンジョン{lf}")
    assert ROWS[0xAC1C8]["jp"] == "LOSＴ"
    assert ROWS[0xAC870]["jp"] == "{q}セーブ{sep}ロード{sep}削除{sep}戻る{q}{e}"
    assert ROWS[0xAFC98]["jp"].endswith("{e}{lf}")
    assert ROWS[0xB19C4]["jp"].startswith(" ")
    assert ROWS[0xB0F84]["jp"] == "　"
    assert ROWS[0xBCF6C]["jp"].endswith("入れろ")
    assert ROWS[0xC1E38]["jp"] == "ビッグ{lf}回復まん"
    assert ROWS[0xE29CC]["jp"] == "{y}のダンジョン"
    assert len(ROWS[0x8FE34]["ptr"]) == 3
    assert ROWS[0x8E788]["status"] == ROWS[0xB0C00]["status"] == "data"
    raw = b"p\x01" + "階".encode("cp932") + b"e\0"
    table = TABLES["game"]
    text, used = table.decode(raw)
    assert text == "{p}[01]階{e}{end}" and used == len(raw)
    assert table.encode(text) == raw


def test_dump_protects_existing_work(tmp_path):
    path = tmp_path / "items.json"
    path.write_text("edited", encoding="utf-8")
    with pytest.raises(FileExistsError):
        extract.dump({"first": [], "items": []}, tmp_path)
    assert path.read_text(encoding="utf-8") == "edited"
    assert not (tmp_path / "first.json").exists()
