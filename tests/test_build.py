"""The English files, built in memory from the current sources: nothing outside the declared ranges, every string reachable."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import engine  # noqa: E402
import extract  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import pmf  # noqa: E402

CUT = 0xE5CF0  # the second segment's file bytes end here; engine.extend inserts after it


@pytest.fixture(scope="module")
def built():
    original = build.unpack()
    files = dict(original)
    return original, files, build.english(files)


def romdiff(old, new, ranges):
    """The skill's romdiff.py check; its ranges go on the command line, which is too short for these thousands."""
    changed = np.frombuffer(old, np.uint8) != np.frombuffer(new, np.uint8)
    assert changed.any()
    for a, b in ranges:
        changed[a:b] = False
    assert not changed.any(), [hex(i) for i in np.flatnonzero(changed)[:20]]


def test_only_expected_files_change(built):
    original, files, _ = built
    assert original.keys() == files.keys()
    assert {p for p in files if files[p] != original[p]} == {build.PCK, extract.SFO}  # EBOOT.BIN: signed from the ELF
    assert all(len(files[p]) == len(original[p]) for p in files)


def test_archive_ranges(built):
    original, files, _ = built
    old = original[build.PCK]
    ranges = [(a, a + len(d)) for a, d in gfx.encode(old).items()]
    ranges += [(a, a + len(pmf.movie(old, a))) for a, name in pmf.MOVIES.items() if name != "90"]
    assert len(ranges) == 11
    romdiff(old, files[build.PCK], ranges)


def test_elf_ranges(built):
    original, _, elf = built
    old = original[extract.BOOT]
    ranges = [(32, 36), (100, 108)]  # section table offset, size of the second segment
    for fill in (b"\0", b"\xff"):  # every byte the engine patch writes, whatever was there
        blank = bytearray(fill * len(old))
        engine.patch(blank)
        ranges += [(i, i + 1) for i, b in enumerate(blank) if b != fill[0]]
    for row, _ in build.script():
        if row["codec"] == "utf8":
            continue
        ranges.append((int(row["id"], 16), int(row["id"], 16) + row["max"] + 1))
        for ref in row.get("ptr", []):
            ranges += [(int(x, 16), int(x, 16) + size) for x, size in ([(ref, 4)] if isinstance(ref, str)
                                                                      else [(x, 2) for x in ref])]
    romdiff(old[:CUT], elf[:CUT], ranges)
    tail = elf[len(elf) - (len(old) - CUT):]
    sections = extract.word(old, 32)
    offsets = {sections + 40 * i + 16 + j for i in range(62) for j in range(4)}
    assert all(a == b or i + CUT in offsets for i, (a, b) in enumerate(zip(old[CUT:], tail)))


def test_every_string_is_reachable(built):
    _, files, elf = built
    refs, seen = extract.references(elf), 0
    for row, text in build.script():
        if row["codec"] == "utf8":
            pos, size = extract.title_slot(files[extract.SFO])
            assert files[extract.SFO][pos:pos + size].rstrip(b"\0") == text.encode() == b"Ore no Dungeon"
            continue
        at = int(row["id"], 16)
        if "ptr" in row:
            ptr = row["ptr"]
            if row["id"] == "0B0D64":  # the plaque gets its own word
                plaque = extract.word(elf, insert.PLAQUE) + engine.BIAS
                assert elf[plaque:elf.index(0, plaque)] == insert.raw(row, "Item")
                ptr = ptr[1:]
            home = [t for t, sites in refs.items() if sites == ptr]
            assert len(home) == 1, row["id"]
            at = home[0]
        assert elf[at:elf.index(0, at)] == insert.raw(row, text), row["id"]
        assert b"{" not in insert.raw(row, text), row["id"]  # a {token} would show on screen
        seen += 1
    assert seen == 2464
