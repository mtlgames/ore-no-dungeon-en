# Graphics text survey (static sweep of data.pck, PIC1, ICON0; 2026-12-28)

Method: every BMP, TIM2 and 2D texture decoded and looked at (`tools/pckimg.py`); every movie sampled every 4 s.
No marker-build tour yet: phase 8 confirms on screen.

| Source | Content | Action |
|---|---|---|
| gtex 0x5cf0000 | title menu: はじめから, つづきから (two colours each) and PRESS START BUTTON | redraw the Japanese |
| gtex 0x5c89000 | レベルアップ | redraw |
| gtex 0x5c8e000 | レベルダウン | redraw |
| gtex 0x5ca4000 | トラップ | redraw |
| gtex 0x5cac000 | loading-screen speech: ダンジョン作成中…。長く待たせてすまんな…。 / ロード中…。「時は金なり」というが、多少は無駄遣いしてくれよ。 / 街に帰るぞ〜。ゲームに費やした時間は帰って来ないがな。 (NOW LOADING already English) | redraw |
| gtex 0x5c78000 | 16x16 status tags 無 逆 ム タ 岩 番 デ ラ 毒 方 フ 暗 死 (bottom rows) | redraw as short English marks |
| gtex 0x5cce000, 0x5cdf000, 0x5cf5000; PIC1.PNG; ICON0.PNG | Japanese title logo (no official English title) | keep (D5) |
| movies 0x1c34800, 0x2561000 (133 s), 0x30f3800 (143 s), 0x3c85800 (151 s) | story narration and dialogue burned into the lower black band; めでたし | English in the video frames |
| movie 0x4952000 (72 s) | judge scene, burned-in dialogue | same |
| movie 0x2e7a000 (9 s) | Climax logo | none |
| PARAM.SFO | 己のダンジョン | "Ore no Dungeon" at build |

No Japanese: HUD sheet 0x5c42000, SAFE/OUT 0x5c75000, LV medals, shop/town backgrounds, portraits, model textures.

## Movies (open points)
- Text is in the video picture, so it needs re-encoding the video stream while keeping packet sizes and timestamps
  (platform-psp.md "Video").
- Whether the movies are voiced is unverified (they carry a 0xBD audio stream that ffmpeg does not decode).
