# Visual-QA reviewer brief - Ore no Dungeon (PSP, 480x272)

You review contact sheets from the English build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- The sheets, listed as `id<TAB>path`. Read every sheet; none may be skipped. `glossary.md` has the names.
- In every sheet but `items*`, each row is one screen: English on the left, the original Japanese on the right, at 2x.
  `items*` sheets are English only: each tile shows one item's stock label with its number, its name in both hands, its help line.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter: `issue` "unreadable at sheet scale".
- When something looks wrong, look at the Japanese beside it. If the original does the same: `ok`, with a note.

## Judge
An `issue` is any of:
- Japanese still visible on the English side;
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box on the English side where the Japanese side has text;
- a cursor or icon covering a letter; two choices joined on one line or under one cursor; text left over from the
  previous screen; a list line cut at a page edge; Japanese pixels left beside English;
- a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink or mid-turn;
- anything the Japanese side does too, such as the HP and POW numbers touching the top edge of the screen;
- the two sides showing different characters' poses, monsters, treasure on the minimap, room views or random quests;
- the title logo in Japanese: the user kept it, as the game never had an English one;
- the name of the item being moved drawn over the slot under it, in storage and the shop;
- English already in the original (STOCKITEM, SMELL, GOLD, HP, POW, NOW LOADING);
- the player's name in wide letters (ＣＬＩＭＡＸ, ＷＷＷＷＷ): names are stored two bytes a letter;
- filler values the tour puts in: 999,999,999 gold, level 99, the longest item names in every slot, a message shown
  with an item, monster or number that doesn't fit its story;
- the bottom bar keeping a menu or line from the screen before while a lesson, quest or tag test is shown above it;
- the 16x16 status tags: two rows of tiny 3x5 letters (NO PSN, ATK X10, NO DMG, ATK X2, DEF UP, NO SML, LUC KY, POI SON,
  REV, FLA SH, BLI ND, SEE LV) in place of one Japanese character;
- one word on the second line of the blue stock label or a plaque: they hold two lines of at most 14 letters, and the
  names are fixed by the glossary;
- [Perfume] in the Smell 3 lesson: the original says 香水 there, not the item's full name;
- the sped-up end of the opening movie: its captions last a few frames, so one side can be a caption ahead;
- vertical tabs (BAG, STOCK, STORAGE, PLATES, DROP) in the game's own full-width letters;
- a two-line text is centred as one block with its lines left-aligned, in the bar, popups and the blue stock label, as in
  the original;
- centring that is off by up to 3 px (6 px on a sheet): text sits on the engine's 6 px grid;
- a hairline beside a letter in the savedata warnings (`warnings*`): the emulator's own system font;
- the name-entry keyboard: its kana pages are the original's; letters and digits are on the page as well.

## Verdicts
One line per sheet: `id<TAB>ok|issue<TAB>what and where` (for an issue: which row, which text, what is wrong).
