"""Exercise the full UMD repack without touching the playable build."""
import sys
from pathlib import Path

# Prefer this repo's build.py over the Python packaging module of the same name.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build  # noqa: E402


def test_identity(tmp_path):
    rebuilt = tmp_path / "identity.iso"
    build.identity(rebuilt)
    assert rebuilt.stat().st_size == build.ISO.stat().st_size
    with build.ISO.open("rb") as original, rebuilt.open("rb") as result:
        while chunk := original.read(1024 * 1024):
            offset = result.tell()
            assert result.read(len(chunk)) == chunk, f"disc mismatch in block at {offset:#x}"


def test_build_writes_unpacked_files(tmp_path, monkeypatch):
    # A plain copy would also pass the byte comparison. Change one file in memory
    # and check its independently known sector in the disposable output.
    files = build.unpack()
    assert len(files) == 13
    assert len(files["/PSP_GAME/USRDIR/data.pck"]) == 100155392
    path = "/UMD_DATA.BIN"
    assert len(files[path]) == 48
    files[path] = bytes(range(48))
    monkeypatch.setattr(build, "unpack", lambda: files)
    rebuilt = tmp_path / "edited.iso"
    build.identity(rebuilt)
    with rebuilt.open("rb") as disc:
        disc.seek(27 * 2048)
        assert disc.read(48) == files[path]
