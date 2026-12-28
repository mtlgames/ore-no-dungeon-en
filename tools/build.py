"""Repack the verified UMD. Until insertion is implemented this is an identity build."""
from pathlib import Path

import check_rom
import iso9660

ROOT = Path(__file__).resolve().parents[1]
ISO = ROOT / "rom/Ore no Dungeon.iso"
OUTPUT = ROOT / "build/ore-no-dungeon_en.iso"


def unpack():
    """Read every file from the dump, independent of the work/disc scratch tree."""
    files = {}
    with ISO.open("rb") as disc:
        for path, lba, size, _ in iso9660.listing(disc):
            disc.seek(lba * 2048)
            files[path] = disc.read(size)
            if len(files[path]) != size:
                raise ValueError(f"short read of {path}")
    return files


def build(output=OUTPUT):
    check_rom.check()
    if output.exists() and output.samefile(ISO):
        raise ValueError("refusing to overwrite the original dump")
    files = unpack()
    output.parent.mkdir(parents=True, exist_ok=True)
    iso9660.patch(ISO, output, files)


if __name__ == "__main__":
    build()
    print(f"Identity build (Japanese): {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")
