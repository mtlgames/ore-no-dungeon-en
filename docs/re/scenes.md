# Scenes, warping, movies (BOOT.BIN, vaddr; PPSSPP load address 0x08804000)

## Scene manager (verified: warps run)
- Global pointer at 0x13d624 (.bss) to the "emenu" object (`emenu.cpp`, ctor work at 0x8be4). `lui`/`lw` values that
  point into .bss are relative to the second segment (+0xe58c0).
- emenu +0 current scene, +4 previous, +8 requested scene; +0xc..+0x50 one object per scene (names in
  `tools/debug/warp.py` SCENES). Each frame (0x89f4): when the current scene's state byte (+0x18) is -1 and +8 != 0,
  the manager switches. So a warp writes +8 and sets +0x18 = 0xff.
- scene18 (0x76b0) handles the PSP savedata utility. Enter via Save in save_load. State +0x20 = 2 runs the
  free-space check (0x7edc), 1 waits for the response to the warning. See `tools/debug/measure.py warning`.
  scene24 (0x9970) returns to the logo movie and remains unidentified.

## Movies
- File table at 0xb5e24, 8 bytes per id (offset into data.pck, size). Ids 0x8e..0x93 are the six PSMF movies.
- The movie scene 0x1c plays the id in the instruction at 0xb728 (`ori a1, zero, 0x91`), blocking.
- Warping out of the title leaves its audio stream open and the movie ends at once, so movies are reached through
  New Game with that instruction patched.

## Dialogue
- Dialogue strings are reached through data pointers (e.g. elder greeting 0xabaf4 from pointer 0xdb8c0). The string
  viewer repoints that one and re-enters the elder's house.

## Forcing any message, item or menu (tools/debug/show.py, tools/tour.py)
- `Show.call` stops at the per-frame window update (0x387b0) and runs another function of the game in its place.
- 0x37e60(window, number, 2) opens a message. Two windows live in every scene: the bar at .bss 0x5a2b0 (mode 0, numbers
  index the lists at 0xde538) and the blue popup at 0x5a3d8 (mode 1, numbers index the 20-byte records at 0xe1d20). The
  dungeon has its own bar, popup and tablet (mode 3) inside its object; `dungeon_windows` finds them.
- Substitutions ({p} {i} {m} {s} {d} ..) are string pointers in the table at .bss 0x5a590, 32 bytes apart.
- Save data in memory: .bss 0x57d68 (name; +0x10 level, +0x14 EXP, +0x28 and +0x2c HP, +0x58 cleared dungeons, +0x5c
  gold, +0x2f4 quest). 0x5064(item, place) adds an item: place 0 bag, 1 storage, 2 stock.
- Save data +0x2dd counts storage upgrades; 5 is SOLD OUT. The savedata errors come from one error code: the free-space
  check's `addiu` at 0x7f58 hands it to 0x7c38, which picks the text (codes in `tour.py` warnings).
- Material editor: in the plate list, Circle twice on a placed Plate, then Place Materials (`tour.py` plates).
- Dungeon ailments and floor effects: see the status tags in [graphics.md](graphics.md).
- `tour.py` runs its cases from saved states made on the same disc (`work/states/tour/`), so a new build boots five
  scenes again; many cases share one emulator (`game.state.load`), because each new emulator waits for a slot.

## Judge and dungeon rewards

`python -X utf8 tools/debug/trials.py --play` starts from the current English dungeon tour state. It saves each trial
to `work/states/trials/en/clear/1.ppst` through `6.ppst`, presses Circle through the dialogue and saves the transitions
as `after1.ppst` through `after6.ppst`. Omit `--play` to make only the starting states. Use `--lang jp` for comparison.

The dungeon object starts 0x7c268 bytes before its message bar. Calling 0x130dc starts its clear routine at 0x14dc8
(object +8 = 14, +0x7c214 = 5 for the first dialogue). Player +0x44 selects the dungeon, +0x48 the floor, +0x58
the unlocked dungeons, and +0x2fc the completed ones. The helper sets these fields and leaves the dungeon map alone.
The reward lookup at 0x24c1c uses the five-floor group. Using the first floor always gave a Mini Healing Bun.
Read the final floor from 0xe2828 + 48 × dungeon + 0x28 to get the correct Material Plate.

An active monster attack can hold the camera at 14/1 on a forced clear. For the late trials in this run,
we set both HP fields to 500 and entered the dialogue at substate 4, after the camera move. The game
still chooses the lines and reward and handles the Circle presses. To reproduce with the current build,
run the following from the project root in Python. It writes to `work/states/trials/en/judge`.

```python
import sys
from pathlib import Path
sys.path[:0] = ["tools", "tools/debug"]
import tour, trials, show

tour.boot("en", "dungeon")
state = str(tour.state("en", "dungeon").resolve())
out = Path("work/states/trials/en/judge")
out.mkdir(parents=True, exist_ok=True)
game = show.Show(str(tour.DISCS["en"]), str(out), {}, state)
try:
    obj = game.dungeon_windows()[0] - 0x7C268
    for i in range(3, 6):
        if i > 3:
            game.ws.call("game.state.load", path=state, wait=True)
            game.sync()
        floor = game.read32(tour.BASE + 0xE2828 + i * 48 + 0x28)
        for field, value in [(0x28, 500), (0x2C, 500), (0x44, i), (0x48, floor),
                             (0x58, (2 << i) - 1), (0x2FC, (1 << i) - 1)]:
            game.write32(show.PLAYER + field, value)
        game.call(0x130DC, obj, frames=30)  # let the clear routine initialize before setting the substate
        assert game.read32(obj + 8) == 14
        game.write32(obj + 0x7C214, 4)
        game.step("180 -")
        assert game.read32(obj + 0x7C214) == 5
        game.run.save_state(str(out / f"{i + 1}.ppst"))
        trials.play(game, obj, out, i)
finally:
    game.run.close()
```

## Leftover developer menu (not used)
- `CSClimaxMenu` (0x5a678: Kurokawa / Nanaumi / Iwatani) and test screens (0x487cc: Model Viewer, MsgWin Test, Font
  Test...). Nothing constructs the menu (no caller of 0x5a5e8).

## Tools
`tools/mips.py dis|xref|calls ADDR` (capstone; REA has no MIPS provider on Windows).
