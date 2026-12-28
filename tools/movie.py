"""English captions in the story movies: script/movie_lines.tsv + movie_cues.tsv -> work/movies/en/<id>.264.

    python -X utf8 tools/movie.py [ID ..]        re-encode the movies (a few minutes each)
    python -X utf8 tools/movie.py check          every stored stream fits its PMF and matches the captions it was made from
    python -X utf8 tools/movie.py sheet ID OUT.png [FRAME ..]    original beside English

Per cue the Japanese line is taken off the frame (black, or inpainted during a fade, or a clean plate over artwork) and
the English is wiped in at the same pace and leaves with it. x264 then runs with the original keyframes, raising the
quantiser frame by frame until each frame fits the original's bytes, so `pmf.swap` leaves the container untouched.
Needs `tools/pmf.py extract` first.
"""
import hashlib
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import captions  # noqa: E402
import pmf  # noqa: E402

W, H, BAND = captions.W, captions.H, captions.BAND
OUT = ROOT / "work/movies/en"  # the game's own footage: rebuilt from the disc, never committed
FONT = ROOT / "fonts/LiberationSans-Regular.ttf"
SIZES = {"e5": 42, "o20": 22}  # everything else is 16 px
PLATE = {"e5": -1, "o20": -3}  # clean frame, relative to the cue's start
RIGHT = 474
WHITE = 255  # the movies are full range (yuvj420p)


def rows(path):
    head, *body = [line.split("\t") for line in (ROOT / path).read_text(encoding="utf-8").splitlines()]
    return [dict(zip(head, r, strict=True)) for r in body]


def cues(name):
    text = {r["key"]: r["en"] for r in rows("script/movie_lines.tsv")}
    return [{**{k: int(r[k]) for k in ("start", "full", "end", "x", "base")}, "key": r["key"], "en": text[r["key"]]}
            for r in rows("script/movie_cues.tsv") if r["movie"] == name]


def lettering(cue):
    """Alpha (0..1) of the finished English line, frame sized, and its x range."""
    font = ImageFont.truetype(str(FONT), SIZES.get(cue["key"], 16))
    im = Image.new("L", (W, H))
    ImageDraw.Draw(im).text((cue["x"], cue["base"]), cue["en"], font=font, fill=255, anchor="ls")
    x1 = cue["x"] + font.getlength(cue["en"])
    if x1 > RIGHT:
        raise ValueError(f"{cue['key']}: line ends at x {x1:.0f}, limit {RIGHT}")
    return np.asarray(im, np.float32) / 255, cue["x"], int(x1) + 2


def shift(a, dy):
    out = np.zeros_like(a)
    out[dy:] = a[:H - dy]
    return out


def slide(y, ref):
    """How far the picture has been pushed down (a new shot slides in from the top); None once it is gone."""
    score = [np.abs(y[100 + d:256, 40:280].astype(int) - ref[100:256 - d, 40:280]).mean() for d in range(120)]
    best = int(np.argmin(score))
    return best if score[best] < 12 else None


def draw(name, yuv, sizes):
    """Writes the English into yuv (frames, H * 3 / 2, W) in place; returns the changed frame numbers.
    sizes: the original bytes per frame."""
    changed = set()
    todo = cues(name)
    # the complete Japanese lines: a closing dash is still being drawn up to 10 frames after "full"
    finished = {c["full"]: yuv[c["full"]:c["full"] + 1 if c["key"] in PLATE else min(c["full"] + 20, c["end"]), :H].max(0)
                for c in todo}
    noise = np.random.default_rng(1).random((H // 2, W // 2)).repeat(2, 0).repeat(2, 1)
    for i, cue in enumerate(todo):
        size = SIZES.get(cue["key"], 16)
        alpha, x0, x1 = lettering(cue)
        # these rows never reach the next line's, 20 px below
        top, bottom = (cue["base"] - 14, cue["base"] + 4) if size == 16 else (cue["base"] - size, cue["base"] + size // 3)
        full = finished[cue["full"]]
        ink = np.zeros((H, W), bool)
        ink[top:bottom] = full[top:bottom] > 60
        plate = None
        if cue["key"] in PLATE:
            plate = yuv[cue["start"] + PLATE[cue["key"]]].copy()
            ink &= full.astype(int) - plate[:H] > 25
        grown = cv2.dilate(ink.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        core = ink & (full > 200)
        level = None
        # the wipe advances with the bytes each frame has to spare (an unchanged frame takes about 25)
        room = np.maximum(np.array(sizes[cue["start"]:cue["full"] + 1], float) - 25, 1)
        room = np.minimum(room, 3 * np.median(room))  # a keyframe's size says nothing about the wipe
        stop =min([c["start"] for c in todo[i + 1:] if c["base"] == cue["base"]] + [len(yuv), cue["end"] + 60])
        # the first few pixels of a line come before its start, but never while the line before it still shows
        first = max([cue["start"] - 4, 0] + [min(c["end"], cue["start"]) for c in todo[:i] if c["base"] == cue["base"]])
        for t in range(first, stop):
            y, uv = yuv[t, :H], yuv[t, H:].reshape(2, H // 2, W // 2)
            if t < cue["start"] and y[grown].max() < 40:
                continue
            before = y.copy()
            shown, light = alpha.copy(), 1.0
            if t < cue["full"]:
                shown[:, x0 + int((x1 - x0) * room[:max(t - cue["start"] + 1, 0)].sum() / room.sum()):] = 0
            if plate is not None:
                dy = slide(y, full) if cue["key"] == "o20" and t > cue["full"] else 0
                if dy is None:
                    break
                clean, mask, shown = shift(plate[:H], dy), shift(grown, dy), shift(shown, dy)
                # rows a new shot already covers: the plate is black at the left edge, the shot is not
                covered = np.abs(y[:, :16].astype(int) - clean[:, :16]).mean(1) > 20
                covered[259:] = True  # the picture ends here
                if cue["key"] == "e5" and t > cue["full"]:  # a black bar follows this wipe down: see where the ink is gone
                    gone = [r for r in range(top, bottom) if core[r].any() and y[r][core[r]].mean() < 120]
                    covered[:max(gone, default=-1) + 1] = True
                if covered[top + dy:bottom + dy].all():
                    break
                mask[covered], shown[covered] = False, 0
                y[mask] = clean[mask]
                if dy == 0:
                    half = mask.reshape(H // 2, 2, W // 2, 2).any((1, 3))
                    uv[:, half] = plate[H:].reshape(2, H // 2, W // 2)[:, half]
            else:
                if np.percentile(y[top:bottom][~grown[top:bottom]], 98) <= 8:  # black band
                    now = float(y[core].mean())
                    y[top:bottom] = 0
                    uv[:, top // 2:(bottom + 1) // 2] = 128
                else:  # a fade
                    clean = cv2.inpaint(y.copy(), grown.astype(np.uint8), 4, cv2.INPAINT_TELEA)
                    now = float(y[core].mean()) - float(clean[core].mean())
                    y[grown] = clean[grown]
                if t == cue["full"]:
                    level = now
                if t > cue["full"]:
                    light = min(max(now / level, 0), 1)
                    light = 0 if light < 0.03 else light
            if cue["key"] in ("o8", "e12") and t > cue["end"] - 45:
                shown = shown * (noise < light)  # this shot dissolves in blocks
                light = min(light * 2, 1.0)
            a = shown * light
            y[:] = np.clip(y * (1 - a) + WHITE * a + 0.5, 0, 255).astype(np.uint8)
            if (before != y).any():
                changed.add(t)
            if t >= cue["end"] and light == 0:
                break
    return changed


def x264(yuv, qps):
    """Encode one GOP with a forced quantiser per frame; returns access units without SEI."""
    zones = "/".join(f"{i},{i},q={q}" for i, q in enumerate(qps))  # x264 ignores frame 0's, so -qp sets that one
    params = ("ipratio=1:keyint=infinite:scenecut=0:bframes=0:ref=1:aud=1:repeat-headers=1:slices=1:threads=1:rc-lookahead=0:"
              # deblocking alters the first frame after a keyframe, which often has no bytes for it
              f"no-deblock=1:mbtree=0:aq-mode=0:weightp=0:zones={zones}")
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuvj420p", "-s", f"{W}x{H}", "-r", "30000/1001",
                        "-i", "-", "-c:v", "libx264", "-preset", "medium", "-profile:v", "main", "-level", "2.1", "-qp", str(qps[0]),
                        "-x264-params", params, "-f", "h264", "-"], input=yuv.tobytes(), stdout=subprocess.PIPE, check=True)
    out = []
    for au in pmf.access_units(p.stdout):
        marks = pmf.nals(au)
        ends = [s for s, _ in marks[1:]] + [len(au)]
        out.append(b"".join(au[s:e] for (s, kind), e in zip(marks, ends) if kind != 6))
    return out


def encode(yuv, limits, label):
    """One GOP: its frames as access units no bigger than limits, their quantisers and the frames that lag behind.
    A frame still too big at a coarse quantiser takes only the leftmost part of its change (the wipe runs left to
    right) and shows the frame before it for the rest; the next ones catch up."""
    # 17: at 16 the patch carried 16.8 MB of its own, over patchaudit.py's 16
    shown, qps, share = yuv.copy(), [17] * len(yuv), np.ones(len(yuv))
    step = np.abs(np.diff(yuv.astype(np.int16), axis=0)) > 6
    moving = np.concatenate([[False], step[:, :BAND].any(1).mean(1) > 0.5])  # a picture must not tear: squeeze it instead
    for _ in range(150):
        aus = x264(shown, qps)
        assert len(aus) == len(yuv), (label, len(aus), len(yuv))
        over = [i for i, (a, m) in enumerate(zip(aus, limits)) if len(a) > m]
        if not over:
            return aus, qps, [i for i in range(len(yuv)) if (np.abs(shown[i].astype(int) - yuv[i]) > 60).any()]
        for i in over:
            if qps[i] >= (51 if moving[i] else 34) and i:
                share[i] *= 0 if moving[i] or share[i] < 0.02 else min(0.9, 0.9 * limits[i] / len(aus[i]))
                if not share[i]:
                    qps[i] = 51  # a repeated frame: nothing worth refining
            else:
                qps[i] = min(51, qps[i] + max(2, int(6 * np.log2(len(aus[i]) / limits[i]))))
        for i in range(1, len(yuv)):
            shown[i] = yuv[i]
            if share[i] < 1:
                columns = np.cumsum((np.abs(yuv[i, :H].astype(int) - shown[i - 1, :H]) > 6).any(0))
                x = int(np.searchsorted(columns, share[i] * columns[-1], "right")) // 2 * 2 if share[i] else 0
                shown[i, :H, x:] = shown[i - 1, :H, x:]
                shown[i, H:].reshape(2, H // 2, -1)[:, :, x // 2:] = shown[i - 1, H:].reshape(2, H // 2, -1)[:, :, x // 2:]
    raise ValueError(f"{label}: frames {[(i, len(aus[i]), limits[i]) for i in over][:6]} do not fit")


def source(name):
    return hashlib.sha1((repr(cues(name)) + repr((SIZES, FONT.name))).encode()).hexdigest()


def build(name):
    old = pmf.access_units((captions.DIR / f"{name}.264").read_bytes())
    yuv = np.stack(list(captions.frames(captions.DIR / f"{name}.264", "yuvj420p"))).reshape(-1, H * 3 // 2, W).copy()
    assert len(yuv) == len(old)
    changed = draw(name, yuv, [len(a) for a in old])
    keys = [i for i, a in enumerate(old) if pmf.is_key(a)] + [len(old)]
    new, kept, worst, held = [], 0, [], []
    gops = list(zip(keys, keys[1:]))
    with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as pool:  # half the cores: the machine is shared
        jobs = [pool.submit(encode, yuv[a:b], [len(x) for x in old[a:b]], f"{name} frames {a}-{b}")
                if changed & set(range(a, b)) else None for a, b in gops]
        for (a, b), job in zip(gops, jobs):
            if job is None:
                new += old[a:b]
                kept += 1
                continue
            aus, qps, late = job.result()
            held += [a + i for i in late]
            worst.append((max(qps), a + qps.index(max(qps))))
            new += aus
    pmf.swap((captions.DIR / f"{name}.pmf").read_bytes(), new)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.264").write_bytes(b"".join(new))
    (OUT / f"{name}.sha1").write_text(source(name) + "\n", encoding="utf-8")
    print(f"{name}: {len(new)} frames, {len(changed)} changed, {kept}/{len(keys) - 1} GOPs kept, "
          f"highest qp (qp, frame) {sorted(worst)[-5:]}, {len(held)} frames lag {held}")


def check():
    names = sorted({r["movie"] for r in rows("script/movie_cues.tsv")})
    for name in names:
        if (OUT / f"{name}.sha1").read_text(encoding="utf-8").strip() != source(name):
            raise SystemExit(f"{name}: captions changed since {name}.264 was made; run tools/movie.py {name}")
        pmf.swap((captions.DIR / f"{name}.pmf").read_bytes(), pmf.access_units((OUT / f"{name}.264").read_bytes()))
    print(f"{len(names)} movies fit their containers")


def sheet(name, out, *numbers):
    want = [int(n) for n in numbers] or [c["end"] - 2 for c in cues(name)]
    pictures = []
    for path in (captions.DIR / f"{name}.264", OUT / f"{name}.264"):
        found = {i: f.reshape(H, W) for i, f in enumerate(captions.frames(path)) if i in want}
        pictures.append([found[n] for n in want])
    Image.fromarray(np.vstack([np.hstack(pair) for pair in zip(*pictures)])).save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["check"]:
        check()
    elif args[:1] == ["sheet"]:
        sheet(*args[1:])
    else:
        for movie in args or ["8e", "8f", "91", "92", "93"]:
            build(movie)
