"""Map source fields to their actual layouts, including shared names."""
import re
from pathlib import Path

BOXES = Path("docs/boxes.tsv")


def limits():
    result = {}
    for line in BOXES.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        name, wrap, width, shot, lines, note = line.split("\t")
        unit = 12 if name.startswith("save_") else 6
        assert name not in result and note
        result[name] = (int(width) // (unit if wrap == "px" else 1), int(lines))
    return result


def group(r):
    key, name, jp = r["id"], r["box"], r["jp"]
    if name == "menu":
        for end, field in [
            ("0B0D94", "town_tag"), ("0B0DC4", "digit"), ("0B0E08", "town_tag"),
            ("0B0E14", "empty_slot"), ("0B0E94", "equipment"), ("0B0EB8", "dungeon_menu"),
            ("0B0EDC", "own_menu"), ("0B0EF0", "panel_title"), ("0B0F44", "status"),
            ("0B0F50", "panel_title"), ("0B0F84", "option_name"), ("0B0F90", "status"),
            ("0B1038", "own_menu"), ("0B1178", "floor_range"), ("0B11A0", "record"),
            ("0B11A8", "own_label"),
            ("0B11CC", "own_stat"), ("0B120C", "own_label"), ("0B121C", "dialogue"),
            ("0B169C", "player"),
        ]:
            if key <= end:
                return field
        raise ValueError(key)
    if name == "messages":
        if "{q}" in jp:
            return "choice"
        return "popup" if key >= "0B16AC" else "dialogue"
    if name == "name_entry":
        return "name_heading" if key == "08E838" else "name_action"
    if name == "tutorial_index" and key < "0B12DC":
        return "tutorial_category"
    if name == "shop" and key == "090150":
        return "currency"
    if name == "save_prompt":
        return "answer" if key == "08FE50" else "popup"
    if name == "options":
        return "toggle" if key != "090034" else "option_name"
    return {"item_prompt": "buttons", "town_dialogue": "dialogue", "elder_dialogue": "dialogue",
            "default_name": "player"}.get(name, name)


def visible(text):
    """Expand variable reservations. Treat each choice as an independent column."""
    text = text.partition("{e}")[0]
    sizes = dict(p=12, y=12, i=20, m=16, s=20, a=10, g=36, h=36, d=7, f=4)
    chars = {"n": "\n", "lf": "\n", "e": "", "sep": "\n", "q": "", "ask": "Yes     No"}
    chars.update({c: "W" * count for c, count in sizes.items()})
    return re.sub(r"\{([a-z]+)\}", lambda m: chars[m[1]], text).rstrip("\n")
