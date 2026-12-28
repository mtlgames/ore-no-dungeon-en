# Bugs

The three reports below came from the first 1.0 candidate. The final candidate differs only in one tablet
and five lesson strings. The menu, weapon descriptions and opening movie are unchanged.

## 2026-12-28 playtest - ore-no-dungeon_en.iso sha1 3f9d02a4c4d0
Evidence: `work/playtest/dungeon-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] Step 0006–0007, Options help omits Zoom. Waived because both discs describe the sound settings in
  the summary and show Zoom as a separate row with its own help. See `work/qa/cover/{jp,en}/pause/16d.png`
  and `17o.png`.

## 2026-12-28 playtest - ore-no-dungeon_en.iso sha1 3f9d02a4c4d0
Evidence: `work/playtest/town-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] Step 0006, Maydia calls Cudgel an axe and Gladius a spear. Waived because the original class descriptions
  explicitly say 斧 and 槍 for 棍棒 and グラディウス. See item records 230 and 270 in the name and help tables.
  The Japanese replay reached the purchase prompt earlier, so the paired source records settle the comparison.

## 2026-12-28 playtest - ore-no-dungeon_en.iso sha1 3f9d02a4c4d0
Evidence: `work/playtest/intro-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] Step 0004, opening movie o13. Waived the suggested “What's so cool about you?” to keep the boy's
  deadpan repetition of Dankichi's exact boast, “cool guy”. This exchange is the boy's voice example in
  `docs/style-reference.md`.

The original replay also shows the brief black rectangle above the arch at frame 2952 and the immediate
transition from the first caption to the next. See `work/qa/intro-original/compare.png`.

## Playtest coverage

The opening run reached the false Game Over and the Judge's court. In town the tester read Maydia's greeting,
tried to expand storage without enough gold and opened the buy and sell menus. The dungeon tester checked
the inventory, status, quest and options screens, then moved through the first floor.

On the final disc (`3da1fb4670b3`), the Elder's Home run reached Sabrina's explanation of quest difficulty
at `work/playtest/elder/0002.ppst`. The tester also checked the changed riddle in `tablets/riddle_57.png`.
Several play.py calls timed out waiting for shared slots. The screen tour covers the quest list, lessons and
tablets. The testers did not solve the riddle in play, finish a purchase or play every floor.

The six Judge conversations were played from dungeon-clear checkpoints. The first three ran on the first
candidate (`work/states/trials/en/clear`), the last three on the final candidate (`work/states/trials/en/judge`).
In order, the runs took 10, 17, 16, 16, 11 and 14 Circle presses. The last led into the ending movie.
The [checkpoint notes](re/scenes.md) explain the camera shortcut used for trials 4–6.
