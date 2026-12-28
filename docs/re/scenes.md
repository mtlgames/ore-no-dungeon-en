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

## Leftover developer menu (not used)
- `CSClimaxMenu` (0x5a678: Kurokawa / Nanaumi / Iwatani) and test screens (0x487cc: Model Viewer, MsgWin Test, Font
  Test...). Nothing constructs the menu (no caller of 0x5a5e8).

## Tools
`tools/mips.py dis|xref|calls ADDR` (capstone; REA has no MIPS provider on Windows).
