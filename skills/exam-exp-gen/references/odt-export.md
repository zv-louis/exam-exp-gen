---
title: ODT への変換
description: markdown の解説を ODT にする手順、uv の環境、LibreOffice の制約と対処。手順 5 で読む。
---

# ODT への変換

markdown の解説を、配布用の ODT にする。
`a5.md` を `a5.odt` にしたときの試行錯誤をまとめてある。

## 仕組み

```
markdown ─(python-markdown)→ HTML ─(LibreOffice)→ ODT ─(zip を書き換え)→ 完成
```

- 変換スクリプトは、このスキルの `scripts/md2odt.py`（`%{SKILL_ROOT_DIR}` は SKILL.md のある場所）。
- 前提は uv と LibreOffice。pandoc など、pip で入らない外部コマンドは使わない。
- スクリプトには **inline metadata（PEP 723）で依存（`markdown`、`markdown-it-py`、`matplotlib`、`lxml`）を書いてある。** `uv run` で実行すれば、依存は uv が自動で用意する。
  仮想環境を作る必要も、`uv pip install` する必要もない。
  ほかのパッケージが必要になったら、スクリプト先頭の `dependencies` に足す。
- 本文のフォントと LibreOffice の場所は、OS に合わせて `scripts/figkit/env.py` が探す（[figures.md](figures.md) の「フォント」）。
  LibreOffice が見つからないときは、環境変数 `EXAM_EXP_GEN_SOFFICE` に実行ファイルのパスを入れる。
  例：macOS は `/Applications/LibreOffice.app/Contents/MacOS/soffice`、Windows は `C:/Program Files/LibreOffice/program/soffice.exe`（どちらも自動で探す場所）。
- 実行は、プロジェクトのルートで行う。

  ```bash
  uv run %{SKILL_ROOT_DIR}/scripts/md2odt.py %{EXAM_DIR}/intermediates/a5.md -o %{EXAM_DIR}/solutions.odt
  ```

  `-o` を省くと、md と同じ場所（`intermediates/`）に ODT ができる。解説のアウトプットは試験ディレクトリ直下に出すので、`-o` で指定する。
  画像は md からの相対パスで読む（md と画像はどちらも `intermediates/` 以下にあるので、md には `images/…` と書く）。
- **複数の md は、1 つの ODT にまとめられる。** 大問ごとに `a%{NUM}.md` を作った試験は、次のようにまとめる（出力先は `-o` で指定）。

  ```bash
  uv run %{SKILL_ROOT_DIR}/scripts/md2odt.py %{EXAM_DIR}/intermediates/a5.md %{EXAM_DIR}/intermediates/a6.md %{EXAM_DIR}/intermediates/a7.md -o %{EXAM_DIR}/solutions.odt
  ```

  - 2 つ目以降の md は、先頭の `# 見出し` からページを改める。
  - 配布用の ODT は、特に指定がなければこの形（試験ごとに 1 ファイル、名前は `solutions.odt`）にする。大問ごとの ODT は作らない。
- LibreOffice の呼び出し部分は次のとおり（`run_soffice`）。
  使い捨てのプロファイル（`-env:UserInstallation`）で動かすので、LibreOffice を開いたままでも変換できる。

  ```bash
  soffice -env:UserInstallation=%{TMP_DIR} --headless --infilter="HTML (StarWriter)" --convert-to odt:writer8 --outdir %{OUT_DIR} %{INPUT_HTML}
  ```

## 数式

- 行頭の `$$ ... $$` は、変換時に自動で画像にして ODT に埋め込む。書き方は [formulas.md](formulas.md)。
- 数式の描画には matplotlib を使う（依存には入れてあるので、追加の準備は要らない）。
- 画像は HTML の `width`・`height` 属性で大きさを決めている（CSS が効かないため）。`EQ_FONT_PT` が、そのまま式の文字の pt になる。
- 式が描けないときは、終了コード 1 でエラーを出して止まる。ODT は作られない。

## 大事な注意点

- **LibreOffice の HTML 取り込みは CSS をほとんど無視する。** 効くのは `font-family` と `font-size` 程度。
  見た目を変えたいときは、次のどちらかにする。
  1. HTML の属性（`width`、`border` など）で指定する。
  2. 変換後に ODT 内のスタイルを直接書き換える。
- `@page { margin: ... }` を CSS に書いても、取り込み時には反映されない。ページ余白は `styles.xml` 側で変える。
- ODT は zip 形式。書き換えて保存し直すとき、**`mimetype` を先頭に置き、無圧縮のまま** にする。
  `zipfile.writestr(info, data, compress_type=info.compress_type)` で元の順序と圧縮方式を保つ。

## 起きた問題と対処

| 問題 | 原因 | 対処 |
|---|---|---|
| 日本語フォントを指定しても、既定の言語とフォントに中国語が残った | LibreOffice が HTML の取り込み時に環境の既定値を使った | 変換後に東アジア言語を日本語にし、既定の和文フォントを本文にそろえる。等幅フォントと記号用フォントは保つ |
| 画像が ODT に入らない恐れがあった | HTML の相対パス画像は、リンクのままになる可能性がある | PNG を base64 の data URI にして HTML に埋め込む。変換後の ODT の `Pictures/` に入ることを確認済み |
| 画像が用紙幅をはみ出して切れた | CSS の `max-width` が無視される | `<img>` に `width` と `height` の属性を付ける。縦横比は PNG ヘッダ（IHDR）から計算 |
| 表に罫線が出ない | CSS の `border` が無視される | `<table border="1" cellspacing="0" cellpadding="3">` と属性で指定する |
| 行送りが広い（6ページになった） | CSS の `line-height` と余白が無視され、`Standard` スタイルが 160% のままだった | 変換後に `styles.xml` と `content.xml` の値を書き換える。6ページが4ページになった |
| 表が 1 行目の途中でページをまたぎ、次のページの先頭に空行が出た | LibreOffice が表をページの途中で分割した | 変換後に `content.xml` の `<style:table-properties>` へ `style:may-break-between-rows="false"` を足し、表を分けないようにした（`STYLE_PATCHES` に入れてある） |
| 上書きしようとして、`SfxBaseModel::impl_store ... failed`（Abort Code:27）で止まった | 出力先の ODT が LibreOffice で開かれたままで、ロックされていた（`.~lock.%{名前}.odt#` が残る） | 変換の前にロックファイルを調べ、あれば「閉じてからやり直す」と表示して止まる（`check_not_open`）。ユーザーが開いているときは、こちらで閉じない。別の名前で作って内容を確かめ、閉じてもらってから上書きする |
| 見出しだけ明朝体になった | 本文用のフォント指定が見出しに効かない | CSS で `h1`〜`h4`、`th`、`td` にも `font-family` を指定する |
| 箇条書きの入れ子が親の番号付きリストに吸収され、番号がずれた | `python-markdown` は半角スペース 4 つの字下げを入れ子とみなすため、2〜3 スペースの箇条書きがフラット化された | 入れ子の箇条書きは半角スペース 4 つで字下げする。番号付きリストの下に長い箇条書きを置くときは、小見出し（`####`）に分ける |
| 表が罫線のある表にならず、パイプ記号（`\|`）のまま地の文になった | 表の直前に空行がなく、`python-markdown` が表として認識しなかった | 見出しや本文の直後に表を置くときは、必ず 1 行空ける |
| 引用ブロック（`>`）内の複数段落が 1 段落につながった | 連続した `>` 行は 1 つの段落としてまとめられる | 引用内で段落を分けたいときは、間に空の `>` 行を入れる |
| 箇条書きの太字見出しと説明文がスペース 1 つでつながった | 太字行の直後に改行だけ置くと、同じ段落の続きとして連結される | 太字見出しの直後に「：」を置いて同じ行に続けるか、段落を分ける |
| 単答中心の大問で、末尾の 1〜2 行だけ次ページに溢れた | 「模範解答例」と「まとめ」の表が 2 つ連続して縦に長くなった | 単答の模範解答例は 1 行の箇条書きにするかまとめの表と兼ねる（[grading.md](grading.md)） |
| 途中式が縦に間延びしてページ数が増えた | 連続する途中式を 1 行ごとに別々の `$$ ... $$` に分けた | 連続する途中式は 1 つの `$$ ... $$` の中で `\\` で区切る |
| 数式内に `\text{...}` や `\mathrm{日本語}`、本文中にインライン `$...$` が混ざった | LaTeX 慣習の記法がそのまま入り、字形欠けや未変換が起きた | 変換前に `extract_formulas` と `render_formula` で検出し、エラーで止めるようにした |
| 引用ブロック内の箇条書きで、左罫線が段落ごとに分かれてずれ、背景色も消えた | LibreOffice の HTML 取り込みが `blockquote` 内のリストの左罫線を段落単位で分割した | `blockquote` を 1×1 の枠なし表に置き換え、変換後にセルの余白（`fo:padding`）を足す |
| ODT では太字なのに、DOCX とプレビューでは `**` がそのまま見えた | 太字の端にかっこがあり、外側に文字が続いていた（`**「水」**と`）。または、太字の中に斜体を入れ子にしていた（`***y* ＝ 4*x***`）。`python-markdown` は太字にするが、CommonMark では太字にならない | 変換時に `unrendered_bold` で検出し、警告を出す（ODT は作る）。原稿の直し方は [explanation-style.md](explanation-style.md) の「ODT・DOCX 変換を見据えた記法」 |
| 40 ページを超える文書で、一覧画像の文字がつぶれて崩れに気づけなかった | 全ページを 1 枚に並べていた | `--sheet` を 12 ページごとに分け、余白の多いページも表示するようにした |

## スタイルの調整

書き換える場所は `styles.xml` と `content.xml`。
`md2odt.py` の `STYLE_PATCHES` に「置換前 → 置換後」の組を並べてある。

- 行送り：`fo:line-height="160%"` → `118%`
- 段落や見出しの上下の余白：`fo:margin-top`、`fo:margin-bottom`
- ページ余白：`Mpm1` の上下 2cm → 1.5cm

行送りが窮屈なら、`118%` を `130%` 程度に上げる。

## 見た目の確認

ODT を ZIP として開き、`styles.xml` と `content.xml` を調べる。既定の段落で `style:font-name-asian` が選んだ日本語フォント、`style:language-asian` が `ja`、`style:country-asian` が `JP` になっているか確かめる。本文・見出し・表で別の言語に上書きされていないかも見る。

ODT を目で見るために、PDF にしてから画像にする。
確認用の PDF と画像は `intermediates/` に置く（試験ディレクトリ直下には出さない）。ただし、ユーザーが配布用の PDF も求めたときは、`%{EXAM_DIR}/solutions.pdf` に出す。

```bash
uv run %{SKILL_ROOT_DIR}/scripts/md2odt.py %{A_MD_FILES} -o %{EXAM_DIR}/solutions.odt --pdf %{EXAM_DIR}/intermediates/solutions.pdf
uv run %{SKILL_ROOT_DIR}/scripts/pdf2png.py %{EXAM_DIR}/intermediates/solutions.pdf --info     # ページ数
uv run %{SKILL_ROOT_DIR}/scripts/pdf2png.py %{EXAM_DIR}/intermediates/solutions.pdf -o %{EXAM_DIR}/intermediates/check --dpi 70 --sheet
```

- `--sheet` を付けると、全ページを並べた `page-sheet.png` もできる。12 ページを超えると、`page-sheet-1.png`、`page-sheet-2.png` … に分かれる。全体の崩れを一度に確認できる。
- `--sheet` は、内容がページの上半分で終わるページを「余白の多いページ」として表示する。そのページを開き、大問の末尾の 1〜2 行だけが溢れていないかを見る。大問の終わりで自然に空いたページは、直さなくてよい。
- 低い解像度（50dpi）で見ると、文字が実際より小さく見える。最初「文字が小さすぎる」と誤認した。確認は 70dpi 以上で行う。

## 残っている課題

- 表を分けない設定にしたので、表がページ下端に来ると、表ごと次のページに送られ、ページ下に空きが残る。
  ページ全体より大きい表は、この設定では収まらない。その場合は表を 2 つに分ける。
- 表の導入文と表が別のページに分かれることがある。
- 表の直後に続く箇条書き（まとめ）は、表との間の余白が狭い。
- さらにページ数を減らすなら、図を小さくするか、表を簡略にする。

## 採用しなかった代替案

- **pandoc**：外部コマンドで、OS によっては入らないため使わない（プロジェクトの方針）。
- **odfpy** による ODT の直接生成：スタイルを完全に制御できるが、markdown の解析を自前で書く必要がある。DOCX は、この方針で python-docx を使って作っている（[docx-export.md](docx-export.md)）。
