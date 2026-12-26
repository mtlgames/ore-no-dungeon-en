"""The dump is the UMD the notes describe: file sizes and BOOT.BIN being a plain ELF (docs/re/README.md)."""
from pathlib import Path

ISO = Path(__file__).resolve().parents[1] / "rom" / "Ore no Dungeon.iso"
SECTOR = 2048


def at(sector, n):
    with open(ISO, "rb") as f:
        f.seek(sector * SECTOR)
        return f.read(n)


def test_iso_size():
    assert ISO.stat().st_size == 144736256


def test_boot_is_plain_elf_and_eboot_is_encrypted():
    assert at(70112, 4) == b"\x7fELF"
    assert at(32, 4) == b"~PSP"
