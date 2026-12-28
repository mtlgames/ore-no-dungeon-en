# Graphics text survey (static sweep of data.pck, PIC1, ICON0; 2026-12-28)

Method: every BMP, TIM2 and 2D texture decoded and looked at (`tools/pckimg.py`); every movie sampled every 4 s.
No marker-build tour yet: phase 8 confirms on screen.

`tools/gfx.py` draws the textures (`gfx/ui/`, compare sheet in `work/gfx/compare.png`); `tools/movie.py` the captions.
Neither is in the ISO yet: phase 7 inserts them (`gfx.encode`, `pmf.swap`).

| Source | Content | State |
|---|---|---|
| gtex 0x5cf0000 | title menu: はじめから, つづきから (two colours each) and PRESS START BUTTON | drawn: New Game, Continue |
| gtex 0x5c89000 | レベルアップ | drawn: LEVEL UP! |
| gtex 0x5c8e000 | レベルダウン | drawn: LEVEL DOWN |
| gtex 0x5ca4000 | トラップ | drawn: TRAP! |
| gtex 0x5cac000 | loading-screen speech, three messages of two strips (NOW LOADING already English) | drawn, inside the original strips |
| gtex 0x5c78000 | 16x16 status tags 無 逆 ム タ 岩 香 デ ラ 毒 方 フ 暗 死 (bottom rows) | drawn as 3x5 letters, see below |
| gtex 0x5cce000, 0x5cdf000, 0x5cf5000; PIC1.PNG; ICON0.PNG | Japanese title logo (no official English title) | kept Japanese (D5) |
| movies 0x1c34800, 0x2561000 (133 s), 0x30f3800 (143 s), 0x3c85800 (151 s) | story narration and dialogue burned into the lower black band; めでたし; うそ（笑） | captions redrawn |
| movie 0x4952000 (72 s) | judge scene, burned-in dialogue | captions redrawn |
| movie 0x2e7a000 (9 s) | Climax logo | nothing to do |
| PARAM.SFO | 己のダンジョン | "Ore no Dungeon" at build |

No Japanese: HUD sheet 0x5c42000, SAFE/OUT 0x5c75000, LV medals, shop/town backgrounds, portraits, model textures.

## Status tags
Drawn on the dungeon's status page (Triangle, Status; 0x45b90), read from code and seen in the game (`tour.py run tags`).
0x11bc0 builds a 12-bit mask from the dungeon object: bits 0-4 of +0x732dc, then seven timers at +0x732c0 (4 bytes each:
left, full). The table at 0xb82e0 maps bit to sprite of the sheet at 0x98380 (offsets at +0x20, 82 sprites):

| bit | sprite | JP | set by | English |
|---|---|---|---|---|
| 0 | 60 | デ | デオドラント, Smell stops rising | NO SML |
| 1 | 54 | 無 | 無毒まん, no poison | NO PSN |
| 2 | 81 | 死 | 死神の目玉, monster levels visible | SEE LV |
| 3 | 56 | ム | ムテキンまん, no damage | NO DMG |
| 4 | 61 | ラ | ラッキーらっきょう, traps | LUC KY |
| 5 | 62 | 毒 | poisoned | POI SON |
| 6 | 79 | フ | フラッシュ, the screen flashes white | FLA SH |
| 7 | 55 | 逆 | 逆転一撃まん, attack x10 near death | ATK X10 |
| 8 | 57 | タ | タウリンまん, attack x2 | ATK X2 |
| 9 | 58 | 岩 | 岩石まん, defense x1.5 | DEF UP |
| 10 | 80 | 暗 | blinded | BLI ND |
| 11 | 77 | 方 | 反転, movement reversed | REV |

香 (sprite 59) is not in the table. The tags' x was six text cells in; the engine patch at 0x45f18 keeps it at 220.
Loading speech: 0x4c-scene object +0x24 = 1 shows it, +0x28 picks the message (1 build, 2 back to town, 3 loading).

## Movies
- H.264 Main, full range (yuvj420p), 480x272, 30000/1001 fps, a keyframe every 59 frames, one reference frame. Feeding
  the encoder limited-range frames darkens the picture.
- `script/movie_lines.tsv` holds the captions, `script/movie_cues.tsv` the frames each line starts, completes and ends.
  8e and 8f are the ending (they differ in one word and one kanji), 91 and 92 the opening at two speeds, 93 the trial.
- The container is untouched: each new frame must fit the bytes of the original one (an unchanged frame costs about 25).
  The English wipe is paced by the bytes the Japanese wipe used, and lags a few frames where they run short.
- x264 details that mattered: a zone can't set frame 0's quantiser (`-qp` does), and deblocking must be off, or the frame
  after each keyframe costs 70 bytes it doesn't have.
- Whether the movies are voiced is unverified (they carry a 0xBD audio stream that ffmpeg does not decode).
