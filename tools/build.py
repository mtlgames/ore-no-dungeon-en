"""Build the English disc from the verified dump.

    python -X utf8 tools/build.py     -> build/ore-no-dungeon_en.iso, read back and compared
"""
import json
import tempfile
from pathlib import Path

import check_rom
import engine
import extract
import insert
import iso9660
import pmf

ROOT = Path(__file__).resolve().parents[1]
ISO = ROOT / "rom/Ore no Dungeon.iso"
OUTPUT = ROOT / "build/ore-no-dungeon_en.iso"
STRINGS = ROOT / "build/strings.tsv"  # id, address the game reads it from (tools/tour.py, textcover.py)
SLOTS = ROOT / "build/slots.txt"  # the same as offsets in PLAIN, for jp_left.py
PLAIN = ROOT / "build/boot_en.elf"  # the program before signing (tools/tour.py, tools/release.py)
PCK = "/PSP_GAME/USRDIR/data.pck"
MOVIES = ROOT / "work/movies/en"


def unpack(iso=ISO):
    """Read every file from the dump, independent of the work/disc scratch tree."""
    files = {}
    with iso.open("rb") as disc:
        for path, lba, size, _ in iso9660.listing(disc):
            disc.seek(lba * 2048)
            files[path] = disc.read(size)
            if len(files[path]) != size:
                raise ValueError(f"short read of {path}")
    return files


def write(output, files):
    if output.exists() and output.samefile(ISO):
        raise ValueError("refusing to overwrite the original dump")
    output.parent.mkdir(parents=True, exist_ok=True)
    iso9660.patch(ISO, output, files)


def identity(output):
    """Repack the untouched files (tests/test_identity.py)."""
    check_rom.check()
    write(output, unpack())


def script():
    """(row, English) of every translated entry."""
    for file in sorted(extract.SCRIPT.glob("*.json")):
        for row in json.loads(file.read_text(encoding="utf-8")):
            if row["status"] == "done":
                yield row, row["en"]


def archive(pck):
    """data.pck with the English textures and movies, every one in its original place and size."""
    import gfx  # numpy and Pillow; the identity build does without
    out = bytearray(pck)
    for offset, data in gfx.encode(pck).items():
        out[offset:offset + len(data)] = data
    for offset, name in pmf.MOVIES.items():
        stream = MOVIES / f"{name}.264"
        if name == "90":  # the Climax logo has no text
            continue
        if not stream.exists():
            raise SystemExit(f"{stream} is missing: run tools/pmf.py extract, then tools/movie.py")
        old = pmf.movie(pck, offset)
        out[offset:offset + len(old)] = pmf.swap(old, pmf.access_units(stream.read_bytes()))
    assert len(out) == len(pck)
    return bytes(out)


def english(files):
    """Put the English files into files; the plain ELF stays outside, since signing is not reproducible."""
    elf, index = insert.link(files, script())
    STRINGS.parent.mkdir(exist_ok=True)
    STRINGS.write_text("".join(f"{key}\t{at:X}\n" for key, at in index.items()), encoding="utf-8", newline="\n")
    SLOTS.write_text("".join(f"{at:X} {at + engine.BIAS:X}\n" for at in index.values()), encoding="utf-8", newline="\n")
    files[PCK] = archive(files[PCK])
    return elf


def build(output=OUTPUT):
    check_rom.check()
    files = unpack()
    elf = english(files)
    files[engine.EBOOT] = engine.signed(elf)
    write(output, files)
    verify(output, files, elf)
    PLAIN.write_bytes(elf)


def verify(iso, files, elf):
    """The disc holds exactly these files, and its EBOOT.BIN decrypts to elf."""
    disc = unpack(iso)
    assert disc.keys() == files.keys()
    for path, data in files.items():
        assert path == engine.EBOOT or disc[path] == data, f"{path} differs on {iso.name}"
    with tempfile.TemporaryDirectory() as td:
        signed, plain = Path(td) / "EBOOT.BIN", Path(td) / "plain.elf"
        signed.write_bytes(disc[engine.EBOOT])
        engine.pyeboot.decrypt(str(signed), str(plain))
        assert plain.read_bytes() == elf, f"EBOOT.BIN differs on {iso.name}"


if __name__ == "__main__":
    build()
    print(f"English build: {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")
