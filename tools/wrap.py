"""Break authored English to each entry's box: id<TAB>paragraph rows in, the same rows with {n} breaks out.
    python -X utf8 tools/wrap.py IN.tsv OUT.tsv     then `batches.py fix OUT.tsv`
<sp> is a space at the end of a row, which file-edit tools drop. Breaks already in a row stay; every part between them is wrapped on its own, a two-line page evenly."""
import re
import sys
import textwrap
from pathlib import Path

import batches
import windows


def visible(text):
    return len(windows.visible(text))


def wrap(entry, text):
    group, width, height = batches.boxes(entry)[0]
    if "{q}" in text or "{lf}" in text.partition("{e}")[0] or group == "metadata" or height == 1 and group not in ("dialogue", "popup"):
        return text
    out = []
    for part in text.split("{n}"):
        body, end = re.fullmatch(r"(.*?)((?:\{e\}.*)?)", part, re.S).groups()
        lead = body[:len(body) - len(body.lstrip())]
        words, rows = body.split(), None
        if height == 2 and visible(body) > width:
            fits = [(max(map(visible, pair)), pair) for i in range(1, len(words))
                    if max(map(visible, pair := (" ".join(words[:i]), " ".join(words[i:])))) <= width]
            rows = min(fits)[1] if fits else None
        if rows is None:
            # variables count at their longest: swap each for a block of that width while wrapping
            names, blocks = [], body.strip()
            for m in re.findall(r"\{[a-z]+\}", body):
                names.append(m)
                blocks = blocks.replace(m, chr(0xE000 + len(names)) * max(1, visible(m)), 1)
            rows = textwrap.wrap(blocks, width - len(lead), break_on_hyphens=False) or [""]
            rows = [re.sub("([\ue001-\uf8ff])\\1*", lambda m: names[ord(m[1]) - 0xE001], r) for r in rows]
        out.append("{n}".join(lead + r for r in rows) + end)
    return "{n}".join(out)


def main(source, target):
    entries = batches.index()
    rows = batches.read_tsv(Path(source))
    if unknown := [r[0] for r in rows if r[0] not in entries or len(r) != 2]:
        sys.exit(f"bad rows: {unknown}")
    Path(target).write_text("".join(f"{i}\t{wrap(entries[i], en).replace('<sp>', ' ')}\n" for i, en in rows), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
