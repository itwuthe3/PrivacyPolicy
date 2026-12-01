# 漢字の書き順データ(KanjiVG をもとに作成)

「まなびのたね」で使っている、小学1〜3年の漢字440字の書き順データです。
KanjiVG をもとに作りました。元のデータと同じ **クリエイティブ・コモンズ 表示-継承 3.0(CC BY-SA 3.0)** で提供します。

| ファイル | 内容 |
|---|---|
| [`App/Resources/kanji_strokes.json`](App/Resources/kanji_strokes.json) | 書き順データ(アプリに入っているものと同じ) |
| [`tools/convert_kanjivg.py`](tools/convert_kanjivg.py) | KanjiVG の SVG から、このデータを作るスクリプト |
| [`tools/data/stroke_fixes.json`](tools/data/stroke_fixes.json) | 書き順を直した字の記録(直していなければ空) |
| [`tools/data/kyoiku_kanji.txt`](tools/data/kyoiku_kanji.txt) | 対象の字の一覧(学年別漢字配当表の小1〜小3) |
| [`COPYING`](COPYING) | CC BY-SA 3.0 の全文(KanjiVG に付いているもの) |

## 元のデータとライセンス

- 元のデータ: KanjiVG(https://kanjivg.tagaini.net)。Copyright (C) 2009-2026 Ulrich Apel。
- ライセンス: CC BY-SA 3.0。全文は `COPYING`、要約は https://creativecommons.org/licenses/by-sa/3.0/ 。

## 変えたところ

- SVG の曲線を、点の列(109×109 の座標を10倍した整数)に変えました。
- 書き順を直した字は `tools/data/stroke_fixes.json` に記録しています。

## 作り方

KanjiVG のリリース(r20260714)の `kanji` フォルダを用意して、このフォルダで次を実行します。

```
python3 -I tools/convert_kanjivg.py <KanjiVG の kanji フォルダ>
```

## このデータの使い方について

このフォルダのデータとスクリプトは、アプリの利用規約にかかわらず、CC BY-SA 3.0 の範囲で自由に使えます。
アプリのほかの部分(プログラム・絵・音声)は、このライセンスの対象ではありません。
