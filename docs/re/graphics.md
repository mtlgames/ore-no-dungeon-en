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
The sprite table at BOOT.BIN file offset 0x98572 (36-byte records: w, h, u, v, ...) holds the tags as records 54-62
(無 逆 ム タ 岩 香 デ ラ 毒) and 78, 80-82 (方 フ 暗 死). The character is the first of the item behind the effect:
無毒まん, 逆転一撃まん, ムテキンまん, タウリンまん, 岩石まん, 高級香水, デオドラント, ラッキーらっきょう; 毒 is poisoned.
This is inferred from the item names, not read from code. 方 is taken as the door bell, 暗 as darkness, 死 as death;
フ is unknown and stays "F". Phase 8: trigger them and correct the words.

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
