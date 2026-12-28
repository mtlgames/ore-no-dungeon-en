# Glossary - Ore no Dungeon

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
`tools/names.py` fills item, label, help, monster and quest-goal rows from the name tables below.

## Rulings (options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (Tanaka-san). Name order: Western (given name first).
- Romanisation source: official English names where they exist, else an earlier fan patch, else Hepburn without macrons.
  No official English or earlier patch was found for this game.
- Credits: English.
- Abbreviations: full names and terms everywhere; prefer engine changes over shortening. No "Lv.", no "vs.".
- Equipment help: "[Weapon] Level 2 sword, attack 20. Strong against Orc types.", "[Shield] Level 2, defense 28. ..."

## Style rules
- Punctuation map: 「」 -> "...", 『』 -> '...', 《》 -> [...], ・・・ -> ..., ！？ -> !?, ―― -> --, ※ -> *, ASCII only.
- Buttons are words: Circle, Cross, Square, Triangle, L, R.
- The M and MP that end item names are the game's own marks for Material and Material Plate. Keep them.
- Dialogue: every page keeps its own pair of quotes, as in Japanese.
- System messages: short plain past tense ("Picked up {s}."), no "You have".
- Puns are replaced by an English pun where one fits the slot (names marked "pun").

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ダン吉 | Dankichi | 12 | fat black beast bound to the hero's left arm; rude, vain, girl-crazy; オレ | Dan-kichi, Dankiti |
| ブルジョアーノ・ダンピール・モホロキッチ | Bourgeoisano Danpeel Mohorokichi | | movies only; Dankichi's full name, bourgeois + Dan + kichi | |
| メイディア | Maydia | 12 | shopkeeper; soft and polite to customers, ice-cold to Dankichi | Media, Medea |
| サブリナ | Sabrina | 12 | the town's Elder, a young-looking woman; brisk, bossy, amused; アンタたち = the two of you | |
| 裁判官 | Judge | 12 | judge of the dead; pompous archaic speech that collapses into bored chatter | |
| ＣＬＩＭＡＸ | CLIMAX | 12 | default hero name (the developer) | |
| ヤツ | Rival | 12 | default name of the other player | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 神墓 | Tomb of the Gods | | movies only; the ruin where Dankichi sleeps | |
| 長老の家 | Elder's Home | 12 | the town plaque holds 12 cells | Elder's House |
| アイテム倉庫 | Item Storage | 20 | tag: Storage | Warehouse |
| 天空のダンジョン | Sky Dungeon | 30 | {s} form: Sky | |
| 魔宮のダンジョン | Demon Palace Dungeon | 30 | {s} form: Demon Palace | |
| 漆黒のダンジョン | Jet-Black Dungeon | 30 | {s} form: Jet-Black | |
| 剛炎のダンジョン | Blazing Dungeon | 30 | {s} form: Blazing | |
| まどろみのダンジョン | Slumber Dungeon | 30 | {s} form: Slumber | |
| 最後のダンジョン | Final Dungeon | 30 | {s} form: Final | |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 己のダンジョン | Ore no Dungeon / My Dungeon | | title on the disc and saves / the build-your-own feature | Onore no Dungeon |
| 奴のダンジョン | Rival's Dungeon | | a dungeon received from another player | |
| 長老 | Elder | | Sabrina's office | Village Chief |
| ニオイ | Smell | | HUD already says SMELL | Odor, Scent |
| 耐久度 | durability | | | endurance |
| 攻撃力 | attack | | | |
| 防御力 | defense | | | defence |
| 三すくみ | three-way | | attack beats spit, spit beats guard, guard beats attack | |
| 吐き出し | spit / spitting | | Dankichi's spit attack | |
| 吸い込み | inhale / inhaling | | Dankichi's inhale | absorb |
| ストックアイテム | Stock Items / Stock | | what Dankichi has inhaled (HUD: STOCKITEM) | |
| ストック | Stock | | | |
| リュック | Bag | | | Backpack, Rucksack |
| ドロップ | Drop | | the slot for items to throw away | |
| 合成 | combine / combining / combined / combination / combinations | | | synthesis, fuse |
| 合成元 | base | | first item picked when combining | |
| マテリアルプレート | Material Plate | | MP | |
| マテリアル | Material / Materials | | M | |
| プレート | Plate / Plates | | | |
| 属性 | element | | | attribute |
| 影響 | Influence | | strengthens monsters and traps on a plate | Effect |
| ルーラ | Rule | | | Ruler |
| ボス | Boss | | | |
| 石碑 | tablet | | | monument |
| トラップルーレット | Trap Roulette | | | |
| クエスト | quest | | | |
| 難易度 | difficulty / Level | | | |
| 懸賞 | prize | | | bounty |
| トラップ | trap / traps | | | |
| 宝箱 | chest / chests | | | |
| クリティカルヒット | critical hit | | | |
| アドホック通信 | Ad Hoc Mode | | the PSP's own term | |
| ワイヤレスＬＡＮスイッチ | WLAN switch | | the PSP's own term | |
| スリープモード | Sleep Mode | | the PSP's own term | |
| メモリースティック デュオ | Memory Stick Duo | | the PSP's own term | |
| 素手 | Bare Hands | 20 | | Unarmed |

## Monster names
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| スライム | Slime | 16 | | |
| レッドスライム | Red Slime | 16 | | |
| ブラックスライム | Black Slime | 16 | | |
| オーク | Orc | 16 | | |
| オーク軍曹 | Orc Sergeant | 16 | | |
| オーク大将軍 | Orc Warlord | 16 | | |
| バンパイア | Vampire | 16 | | |
| ブラッドサッカー | Bloodsucker | 16 | | |
| アンデッド | Undead | 16 | | |
| 石の女神像 | Stone Goddess | 16 | a statue | |
| 鋼の女神像 | Steel Goddess | 16 | a statue | |
| 黄金の女神像 | Golden Goddess | 16 | a statue | |
| べろんちょ | Beroncho | 16 | long-tongued licker | |
| ぺろりんちょ | Perorincho | 16 | | |
| もろりんちょ | Mororincho | 16 | | |
| 鎧魂 | Armor Soul / Demon King Armor / Dragon God Armor | 16 | the longer names drop Soul to fit 16 cells | |
| 魔王の鎧魂 | Demon King Armor | 16 | | |
| 竜神の鎧魂 | Dragon God Armor | 16 | | |
| ドラゴンロード | Dragon Lord | 16 | | |
| 真ドラゴンロード | True Dragon Lord | 16 | | |
| 神ドラゴンロード | God Dragon Lord | 16 | | |
| ブルーナイト | Blue Knight | 16 | | |
| レッドナイト | Red Knight | 16 | | |
| ブラックナイト | Black Knight | 16 | | |
| デーモン | Demon | 16 | | |
| デーモロン | Demoron | 16 | | |
| デーモスター | Demostar | 16 | | |
| レディデビル | Lady Devil | 16 | | |
| プリンセスデビル | Princess Devil | 16 | | |
| クイーンデビル | Queen Devil | 16 | | |
| ムクロ足軽 | Bone Footman | 16 | ムクロ = a corpse; samurai-era skeletons | |
| ムクロ武者 | Bone Samurai | 16 | | |
| ムクロ将軍 | Bone Shogun | 16 | | |
| マジシャン | Magician | 16 | | |
| ソーサラー | Sorcerer | 16 | | |
| ドルイド | Druid | 16 | | |
| ムクロ盗っ人 | Bone Thief | 16 | | |
| ムクロ追い剥ぎ | Bone Mugger | 16 | | |
| ムクロ盗賊 | Bone Bandit | 16 | | |
| サッキュバス | Succubus / Succubi | 16 | | |
| ラミア | Lamia | 16 | | |
| エンプーサ | Empusa | 16 | | |
| メデューサ | Medusa | 16 | | |
| ステノー | Stheno | 16 | | |
| エウリュアレー | Euryale | 16 | | |
| 魔法使いの弟子 | Magic Apprentice | 16 | | |
| ウィッチ | Witch | 16 | | |
| 大魔女 | Grand Witch | 16 | | |
| スカラベマミー | Scarab Mummy / Scarab Mummies | 16 | | |
| アヌビスマミー | Anubis Mummy | 16 | | |
| ファラオマミー | Pharaoh Mummy | 16 | | |
| ヘルハウンド | Hellhound | 16 | | |
| オルトロス | Orthrus | 16 | | |
| ケルベロス | Cerberus | 16 | | |
| フーセンガエル | Balloon Frog | 16 | | |
| マリガエル | Ball Frog | 16 | | |
| オオダマガエル | Giant Ball Frog | 16 | | |
| 扉男１ | Door Man 1 | 16 | | |
| 扉男２ | Door Man 2 | 16 | | |
| 扉男３ | Door Man 3 | 16 | | |
| フェイクドア | Fake Door | 16 | | |
| イミテート | Imitator | 16 | | |
| ヘルゲート | Hell Gate | 16 | | |
| ストーンゴーレム | Stone Golem | 16 | | |
| アイアンゴーレム | Iron Golem | 16 | | |
| オメガゴーレム | Omega Golem | 16 | | |
| ブルードラゴン | Blue Dragon | 16 | | |
| レッドドラゴン | Red Dragon | 16 | | |
| グリーンドラゴン | Green Dragon | 16 | | |

## Trap names
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 毒ガス床 | Poison Gas Floor | 18 | | |
| ヤリの床 | Spear Floor | 18 | | |
| 落とし穴 | Pitfall | 18 | | |
| 警報床 | Alarm Floor | 18 | | |
| 丸型床スイッチ | Round Switch | 18 | | |
| 角型床スイッチ | Square Switch | 18 | | |
| 串刺し床 | Skewer Floor | 18 | | |
| 回復床 | Healing Floor | 18 | | |
| ワープ床 | Warp Floor | 18 | | |
| トーチ | Torch | 18 | | |
| ドア | Door | 18 | | |
| 爆発ドア | Exploding Door | 18 | | |
| 通れる壁 | Passable Wall | 18 | | |
| 壊せる壁 | Breakable Wall | 18 | | |
| ダメージ扉 | Damage Door | 18 | | |
| ダン吉の石像 | Dankichi Statue | 18 | | |
| 長老の石像 | Elder Statue | 18 | | |
| コンダラ | Kondara Roller | 18 | the "heavy kondara" lawn-roller joke from Star of the Giants | |
| インディ岩 | Indy Boulder | 18 | Raiders of the Lost Ark | |
| はさみ壁 | Crushing Wall | 18 | | |
| ヒント石碑 | Hint Tablet | 18 | | |
| 呪文石碑 | Spell Tablet | 18 | | |
| 毒石碑 | Poison Tablet | 18 | | |

## Item names
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ちび回復まん | Mini Healing Bun | 20 | まん = steamed bun | |
| 回復まん | Healing Bun | 20 | | |
| ビッグ回復まん | Big Healing Bun | 20 | | |
| デラ回復まん | Deluxe Healing Bun | 20 | | |
| ロシアンまん | Russian Bun | 20 | as in roulette | |
| デラ・ロシアンまん | Deluxe Russian Bun | 20 | | |
| 解毒まん | Antidote Bun | 20 | | |
| 無毒まん | Poison-Proof Bun | 20 | | |
| 逆転一撃まん | Comeback Bun | 20 | | |
| ムテキンまん | Invincibun | 20 | pun | |
| タウリンまん | Taurine Bun | 20 | | |
| 岩石まん | Rock Bun | 20 | | |
| ちびせっけん | Mini Soap | 20 | | |
| せっけん | Soap | 20 | | |
| ビッグせっけん | Big Soap | 20 | | |
| デラせっけん | Deluxe Soap | 20 | | |
| ロシアンせっけん | Russian Soap | 20 | | |
| 高級香水 | Luxury Perfume | 20 | | |
| デオドラント | Deodorant | 20 | | |
| 罠ぬけの目玉 | Trap-Dodge Eyeball | 20 | | |
| 死神の目玉 | Reaper's Eyeball | 20 | | |
| どろぼう目玉 | Thief's Eyeball | 20 | | |
| セーブ玉 | Save Orb | 20 | | |
| 脱出バネ | Escape Spring | 20 | | |
| ここでも扉 | Right-Here Door | 20 | pun on Doraemon's Anywhere Door | |
| どこかに扉 | Somewhere Door | 20 | same pun | |
| レベルアップの元 | Level-Up Tonic | 20 | drunk, per its quest | |
| ロシアンアップの元 | Russian Level Tonic | 20 | | |
| 武器磨石 | Weapon Stone | 20 | whetstone | |
| 防具磨石 | Armor Stone | 20 | | |
| デラ武器磨石 | Deluxe Weapon Stone | 20 | | |
| デラ防具磨石 | Deluxe Armor Stone | 20 | | |
| ロシアン武器磨石 | Russian Weapon Stone | 20 | | |
| ロシアン防具磨石 | Russian Armor Stone | 20 | | |
| ファイア玉 | Fire Orb | 20 | | |
| アイス玉 | Ice Orb | 20 | | |
| 雷玉 | Thunder Orb | 20 | | |
| 毒玉 | Poison Orb | 20 | | |
| 鉄玉 | Iron Orb | 20 | | |
| トラップな瞳 | Eyes for Traps | 20 | | |
| マヨワズマップ | Never-Lost Map | 20 | | |
| アンシンマジック | Worry-Free Magic | 20 | | |
| ブービーマジック | Booby Magic | 20 | booby traps | |
| ラッキーらっきょう | Lucky Leek | 20 | pun (rakkyo = pickled scallion) | |
| ダイナマイト | Dynamite | 20 | | |
| デラマイト | Deluxe Dynamite | 20 | | |
| ビックバン | Big Bang | 20 | | |
| 必殺マイト | Killer Dynamite | 20 | | |
| ピッタットセメント | Freeze-Fast Cement | 20 | | |
| アタックボール | Attack Ball | 20 | | |
| ワープ扉 | Warp Door | 20 | | |
| 脱出看板 | Exit Sign | 20 | | |
| エメラルドの指輪 | Emerald Ring | 20 | | |
| サファイアの指輪 | Sapphire Ring | 20 | | |
| ルビーの指輪 | Ruby Ring | 20 | | |
| 黄金の指輪 | Gold Ring | 20 | | |
| ダイヤの指輪 | Diamond Ring | 20 | | |
| エメラルドの首飾り | Emerald Necklace | 20 | | |
| サファイアの首飾り | Sapphire Necklace | 20 | | |
| ルビーの首飾り | Ruby Necklace | 20 | | |
| 黄金の首飾り | Gold Necklace | 20 | | |
| ダイヤの首飾り | Diamond Necklace | 20 | | |
| エメラルドの王冠 | Emerald Crown | 20 | | |
| サファイアの王冠 | Sapphire Crown | 20 | | |
| ルビーの王冠 | Ruby Crown | 20 | | |
| 黄金の王冠 | Gold Crown | 20 | | |
| ダイヤの王冠 | Diamond Crown | 20 | | |
| ピンクダイヤモンド | Pink Diamond | 20 | | |
| 黄金の魔人像 | Golden Genie Statue | 20 | | |
| 黒真珠のイヤリング | Black Pearl Earrings | 20 | | |
| 究極のダイヤ | Ultimate Diamond | 20 | | |
| 究極のタイヤ | Ultimate Diamend | 20 | pun: タイヤ (tire) misread as ダイヤ (diamond), a mended fake | |
| ブロンズソード | Bronze Sword | 20 | | |
| カトラス | Cutlass | 20 | | |
| レイピア | Rapier | 20 | | |
| バスターソード | Buster Sword | 20 | | |
| ロングソード | Long Sword | 20 | | |
| 竹刀 | Shinai | 20 | | |
| スモールソード | Small Sword | 20 | | |
| ミスリルダガー | Mithril Dagger | 20 | | |
| ゴールドソード | Gold Sword | 20 | | |
| クリスタルソード | Crystal Sword | 20 | | |
| オリハルコンソード | Orichalcum Sword | 20 | | |
| クレイモア | Claymore | 20 | | |
| ファルシオン | Falchion | 20 | | |
| ダウンソード | Down Sword | 20 | | |
| ラグナロク | Ragnarok | 20 | | |
| 出刃包丁 | Deba Knife | 20 | | |
| バーバリアンソード | Barbarian Sword | 20 | | |
| 小烏丸 | Kogarasumaru | 20 | | |
| ポイズンナイフ | Poison Knife | 20 | | |
| 蛇剣 | Serpent Sword | 20 | | |
| 鬼切 | Onikiri | 20 | | |
| フランベルジュ | Flamberge | 20 | | |
| 時雨 | Shigure | 20 | | |
| デュランダル | Durandal | 20 | | |
| 青龍刀 | Seiryu Blade | 20 | the four beasts keep Japanese names | |
| ドラゴンキラー | Dragon Killer | 20 | | |
| ソウルイーター | Soul Eater | 20 | | |
| アイスブランド | Ice Brand | 20 | | |
| マジックソード | Magic Sword | 20 | | |
| ガイアセイバー | Gaia Saber | 20 | | |
| ソードブレイカー | Sword Breaker | 20 | | |
| エクスカリバー | Excalibur | 20 | | |
| 妖刀政宗 | Cursed Masamune | 20 | | |
| カオスブレイド | Chaos Blade | 20 | | |
| クライマックス | Climax | 20 | | |
| アポカリプスソード | Apocalypse Sword | 20 | | |
| ハルペー・ハルパー | Harpe-Harpa | 20 | | |
| 魔剣テュルフング | Demon Sword Tyrfing | 20 | | |
| ブレイブハート | Braveheart | 20 | | |
| 己の剣 | My Sword | 20 | | |
| 棍棒 | Cudgel | 20 | | |
| フランシスカ | Francisca | 20 | | |
| ウォーハンマー | War Hammer | 20 | | |
| ハルベルト | Halberd | 20 | | |
| モーニングスター | Morning Star | 20 | | |
| メイス | Mace | 20 | | |
| フレイル | Flail | 20 | | |
| サイクロプス | Cyclops | 20 | | |
| フライパン | Frying Pan | 20 | | |
| ヘヴィハンマー | Heavy Hammer | 20 | | |
| ヴァイキングアクス | Viking Axe | 20 | | |
| バルディッシュ | Bardiche | 20 | | |
| トマホーク | Tomahawk | 20 | | |
| オーガアクス | Ogre Axe | 20 | | |
| コカトリス | Cockatrice | 20 | | |
| バトルアクス | Battle Axe | 20 | | |
| ザグナル | Zaghnal | 20 | | |
| クラブ | Club | 20 | | |
| 蟷螂の斧 | Mantis Axe | 20 | | |
| スパイククラブ | Spiked Club | 20 | | |
| ピコピコハンマー | Squeaky Hammer | 20 | | |
| オークハンマー | Orc Hammer | 20 | | |
| 白虎斧 | Byakko Axe | 20 | | |
| ゴーレムアクス | Golem Axe | 20 | | |
| デーモンアクス | Demon Axe | 20 | | |
| 戦斧ベヘモス | War Axe Behemoth | 20 | | |
| ハリセン | Paper Fan | 20 | | |
| 獅子奮迅 | Lion's Fury | 20 | | |
| アースシェイカー | Earth Shaker | 20 | | |
| ゾンビの塊 | Zombie Lump | 20 | | |
| サンダーアクス | Thunder Axe | 20 | | |
| 原始の斧 | Primitive Axe | 20 | | |
| バーサークアクス | Berserk Axe | 20 | | |
| タイタンハンマー | Titan Hammer | 20 | | |
| トールハンマー | Thor's Hammer | 20 | | |
| 金時の斧 | Kintoki's Axe | 20 | | |
| デスサイズ | Death Scythe | 20 | | |
| アイアンクラッシャー | Iron Crusher | 20 | | |
| 粉骨砕身 | Bone Grinder | 20 | | |
| 己の斧 | My Axe | 20 | | |
| グラディウス | Gladius | 20 | | |
| クリス | Kris | 20 | | |
| 鉄の槍 | Iron Spear | 20 | | |
| 薙刀 | Naginata | 20 | | |
| パルチンザン | Partisan | 20 | | |
| 竹槍 | Bamboo Spear | 20 | | |
| 菊池槍 | Kikuchi Spear | 20 | | |
| トライデント | Trident | 20 | | |
| 蜻蛉切 | Tonbokiri | 20 | | |
| ゲイ・ボルグ | Gae Bolg | 20 | | |
| ヴァルハラ | Valhalla | 20 | | |
| スパイクスピア | Spiked Spear | 20 | | |
| 一角獣の角 | Unicorn Horn | 20 | | |
| ミリタリーフォーク | Military Fork | 20 | | |
| グレイヴ | Glaive | 20 | | |
| 三又の槍 | Three-Pronged Spear | 20 | | |
| 方天戟 | Fangtian Ji | 20 | | |
| 如意棒 | Ruyi Staff | 20 | | |
| 雨傘 | Umbrella | 20 | | |
| デッキブラシ | Deck Brush | 20 | | |
| 浦島の銛 | Urashima's Harpoon | 20 | | |
| ブリューナク | Brionac | 20 | | |
| インフェルノ | Inferno | 20 | | |
| ナイトランス | Knight Lance | 20 | | |
| バンパイアの牙 | Vampire Fang | 20 | | |
| ヴァルキリースピア | Valkyrie Spear | 20 | | |
| ホーリーランス | Holy Lance | 20 | | |
| ボーンスピア | Bone Spear | 20 | | |
| ピナカ | Pinaka | 20 | | |
| マインドランス | Mind Lance | 20 | | |
| ヴェノムスピア | Venom Spear | 20 | | |
| 魔槍ゲイ・ボルグ | Demon Spear Gae Bolg | 20 | | |
| クロスランサー | Cross Lancer | 20 | | |
| リヴァイアサン | Leviathan | 20 | | |
| 時の槍・クロノス | Time Spear Chronos | 20 | | |
| グングニル | Gungnir | 20 | | |
| ロンギヌスの槍 | Spear of Longinus | 20 | | |
| 朱雀・方天戟 | Suzaku Fangtian Ji | 20 | | |
| 神槍・フェンリル | Divine Spear Fenrir | 20 | | |
| 己の槍 | My Spear | 20 | | |
| ウッドシールド | Wood Shield | 20 | | |
| 鍋のふた | Pot Lid | 20 | | |
| アイアンシールド | Iron Shield | 20 | | |
| ミスリルシールド | Mithril Shield | 20 | | |
| ゴールドシールド | Gold Shield | 20 | | |
| ラウンドシールド | Round Shield | 20 | | |
| スカルシールド | Skull Shield | 20 | | |
| 龍鱗の盾 | Dragonscale Shield | 20 | | |
| レザーシールド | Leather Shield | 20 | | |
| 獅子の盾 | Lion Shield | 20 | | |
| タワーシールド | Tower Shield | 20 | | |
| デルタシールド | Delta Shield | 20 | | |
| チェーンシールド | Chain Shield | 20 | | |
| ラージシールド | Large Shield | 20 | | |
| 魚鱗の盾 | Fishscale Shield | 20 | | |
| ミラーシールド | Mirror Shield | 20 | | |
| ナイトシールド | Knight Shield | 20 | | |
| バックラー | Buckler | 20 | | |
| スモールシールド | Small Shield | 20 | | |
| 盗人の盾 | Thief's Shield | 20 | | |
| イージスの盾 | Aegis Shield | 20 | | |
| 守銭奴・銭形の盾 | Miser's Coin Shield | 20 | | |
| 百眼の盾 | Hundred-Eye Shield | 20 | | |
| オリオンの盾 | Orion's Shield | 20 | | |
| ブリザードシールド | Blizzard Shield | 20 | | |
| サンダーシールド | Thunder Shield | 20 | | |
| ポイズンシールド | Poison Shield | 20 | | |
| フレイムシールド | Flame Shield | 20 | | |
| 風鈴の盾 | Wind Chime Shield | 20 | | |
| 邪眼の盾 | Evil Eye Shield | 20 | | |
| 眼神・アテナの盾 | Athena's Eye Shield | 20 | | |
| オハンの盾 | Ochain Shield | 20 | Conchobar's shield | |
| 大吉の盾 | Great Luck Shield | 20 | | |
| 天変地異の盾 | Cataclysm Shield | 20 | | |
| クリスタルシールド | Crystal Shield | 20 | | |
| 戦神・アレスの盾 | War God Ares Shield | 20 | | |
| 矛盾 | Contradiction | 20 | written "spear and shield" | |
| 堕落神・ロキの盾 | Fallen Loki Shield | 20 | | |
| 己の盾 | My Shield | 20 | | |
| 玄武の盾 | Genbu Shield | 20 | | |
| 魔法ファイア | Fire Magic | 20 | | |
| 魔法アイス | Ice Magic | 20 | | |
| 魔法ポイズン | Poison Magic | 20 | | |
| 魔法サンダー | Thunder Magic | 20 | | |
| 魔法アイアン | Iron Magic | 20 | | |

## Material names (the item adds " M")
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ファイア | Fire | 18 | | |
| アイス | Ice | 18 | | |
| ポイズン | Poison | 18 | | |
| サンダー | Thunder | 18 | | |
| アイアン | Iron | 18 | | |
| 宝無しルーラ | No Treasure Rule | 18 | | |
| 回復不可ルーラ | No Healing Rule | 18 | | |
| 魔力禁止ルーラ | No Magic Rule | 18 | | |
| おりこうルーラ | Smart Foe Rule | 18 | | |
| 会心の一撃ルーラ | Critical Hit Rule | 18 | | |

## Plate names (the item adds " MP")
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ベガ | Vega | 17 | | |
| アンタレス | Antares | 17 | | |
| シリウス | Sirius | 17 | | |
| アケルナル | Achernar | 17 | | |
| アルキオーネ | Alcyone | 17 | | |
| カストル | Castor | 17 | | |
| ゲンマ | Gemma | 17 | | |
| コル・カロリ | Cor Caroli | 17 | | |
| スピカ | Spica | 17 | | |
| アルタイル | Altair | 17 | | |
| ツバーン | Thuban | 17 | | |
| ミラ | Mira | 17 | | |
| デネブ | Deneb | 17 | | |
| カノープス | Canopus | 17 | | |
| デネボラ | Denebola | 17 | | |
| トラペジウム | Trapezium | 17 | | |
| ミモーサ | Mimosa | 17 | | |
| ハダル | Hadar | 17 | | |
| プロキオン | Procyon | 17 | | |
| ベテルギウス | Betelgeuse | 17 | | |
| ポラリス | Polaris | 17 | | |
| アダラ | Adhara | 17 | | |
| カペラ | Capella | 17 | | |
| ポルックス | Pollux | 17 | | |
| ミザール | Mizar | 17 | | |
| ラスアルハゲ | Rasalhague | 17 | | |
| アクルクス | Acrux | 17 | | |
| フォマルハウト | Fomalhaut | 17 | | |
| リゲル | Rigel | 17 | | |
| レグルス | Regulus | 17 | | |
| おひつじ座 | Aries | 17 | | |
| おうし座 | Taurus | 17 | | |
| ふたご座 | Gemini | 17 | | |
| かに座 | Cancer | 17 | | |
| しし座 | Leo | 17 | | |
| おとめ座 | Virgo | 17 | | |
| てんびん座 | Libra | 17 | | |
| さそり座 | Scorpio | 17 | | |
| いて座 | Sagittarius | 17 | | |
| やぎ座 | Capricorn | 17 | | |
| みずがめ座 | Aquarius | 17 | | |
| うお座 | Pisces | 17 | | |
| ペガサス座 | Pegasus | 17 | | |
| カシオペア座 | Cassiopeia | 17 | | |
| キリン座 | Camelopardalis | 17 | the giraffe | |
| 北斗七星 | Big Dipper | 17 | | |
| 北極星 | North Star | 17 | | |
| オリオン座 | Orion | 17 | | |
| ケフェウス座 | Cepheus | 17 | | |
| かみのけ座 | Coma Berenices | 17 | | |
| 猟犬座 | Canes Venatici | 17 | the hunting dogs | |
| カラス座 | Corvus | 17 | the crow | |
| 一角獣座 | Monoceros | 17 | the unicorn | |
| うさぎ座 | Lepus | 17 | the hare | |
| コップ座 | Crater | 17 | the cup | |
| とかげ座 | Lacerta | 17 | the lizard | |
| 白鳥座 | Cygnus | 17 | the swan | |
| こじし座 | Leo Minor | 17 | | |
| ケンタウルス座 | Centaurus | 17 | | |
| 子馬座 | Equuleus | 17 | the foal | |
| じょうぎ座 | Norma | 17 | the set square | |
| リュウ座 | Draco | 17 | the dragon | |

## Decisions from earlier batches
