---
title: DOCX への変換
description: markdown の解説を DOCX（Word）にする手順と注意点。LibreOffice がない環境（Windows など）や、Word で配布したいときに、手順 5 で読む。
---

# DOCX への変換

markdown の解説を、配布用の DOCX にする。
LibreOffice を使わず、python-docx で直接作るので、LibreOffice が入っていない Windows でも使える。
`a5.md` を `solutions.docx` にしたときの試行錯誤をまとめてある。

## 仕組み

```
markdown ─(markdown-it-py)→ トークン ─(python-docx)→ DOCX
```

- 変換スクリプトは、このスキルの `scripts/md2docx.py`。依存は PEP 723 で書いてあり、`uv run` で動く。
- 数式（行頭の `$$ ... $$`）は、`md2odt.py` の関数をそのまま使って画像にする。書き方は [formulas.md](formulas.md)。
- フォントは `scripts/figkit/env.py` が選ぶ（ODT と同じ）。
- 実行は、プロジェクトのルートで行う。使い方は `md2odt.py` と同じ。

  ```bash
  uv run %{SKILL_ROOT_DIR}/scripts/md2docx.py %{EXAM_DIR}/intermediates/a5.md %{EXAM_DIR}/intermediates/a6.md -o %{EXAM_DIR}/solutions.docx
  ```

  - 複数の md は 1 つの DOCX にまとめ、2 つ目からは先頭の `# 見出し` でページを改める。
  - 出力は試験ディレクトリ直下に、名前は `solutions.docx` にする。

## 見た目の確認

DOCX を ZIP として開き、`word/styles.xml` の `w:docDefaults` を調べる。`w:rFonts` の `w:eastAsia` が選んだ日本語フォント、`w:lang` の `w:eastAsia` が `ja-JP` になっているか確かめる。`word/stylesWithEffects.xml` があれば、同じ設定か確認する。

```bash
uv run %{SKILL_ROOT_DIR}/scripts/md2docx.py %{A_MD_FILES} -o %{EXAM_DIR}/solutions.docx --pdf %{EXAM_DIR}/intermediates/solutions.pdf
uv run %{SKILL_ROOT_DIR}/scripts/pdf2png.py %{EXAM_DIR}/intermediates/solutions.pdf -o %{EXAM_DIR}/intermediates/check --dpi 100 --sheet
```

- `--pdf` は、LibreOffice があればそれで、なければ（Windows で）Word で PDF にする。Word は pywin32 経由で、画面に出さずに動かす。
- `--sheet` で全体を確認する（12 ページごとに 1 枚）。表や図の崩れに加えて、「余白の多いページ」と表示されたページで、大問の末尾の 1〜2 行だけが溢れていないかも確かめる。
- 確認用の PDF は `intermediates/solutions.pdf` に出す。ユーザーが配布用の PDF も求めたときは、`%{EXAM_DIR}/solutions.pdf` に出す。
- Word もないときは PDF を作れない。DOCX だけ作り、ユーザーに開いて確認してもらう。

## 対応する記法

見出し（`#`〜`####`）、段落、太字・斜体・インラインコード、箇条書き（3 段まで入れ子）・番号付きリスト、引用、表、コードブロック、画像、水平線、数式（`$$`）。
リンクは文字だけ残す。

## 起きた問題と対処

| 問題 | 原因 | 対処 |
|---|---|---|
| 日本語フォントを指定しても東アジア言語が英語になった | 標準テンプレートの言語設定が残った | 通常のスタイルと効果付きスタイルの既定値に、選んだ日本語フォントと `ja-JP` を指定する。テーマの東アジア言語もそろえる |
| 7 ページになった（ODT は 4 ページ） | 行送りを倍数（1.18）で指定すると、字の上下の余白が大きいフォント（Noto Sans JP）で行が広がる | 行送りを固定値（`LINE_PT` = 16pt）にした。4 ページになった |
| 行送りを固定値にすると、画像が切れる | 固定値の行の高さに画像が収まらない | 画像と数式の段落だけ、行送りを 1 行（single）に戻す |
| 表が縦に長くなった | python-docx の表は列幅が均等 | 列幅を、各列の文字数に合わせて本文幅に割り振る（`col_widths`） |
| 列幅を指定しても、狭い列の見出しが折り返した | 見出しの字数を考えていなかった | 見出しの字数から最低幅を決める。幅はセル（`tcW`）と表の格子（`gridCol`）の両方に入れる |
| 縦長の図が 1 ページを占めた | 図の幅だけを決めていた | 高さを `IMG_MAX_HEIGHT`（9.5cm）までにする |
| 引用ブロック内の箇条書きで、左罫線と字下げがずれた | `List Bullet` などのぶら下げ字下げに、引用用の左字下げを重ねた | 引用ブロックを、左にアクセント罫線と背景色を付けた 1×1 の枠なし表にする |
| 2 つ目以降の番号付きリストが 1 に戻らず連番になった | 組み込みの `List Number` スタイルが同じ番号定義（`numId`）を共有している | 番号付きリストを開くたびに、`startOverride` を付けた新しい `numId` を割り当てる |
| 太字にならず、`**` がそのまま見えた | 太字の端にかっこがあり、外側に文字が続いていた（`**「水」**と`）。または、太字の中に斜体を入れ子にしていた（`***y* ＝ 4*x***`） | 変換前に `unrendered_bold` で検出し、行番号を出してエラーで止める。DOCX は作らない。原稿を直してから変換し直す（[explanation-style.md](explanation-style.md) の「ODT・DOCX 変換を見据えた記法」） |

ODT と同じく、表は行の途中でページを分けない（`cantSplit`）。ページをまたいだときは、見出し行を繰り返す（`tblHeader`）。

## スタイルの調整

`md2docx.py` の先頭の定数で変える。

- 行送り：`LINE_PT`（窮屈なら 17〜18）
- 図の大きさ：`IMG_WIDTH`、`IMG_MAX_HEIGHT`
- 見出しの大きさ：`HEADING_SIZES`
- 色：`ACCENT`、`H2_BG` など
