"""A release rebuild must preserve the reviewed ISO and catch stale assets and code."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build


@pytest.fixture
def toured(tmp_path, monkeypatch):
    # Small stand-ins for the disc and signer. Both release comparisons are real.
    iso = tmp_path / "toured.iso"
    iso.write_bytes(b"signature:program|english")
    monkeypatch.setattr(build, "PLAIN", tmp_path / "plain.elf")
    monkeypatch.setattr(build.check_rom, "check", lambda: None)

    def unpack(path=None):
        data = path.read_bytes() if path else b"original:oldcode|initial"
        program, content = data.split(b"|")
        return {build.engine.EBOOT: program, build.PCK: content}

    def english(files):
        files[build.PCK] = b"english"
        return b"program"

    def decrypt(signed, plain):
        Path(plain).write_bytes(Path(signed).read_bytes().split(b":")[1])

    monkeypatch.setattr(build, "unpack", unpack)
    monkeypatch.setattr(build, "english", english)
    monkeypatch.setattr(build, "write", lambda path, files: path.write_bytes(b"|".join(files.values())))
    monkeypatch.setattr(build.engine.pyeboot, "decrypt", decrypt)
    monkeypatch.setattr(build.engine, "signed", lambda _: pytest.fail("unexpected re-signing"))
    return iso


def test_reuse_only_matching_build(toured):
    original = toured.read_bytes()
    build.build(toured, check_toured=True)
    assert toured.read_bytes() == original
    assert build.PLAIN.read_bytes() == b"program"


@pytest.mark.parametrize("data, error", [(b"signature:program|changed", SystemExit),
                                         (b"signature:changed|english", ValueError)])
def test_reject_stale_build_without_overwriting(toured, data, error):
    toured.write_bytes(data)
    with pytest.raises(error, match="re-tour"):
        build.build(toured, check_toured=True)
    assert toured.read_bytes() == data
    assert not build.PLAIN.exists()
