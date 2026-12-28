"""The recon facts in docs/re/ hold for the unpacked disc: glyph list, data.pck textures, movies, the unswizzle."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import pckimg  # noqa: E402

files = build.unpack()
BOOT = files["/PSP_GAME/SYSDIR/BOOT.BIN"]
PCK = files["/PSP_GAME/USRDIR/data.pck"]
del files


def test_docs_exist():
    for name in ("text.md", "data.md", "graphics.md"):
        assert (ROOT / "docs/re" / name).is_file(), name


def test_glyph_list():
    ptr = struct.unpack_from("<I", BOOT, 0xB75E8 + 0x80)[0]
    assert ptr == 0x8F1F0
    assert BOOT[ptr + 0x80:].split(b"\0")[0].decode("cp932").startswith("受けていません")


def test_textures():
    assert len(list(pckimg.gtex_headers(PCK))) == 112
    logo = pckimg.gtex(PCK, 0x5CF5000)
    assert logo.size == (512, 512)


def test_movies_and_font():
    assert [p for p in range(0, len(PCK), 2048) if PCK[p:p + 4] == b"PSMF"] == [
        0x1C34800, 0x2561000, 0x2E7A000, 0x30F3800, 0x3C85800, 0x4952000]
    assert PCK[0x1B0D804:0x1B0D808] == b"PGF0"


def test_unswizzle():
    w, h = 32, 16
    linear = bytes(i % 251 for i in range(w * h))
    tiles = b"".join(linear[(by + y) * w + bx:(by + y) * w + bx + 16]
                     for by in range(0, h, 8) for bx in range(0, w, 16) for y in range(8))
    assert pckimg.unswizzle(tiles, w, h) == linear
