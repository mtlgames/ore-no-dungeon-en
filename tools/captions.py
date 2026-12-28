"""Find the captions burned into the movies: each page of white text in the black areas, with its frames.
    python -X utf8 tools/captions.py [ID ..]     work/movies/<id>.pages.tsv (start, full, end) and page sheets
Needs `tools/pmf.py extract` first."""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

DIR = Path("work/movies")
W, H, BAND = 480, 272, 213  # the caption band starts below the picture


def frames(path, fmt="gray"):
    """Decoded frames as arrays, in display order."""
    n = W * H if fmt == "gray" else W * H * 3 // 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt",
                          fmt, "-"], stdout=subprocess.PIPE)
    while len(raw := p.stdout.read(n)) == n:
        yield np.frombuffer(raw, np.uint8)
    p.stdout.close()
    if p.wait():
        raise RuntimeError(f"ffmpeg failed on {path}")


def pages(gray, top):
    """[start, full, end) of each page whose white text sits below row top."""
    ink = gray[:, top:] > 150
    count = ink.reshape(len(ink), -1).sum(1)
    out, start, best = [], None, 0
    for t, n in enumerate(count):
        lost = start is not None and (n < 8 or (ink[best] & ~ink[t]).sum() > 0.3 * count[best])
        if lost:
            out.append((start, best, t))
            start = None
        if start is None and n >= 8:
            start = best = t
        elif start is not None and n > count[best] + 3:
            best = t
    if start is not None:
        out.append((start, best, len(count)))
    return [p for p in out if p[2] - p[0] >= 10]  # shorter ones are fades


def main(names):
    for name in names:
        gray = np.stack(list(frames(DIR / f"{name}.264"))).reshape(-1, H, W)
        found = [("band", *p) for p in pages(gray, BAND)]
        (DIR / f"{name}.pages.tsv").write_text("".join("\t".join(map(str, p)) + "\n" for p in found), encoding="utf-8")
        for n in range(0, len(found), 14):
            part = found[n:n + 14]
            sheet = Image.new("L", (W * 2 + 120, 64 * 14))
            draw = ImageDraw.Draw(sheet)
            for y, (_, a, full, b) in enumerate(part):
                sheet.paste(Image.fromarray(gray[b - 1 if b > full else full][208:]).resize((W * 2, 128)).crop((0, 0, 960, 128)).resize((960, 64)), (120, 64 * y))
                draw.text((2, 64 * y + 20), f"{n + y} {a}-{full}-{b}", fill=255)
            sheet.save(DIR / f"{name}.pages{n // 14}.png")
        print(name, len(gray), "frames", len(found), "pages")


if __name__ == "__main__":
    main(sys.argv[1:] or ["8e", "8f", "91", "92", "93"])
