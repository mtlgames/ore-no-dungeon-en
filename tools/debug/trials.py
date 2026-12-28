"""Start each dungeon's clear sequence for release playtests. See docs/re/scenes.md.

    python -X utf8 tools/debug/trials.py [--lang jp] [--repeat]
    python -X utf8 tools/debug/trials.py --play    advance through the dialogue and rewards
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, "tools")
import tour
from show import PLAYER, Show


def play(game, obj, out, index):
    """Only Circle, with time for typing. Stop before a press could skip the ending."""
    for turn in range(24):
        game.run.shot(f"trial{index + 1}_{turn:02d}.png")
        if game.read32(obj + 0x7C214) >= 10:
            game.run.save_state(str(out / f"after{index + 1}.ppst"))
            print(f"Trial {index + 1} finished in {turn} presses", flush=True)
            return
        game.step("6 circle;150 -")
    raise RuntimeError(f"trial {index + 1} did not finish")


def starts(lang, repeat, advance):
    tour.boot(lang, "dungeon")
    out = Path("work/states/trials") / lang / ("repeat" if repeat else "clear")
    out.mkdir(parents=True, exist_ok=True)
    state = str(tour.state(lang, "dungeon").resolve())
    game = Show(str(tour.DISCS[lang]), str(out), {}, state)
    try:
        obj = game.dungeon_windows()[0] - 0x7C268
        for index in range(6):
            if index:
                game.ws.call("game.state.load", path=state, wait=True)
                game.sync()
            game.write32(PLAYER + 0x44, index)
            # The reward depends on the current five-floor group, even on a forced clear.
            floor = game.read32(tour.BASE + 0xE2828 + index * 48 + 0x28)
            if not 1 <= floor <= 100:
                raise ValueError(f"invalid final floor {floor}")
            game.write32(PLAYER + 0x48, floor)
            game.write32(PLAYER + 0x58, (2 << index) - 1)
            game.write32(PLAYER + 0x2FC, ((2 if repeat else 1) << index) - 1)
            game.call(0x130DC, obj)  # initialize the normal dungeon-clear handler
            for _ in range(15):
                game.step("100 -")
                if game.read32(obj + 0x7C214) == 5:
                    break
            game.step("150 -")
            print(game.run.shot(f"{index + 1}.png"), flush=True)
            if game.read32(obj + 8) != 14 or game.read32(obj + 0x7C214) != 5:
                raise RuntimeError(f"trial {index + 1} stopped at {game.read32(obj + 8)}/{game.read32(obj + 0x7C214)}")
            game.run.save_state(str(out / f"{index + 1}.ppst"))
            if advance:
                play(game, obj, out, index)
    finally:
        game.run.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("en", "jp"), default="en")
    parser.add_argument("--repeat", action="store_true")
    parser.add_argument("--play", action="store_true")
    args = parser.parse_args()
    starts(args.lang, args.repeat, args.play)
