# FMV survey (2026-12-15)

All four movies are in `STR/` (15 fps MDEC video, 10 sectors/frame, interleaved XA stereo 37.8 kHz).
`OMAKE/DUNNY.` (35 MB) is a dummy padding file: a raw copy of OP_WS.STR's sectors, never played.
Decode: `java -jar tools/jpsxdec/jpsxdec_v2.1-beta/jpsxdec.jar -x work/fmv/orig.idx -i N -vf png -noaud -dir D`
(items 1585 ACT8, 1588 END, 1591 OP, 1594 WALK15XA; audio = item + 1). Contact sheets (1 frame/s):
work/fmv/sheets/*.png; audio: work/fmv/wav/STR/*.wav. Speech check: whisper large-v3 (whisper-cli).

| file | size, length | content | Japanese |
|---|---|---|---|
| WALK15XA.STR | 320x240, 168 f, 11 s | Konami logo (boot) | none; audio = jingle, no speech |
| OP_WS.STR | 320x176, 1529 f, 102 s | CG anime opening: TV static, cyber tunnel, character shots, Wreath Castle island | no on-screen text (frame 8: green "code" letters, Latin). Audio: opening theme 「きっと、ずっと」 sung by Mariko Koda, vocals 0:19–1:35 |
| ACT8_WS.STR | 320x224, 195 f, 13 s | island flyover with fireworks (story movie) | none; audio = music/SFX, no speech |
| END_WS.STR | 320x224, 3241 f, 216 s | ending: in-game scenes on one half, **staff roll burned in** on the black half (23 cards), then PRODUCED BY KCET © 1998 KONAMI (English already) | 23 credit cards (below). Audio: ending theme 「あいことばはBe!!」 (Mariko Koda) |

Songs are not subtitled (not story; same call as Kaisoku Tenshi's opening song).

## Staff roll (END_WS.STR) → English
`tools/fmv.py` holds the transcription (CARDS/COLS, Japanese order of lines kept). Western name order, no macrons,
character names per glossary.md. Readings marked ? are not confirmed by an official romanisation.

| frames | Japanese | English |
|---|---|---|
| 83–126 | ●キャスト | ● Cast |
| 127–227 | ツインビー 田中真弓 / ライト 山口勝平 / ウインビー・アップル先生 西原久美子 | TwinBee Mayumi Tanaka / Light Kappei Yamaguchi / WinBee, Miss Apple Kumiko Nishihara |
| 228–329 | パステル 椎名へきる / ミント・グインビー・ピーチ先生 伊藤美紀 / シナモン博士 田中和実 | Pastel Hekiru Shiina / Mint, GwinBee, Miss Peach Miki Ito / Dr. Cinnamon Kazumi Tanaka |
| 379–499 | マドカ 國府田マリ子 / リトル 丸尾知子 / ラピス 金丸日向子 | Madoka Mariko Koda / Little Tomoko Maruo / Lapis Hinako Kanamaru |
| 501–630 | ホワイト 私市淳 / マスタード 神谷浩史 / ワルモン博士 岸野幸正 | White Atsushi Kisaichi / Mustard Hiroshi Kamiya / Dr. Warumon Yukimasa Kishino |
| 702–802 | ザコビー 沼田祐介 / シーズ 緒方恵美 / サリュート 山崎和佳奈 / 占い師・メローラ姫 井上喜久子 | Zakobee Yusuke Numata / Shiizu Megumi Ogata / Salute Wakana Yamazaki / Fortune Teller, Princess Melora Kikuko Inoue |
| 809–909 | 調査隊員1・生徒・車掌 坂本正吾 / 調査隊員2・村長 幸野善之 | Digger 1, Student, Conductor Shogo Sakamoto / Digger 2, Mayor Yoshiyuki Kono? |
| 980–1079 | 機械・子供 満仲由紀子 / モルテ 日高のり子 / フィーレン 南央美 / グリード 飛田展男 | Machine Voice, Kid Yukiko Mitsunaka / Morte Noriko Hidaka / Fieren Omi Minami / Greed Nobuo Tobita |
| 1080–1177 | セントラル録音 岩浪美和 アーツビジョン 青二プロダクション 江崎プロダクション / 大沢事務所 大橋巨泉事務所 劇団21世紀FOX ぷろだくしょんバオバブ | Central Recording, Yoshikazu Iwanami, Arts Vision, Aoni Production, Ezaki Productions / Ohsawa Office, Kyosen Ohashi Office, Gekidan 21seiki FOX, Production Baobab |
| 1228–1278 | ●スタッフ | ● Staff |
| 1279–1379 | プロデューサー 北尾剛三 / シナリオ 井出安軌 (DessinDoll) 河野純子 | Producer Gozo Kitao / Scenario Yasunori Ide (DessinDoll), Junko Kawano |
| 1380–1477 | キャラクターデザイン 松原秀典 (スタジオえびす) / 企画 河野純子 | Character Design Hidenori Matsubara (Studio Ebisu) / Planning Junko Kawano |
| 1538–1651 | ディレクター 宮内克明 / プログラム 宮内克明 堀切道生 秋元望 水谷"うっちー"敦 垣地興司 猪川裕生 SHUTARO | Director Katsuaki Miyauchi? / Programming ... Michio Horikiri, Nozomu Akimoto, Atsushi "Ucchii" Mizutani, Koji Kakichi?, Hiroki Ikawa?, SHUTARO |
| 1652–1766 | グラフィック 岡村隆子 河野純子 木村美保子 坪山優史 小池智久 鈴木義之 室井アイ 猿田雅之 | Graphics Takako Okamura, Junko Kawano, Mihoko Kimura, Masashi Tsuboyama?, Tomohisa Koike, Yoshiyuki Suzuki, Ai Muroi, Masayuki Saruta |
| 1828–1939 | オープニングアニメーション 絵コンテ 井出安軌 (DessinDoll) / CGアニメーション 外山マコト 村上貴英 はらなおみ | Opening Animation: Storyboard Yasunori Ide (DessinDoll) / CG Animation Makoto Toyama, Takahide Murakami?, Naomi Hara |
| 1940–2050 | エンディング 今泉"サルバドール"健一郎 / パッケージ・プロダクトデザイン 野澤由美子 | Ending Animation Kenichiro "Salvador" Imaizumi / Package & Product Design Yumiko Nozawa |
| 2101–2192 | 音楽 田廻弘志 / 効果音 関根智雄 / サウンドプログラマ AKT / 音声編集 笠井秀樹 | Music Hiroshi Tamawari / Sound Effects Tomoo Sekine? / Sound Programmer AKT / Voice Editing Hideki Kasai |
| 2193–2272 | ブッキングコーディネート 阪上登 / サウンドエンジニア いもほれいまい | Booking Coordinator Noboru Sakaue / Sound Engineer Imohore Imai |
| 2273–2353 | オープニング/エンディングテーマ プロデューサー マイケル前沢 (KME) / コーディネーター 青柳文恵 (KME) | Opening/Ending Theme: Producer Michael Maesawa (KME) / Coordinator Fumie Aoyagi (KME) |
| 2404–2511 | オープニングテーマ「きっと、ずっと」 歌 國府田マリ子 / 作詞 PONとツインビーRPG作詞委員会 / 作曲 田廻弘志 ながつきまろん / 編曲 亀田誠治 | Opening Theme "Kitto, Zutto": Vocals Mariko Koda / Lyrics PON & the TwinBee RPG Lyrics Committee / Music Hiroshi Tamawari, Maron Nagatsuki / Arrangement Seiji Kameda |
| 2512–2622 | エンディングテーマ「あいことばはBe!!」 歌・作詞 國府田マリ子 / 作曲 松原みき / 編曲 亀田誠治 | Ending Theme "Aikotoba wa Be!!": Vocals, Lyrics Mariko Koda / Music Miki Matsubara / Arrangement Seiji Kameda |
| 2673–2765 | スペシャルサンクス 童夢 劉輝久 佐藤幸裕 | Special Thanks Domu?, Teruhisa Ryu?, Yukihiro Sato |
| 2766–2858 | エグゼクティブプロデューサー 北上一三 | Executive Producer Kazumi Kitaue |

## Pipeline
`tools/fmv.py render` (build.py calls it; cached in work/fmv/out/END_WS.STR, re-rendered when fmv.py changes):
per card, the Japanese text mask from its key frame; card range = frames where those lines show (correlation
with the key frame + brighter than the black around them); each line box is painted with the panel black and the
English drawn at the same line position (Arial 11 px, 4x supersampled, the key frame's text colour, scaled by the
measured fade). 2258 frames re-encoded by jPSXdec whole-frame replace on a copy of the 2048-byte file, stale
bitstream tails zeroed; build.py patches it with psxdisc (Form 2 XA sectors must be unchanged and are skipped).
`tools/fmv.py preview OUT` = key frames original | patched, decoded back.

## Verified 2026-12-15
- Decoded from build/twinbee.bin: identical to the render's decode; mean error vs the drawn frames 0.2 (worst 0.8);
  XA audio sectors untouched (0 changed). Preview: work/fmv/preview.png.
- In engine (PCSX-Redux): `tools/lua/movie.lua` redirects the boot Konami-logo movie seek into END_WS: the ending
  plays with "● Cast" and the first cast card in English (work/fmv/shots/engine_cast_card.png). It stops after the
  logo's 168 frames; the real ending trigger was not reached. Smoke: work/run/fmv_smoke ok.
