# Synopsis - Ore no Dungeon

Spoilers. Headings with a `scripts:` line are the story-pass chapters (`tools/batches.py chapters`), in play order.

## Who is who
- **The boy / hero** (default name CLIMAX, `{p}`): greedy young treasure hunter. Silent in play, speaks in the movies.
- **Dankichi** (Bourgeoisano Danpeel Mohorokichi): fat black beast from the golden ball in the urn, bound to the boy's
  left arm. An underling of the Judge. He killed the boy by accident: his new dungeon made the old one collapse.
- **Judge**: judge of the dead. Offers the boy his life back for clearing the six dungeons Dankichi caused.
- **Sabrina**: the town's Elder, a young-looking woman. Briefs the pair, runs the quests.
- **Maydia**: the item shop's keeper. Polite to the boy, cruel to Dankichi.

## The story
The boy robs a tomb, wakes Dankichi, and dies with him when the dungeon collapses. A false GAME OVER ("just kidding!")
leads to the Judge's court. Sentenced to Hell, then offered a trial: clear six dungeons (Sky, Demon Palace, Jet-Black,
Blazing, Slumber, Final) and live again. Between dungeons the Judge praises them, then drifts into trivia by "changing
the subject by N degrees". Clearing the Final Dungeon brings the boy back to life with no memory of it. He briefly works
honestly in a coal mine, then robs the same tomb "again", and the whole story repeats itself.

**Late reveal:** the loop. Nothing before the ending should hint at it.

## Movies
scripts: movie_lines.tsv

Each caption is listed once. The ending (e lines) replays opening lines (o) in this order: e9a e9b o6 e11 e12 e13a o9b
o10 o11 e14a e14b e15a e15b e16a e16b o12a-o19b e17 e18a e18b.

## Town and briefings
scripts: messages.json

## Item shop
scripts: town_dialogue.json shop.json

## The Judge between dungeons
scripts: elder_dialogue.json

## Quests and riddles
scripts: quest_title.json quest_goal.json quest_body.json riddle.json

## How to play
scripts: tutorial_index.json tutorial.json

## Items
scripts: item_name.json item_label.json item_help.json item_prompt.json

## Monsters and system
scripts: monster.json counter.json default_name.json difficulty.json disc_title.json dungeon.json font_test.json kana_map.json keyboard.json memory_log.json menu.json message_test.json name_entry.json network_role.json network_test.json options.json plate.json save_*.json title.json vertical_tab.json
