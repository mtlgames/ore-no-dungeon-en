"""PSP PSMF movies: read the H.264 stream, swap in a re-encoded one without touching the container.

    python -X utf8 tools/pmf.py extract      work/movies/<id>.pmf and .264 for every movie in data.pck
    python -X utf8 tools/pmf.py info         packs, frames, keyframes, frame sizes

Every pack, PES header, timestamp and table stays byte for byte; only the 0xE0 payload bytes are overwritten. The new
stream needs the same frames and keyframes, none bigger than the original's, padded with filler data (NAL type 12).
From tokyo-mono-hara's tools/pmf.py.
"""
import re
import struct
import sys
from pathlib import Path

PCK = Path("work/disc/PSP_GAME/USRDIR/data.pck")
OUT = Path("work/movies")
# data.pck offset -> movie id (docs/re/scenes.md file table order)
MOVIES = {0x1C34800: "8e", 0x2561000: "8f", 0x2E7A000: "90", 0x30F3800: "91", 0x3C85800: "92", 0x4952000: "93"}


def movie(pck, offset):
    """The PSMF at offset: its header gives the stream offset and size (big endian)."""
    start, size = struct.unpack_from(">II", pck, offset + 8)
    assert pck[offset:offset + 4] == b"PSMF"
    return pck[offset:offset + start + size]


def pes_payloads(data):
    """[(offset, length)] of every video (0xE0) PES payload, in stream order."""
    out = []
    pos = struct.unpack_from(">I", data, 8)[0]
    while pos + 4 <= len(data):
        if data[pos:pos + 3] != b"\x00\x00\x01":
            raise ValueError(f"no start code at 0x{pos:x}")
        sid = data[pos + 3]
        if sid == 0xBA:  # pack header (MPEG-2): 14 bytes + stuffing
            pos += 14 + (data[pos + 13] & 7)
            continue
        if sid == 0xB9:  # program end
            break
        n = struct.unpack_from(">H", data, pos + 4)[0]
        if sid == 0xE0:
            hl = data[pos + 8]
            out.append((pos + 9 + hl, n - 3 - hl))
        pos += 6 + n
    return out


def es(data):
    return b"".join(data[o:o + n] for o, n in pes_payloads(data))


def nals(stream):
    """[(start of the start code, nal type)] in an Annex B stream."""
    return [(m.start(), stream[m.end()] & 31) for m in re.finditer(b"\x00?\x00\x00\x01", stream) if m.end() < len(stream)]


def access_units(stream):
    """Split at access unit delimiters (type 9)."""
    starts = [s for s, t in nals(stream) if t == 9]
    starts[0] = 0
    return [stream[a:b] for a, b in zip(starts, starts[1:] + [len(stream)])]


def is_key(au):
    return any(t == 5 for _, t in nals(au))


def pad(au, size):
    """au padded to exactly size bytes: filler NAL (00 00 01 0C FF.. 80) then zero bytes."""
    room = size - len(au)
    if room < 0:
        raise ValueError(f"frame {len(au)} > {size}")
    if room >= 6:
        return au + b"\x00\x00\x01\x0c" + b"\xff" * (room - 5) + b"\x80"
    return au + b"\x00" * room


def swap(data, new):
    """data with its video payload replaced by the access units in new, padded to the original frame sizes."""
    old = access_units(es(data))
    if [is_key(a) for a in old] != [is_key(a) for a in new]:
        raise ValueError(f"frames or keyframes differ: {len(new)} new, {len(old)} original")
    if over := [(i, len(n), len(o)) for i, (o, n) in enumerate(zip(old, new)) if len(n) > len(o)]:
        raise ValueError(f"{len(over)} frames too big (index, new, old): {over[:8]}")
    stream = b"".join(pad(n, len(o)) for o, n in zip(old, new))
    out, pos = bytearray(data), 0
    for o, n in pes_payloads(data):
        out[o:o + n] = stream[pos:pos + n]
        pos += n
    assert pos == len(stream) and len(out) == len(data)
    return bytes(out)


def main(cmd):
    pck = PCK.read_bytes()
    OUT.mkdir(parents=True, exist_ok=True)
    for offset, name in MOVIES.items():
        data = movie(pck, offset)
        stream = es(data)
        if cmd == "extract":
            (OUT / f"{name}.pmf").write_bytes(data)
            (OUT / f"{name}.264").write_bytes(stream)
        aus = access_units(stream)
        keys = [i for i, au in enumerate(aus) if is_key(au)]
        sizes = sorted(map(len, aus))
        print(name, hex(offset), len(data), f"{len(aus)} frames, {len(keys)} keyframes {keys[:6]}, bytes per frame "
              f"{sizes[0]}..{sizes[len(sizes) // 2]}..{sizes[-1]}, NALs {[t for _, t in nals(aus[0])]} "
              f"{[t for _, t in nals(aus[1])]}")


if __name__ == "__main__":
    main(*sys.argv[1:])
