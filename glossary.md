# Glossary

Konami's official English names where they exist (Pop'n TwinBee, Detana!! TwinBee, TwinBee Paradise
releases and Konami's English material); plain romanization for TwinBee RPG-only names. No honorifics
(user decision 2026-12-14). The insert-string ids (`{11xx}` / `{14xx}`) come from `script/ja/names.tsv`.

| id | Japanese | English | notes |
|---|---|---|---|
| 01 | パステル | Pastel | WinBee's pilot |
| 02 | ミント | Mint | |
| 03 | シーズ | Shiizu | RPG-only |
| 04 | サリュート | Salute | RPG-only |
| 05 | モルテ | Morte | RPG-only |
| 06 | フィーレン | Fieren | RPG-only |
| 07 | マドカ | Madoka | |
| 08 | ツインビー | TwinBee | |
| 09 | ウィンビー | WinBee | |
| 0a | グインビー | GwinBee | |
| 0b | メローラ | Melora | Princess Melora |
| 0c | ライト | Light | TwinBee's pilot |
| 0d | シナモン | Cinnamon | "Dr. Cinnamon" when 博士 follows |
| 0e | ザコビー | Zakobee | Warumon's minions |
| 0f | ワルモン | Warumon | "Dr. Warumon" when 博士 follows |
| 10 | アップル | Apple | |
| 11 | ピーチ | Peach | |
| 12 | ホワイト | White | |
| 13 | マスタード | Mustard | |
| 14 | ラピス | Lapis | |
| 15 | リトル | Little | |
| 16 | 占い師 | Fortune Teller | |
| 17 | シナモン研究所 | Cinnamon Lab | |
| 24 | どんぶり島 | Donburi Island | official |
| 26 | カニ電 | Crab Train | |
| 29 | 黒い霧 | Black Fog | |
| 2a | アクセサリー | Accessory | |
| 2b | グリード | Greed | |
| 2c | ブラック | Black | |
| 2d | マドラーランド | Madler Land | |
| 31 | リース城スタジオ | Wreath Castle Studio | |
| 32 | リース城 | Wreath Castle | |
| 34/35 | タンポポタウン | Dandelion Town | |
| 36 | チルコタウン | Chirco Town | |
| 39 | レンゲ島 | Renge Island | |
| — | 博士 | Dr. (before a name) / the Doctor | |
| — | ベル | Bell | power-up bells |
| — | 〜ビ (TwinBee's verbal tic) | keep a light "-bee"/"bee!" flavour only where it reads naturally | |
| — | オイラ (TwinBee's "I") | I | |

| — | ピコハンマー | Piko Hammer | TwinBee's squeaky toy hammer |
| — | ワル (Zakobee tic) | "waru!" kept as a cry; make the meaning ("bad") clear from context once | |

## Added from translator reports (2026-12-14) — use these in the consistency pass
Mint: a baby boy, Pastel's little brother (he/him). Peach / Apple: teachers, "Miss Peach" / "Miss Apple".
流星村 Meteor Village · 永久の岬 the Eternal Cape · 夕陽の公園 Sunset Park · メローラ神殿 Melora Temple ·
都会島 City Island · チューリップ村 Tulip Village · ビガロホール Bigaro Hall · PIT INN ちるこ亭 PIT INN Chirco ·
道具ならナイス堂 Nice-do Item Shop · アクセサリーの店アンニュイ Accessory Shop Ennui · ブラックツインビー
Black TwinBee · テロベルト Terobelt · ランドセイバー Land Saber · ネプチューン Neptune · イエローベル Yellow Bell
(… ベル = "<Colour> Bell") · ピコハンマー Piko Hammer · ワルモン爆弾 Warumon Bomb · ポリポリキャンバス
Poli-Poli Canvas · ぐるぐるすぴん Guru-Guru Spin · ハンマーゲーム Hammer Game · ビッグバン・シェイカー Big Bang
Shaker · ＲＩＮＧ・ＲＩＮＧクイズ RING RING Quiz · 福引券 Raffle Ticket.
Menus: 記録する "Save" · 換金する "Cash in" · 宿帳 "guest book" · 泊まる "Stay" · 操作説明 "Controls" ·
エン "yen". Labels: 女の子 Girl · 男の子 Boy · ネコ Cat · 車掌 Conductor · 生徒 Student · ちるこ亭主人 Chirco
Innkeeper. Keep `{143c}` and `{c1}` commands unchanged (engine-supplied text).

Pastel calling Light お兄ちゃん is affection, not family: write "Light". Kids calling the hero お兄ちゃん /
お姉ちゃん: "mister" / "miss" or the player's name `{1400}`, whichever reads naturally.

## Generic speaker labels / forms of address (inline `{14xx}`)
19 お兄ちゃん "big brother" (a kid to the hero) · 1a お姉ちゃん "big sis" · 1b あたし "me" · 1c おじさん "Man"
(as a speaker label) / "mister" · 1d おばさん "Woman" / "ma'am" · 1e おじいさん "Old Man" · 1f おばあさん
"Old Woman" · 20 おにいさん "Young Man" · 21 おねえさん "Young Woman" · 22 オヤジ "Old Guy" · 25 ご主人様
"Master" · 30 こども "Kid" · 18 / 3b ・・・ "..." / "......"

## Menus, items, skills (fixed strings, 2026-12-14; full list in script/en/fixed_unique.tsv)
Stats: 攻撃力 Attack · 経験値 EXP · ベルパワー Bell Power · パワー/ガード/ミラクル/スピード/ラック Power/Guard/
Miracle/Speed/Luck · きぜつ KO · 協力攻撃 Team Atk · 所持金 Money · 装備中 Worn · やめる Cancel · 主人公 Hero.
Targets in descriptions: "One enemy / All enemies / One ally / All allies" (some rows "Hits one foe / all foes").
Items: fruit juices "<Fruit> Juice" · めざまし Wake-Up · きゅうきゅうしゃ Ambulance · ふしぎのしずく/みず Mystic
Drop/Water · フルーツドロップ/パック/セット Fruit Drop/Pack/Set · こやし "<Colour> Poo" · 福引券 Raffle (Ticket).
Skills: リボンアタック Ribbon Attack · キュアタッチ Cure Touch · ビッグショット Big Shot · デルタショット Delta
Shot · 合体ビーム Combo Beam · バリア Shield · ファイナルストライク Final Strike · ギャラクティカボム Galactica Bomb.
Short place labels (save screen, 7–11 bytes): Niko Niko · City · Spirit (魂の村) · Renge Isle · Donburi Is ·
Greed Temple · DessertJrHigh; stations "<Place> Stn".
