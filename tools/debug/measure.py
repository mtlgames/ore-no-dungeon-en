"""Cold-boot marker tour. Run from the project root, no state or save dependencies."""
import argparse
import base64
import json
import sys

import warp

sys.path.insert(0, "tools")
import marker

OUT = marker.OUT
BUTTON = "6 circle;110 -"
ROUTES = {
    "title": [("title", "6 start;200 -")],
    "name_entry": [("keyboard", "300 -"), ("typed", BUTTON), ("confirm", "6 rtrigger;120 -")],
    "town": [("town", "300 -")],
    "shop": [("shop", "400 -"), ("choices", ";".join([BUTTON] * 4)),
             ("right", "6 right;60 -"), ("buy", "6 left;60 -;" + BUTTON),
             ("item", "6 down;100 -"), ("purchase", BUTTON), ("no", "6 right;55 -")],
    "storage": [("storage", "580 -")],
    "elder_house": [("elder", "400 -"), ("elder_menu", ";".join([BUTTON] * 11)),
                    ("tutorials", "6 right;30 -;" + BUTTON), ("index", BUTTON),
                    ("lesson", BUTTON), ("lesson2", BUTTON),
                    ("longlesson", "6 down;20 -;6 down;20 -;" + BUTTON)],
    "quest": [("quest_choices", "400 -;" + ";".join([BUTTON] * 12)),
              ("quest", BUTTON), ("accept", BUTTON), ("request", BUTTON)],
    "dungeon": [("hud", "900 -"), ("menu", "6 triangle;90 -"), ("bag", BUTTON),
                ("status", "6 cross;60 -;6 down;30 -;" + BUTTON),
                ("goal", "6 cross;60 -;6 down;30 -;" + BUTTON),
                ("options", "6 cross;60 -;6 down;30 -;" + BUTTON)],
    "dungeon_select": [("dungeons", "300 -"), ("select", BUTTON)],
    "own_dungeon": [("own", "300 -"), ("generate", BUTTON), ("edit", BUTTON), ("place", BUTTON)],
    "save_load": [("save", "300 -"), ("saving", BUTTON)],
    "equip": [("equip", "60 -"), ("stock", "6 rtrigger;45 -")],
}


def write(g, address, data):
    g.run.ws.call("memory.write", address=address, base64=base64.b64encode(data).decode())


def capture(g, name, route):
    g.step(route)
    if name == "storage":
        sprite = g.read32(warp.BASE + 0xB7618)
        assert g.read32(sprite + 12) == 1024
    print(name, g.scene(), flush=True)
    path = g.run.shot(f"../{name}.png")
    if warp.psp.blank(path):
        raise ValueError(f"blank: {name}")


def tour(scene):
    g = warp.Game(str(marker.ISO), str(OUT / scene))
    try:
        if scene == "warning":
            g.go("save_load")
            g.step("300 -")
            # Take the original low-space branch in the savedata scene, after its utility check.
            assert g.read32(warp.BASE + 0x7F38) == 0x10800005
            g.write32(warp.BASE + 0x7F38, 0x10000005)
            g.write32(warp.BASE + 0x7F04, 0x00002021)
            assert g.warp("scene18")
            g.write32(g.read32(g.read32(warp.MANAGER)) + 0x20, 2)
            g.write32(warp.BASE + 0x7EF4, 0)
            capture(g, "warning", "100 -")
            return
        if scene == "glyphs":
            g.go("town")
            g.step("100 -")
            buf = warp.BASE + 0xBC6F0 - 0x80 + 100
            ids = json.loads((OUT / "index.json").read_text())
            page = "[0ABB74] " + "1234567890"*5 + "ABCDEFGHX"
            tests = {
                "ascii0": marker.latin.encode(bytes(range(32, 80)).decode()) + b"  A  Be",
                "ascii1": marker.latin.encode(bytes(range(80, 127)).decode()) + b"  A  Be",
                "page": marker.encode(page + "{n}" + page + "{e}"),
                "variables": marker.encode("{p} met {m}!{n}Check {i} now.{e}"),
                "riddle": g.run.ws.mem(warp.BASE + ids["0DF554"], 128).split(b"\0")[0],
            }
            for name, raw in tests.items():
                write(g, buf, raw + b"\0")
                variables = g.read32(warp.BASE + 0xB760C)
                for slot, key in [(2, "0C1C90"), (3, "0DEC08")]:
                    g.write32(variables + slot * 32, warp.BASE + ids[key])
                g.write32(warp.GREETING_PTR, buf)
                assert g.warp("elder_house")
                capture(g, name, "470 -")
                assert g.warp("town")
                g.step("100 -")
            return
        if scene in ("elder_house", "quest", "shop"):
            g.go("title")
            # Reduce each introductory page to its ID to give the same advance
            # timing on the dialogue stress build and the short marker build.
            for i in (range(1, 5) if scene == "shop" else range(17, 28)):
                addr = g.read32(warp.BASE + 0xDB76C + 20*i)
                assert 0x08800000 <= addr < 0x0a000000
                write(g, addr + 8, b"e\0")
            assert g.warp("shop" if scene == "shop" else "elder_house")
        else:
            g.go({"equip": "town"}.get(scene, scene))
        if scene == "equip":
            g.step("400 -")
            for window, item in [(0x5AAB8, 1), (0x5AB50, 3)]:
                ptr = g.read32(warp.BASE + 0xE58C0 + window + 0x80)
                assert 0x08800000 <= ptr < 0x0a000000
                g.write32(ptr, item)
            stock = g.read32(warp.BASE + 0xE58C0 + 0x5A6D8 + 0x8c)
            assert 0x08800000 <= stock < 0x0a000000
            for i in range(3):
                write(g, stock + 6*i, bytes([3, 0]))
        for name, route in ROUTES[scene]:
            capture(g, name, route)
    finally:
        g.run.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scenes", nargs="*")
    for scene in ap.parse_args().scenes or ["glyphs", "warning", *ROUTES]:
        tour(scene)
