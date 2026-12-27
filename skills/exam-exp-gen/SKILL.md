---
name: exam-exp-gen
description: >
  試験問題（PDF・画像・テキスト）を読み込み、解説を markdown で生成し、必要なら ODT・DOCX にするスキル。
  答案用紙があれば、書かれた解答の正誤を判定して解説に載せる。
  「この問題の解説を作って」「試験問題を解説して」「過去問の解説を書いて」「解説を docx（または odt）にして」「答案の正誤を判定して」といった依頼で使う。
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(uv run:*)
---

# 試験問題の解説生成スキル

試験問題を読み込み、解説文書を作るスキル。

## プレースホルダー

この SKILL.md と references では、実行時に値が決まるものを `%{...}` で書く。  
シェルの変数（`${...}`）と混同しないよう、`$` ではなく `%` にしてある。  
コマンドを実行するときは、値に置き換えて書く。`%{...}` のまま実行しない。
一覧は [references/placeholders.md](references/placeholders.md) にある。まず次の 3 つを押さえる。

| 名前 | 意味 |
|---|---|
| `%{SKILL_ROOT_DIR}` | このスキルのルート。SKILL.md のある場所 |
| `%{EXAM_DIR}` | 試験ディレクトリ。試験ごとに 1 つ作る |
| `%{NUM}` | 大問の番号（問題 5 なら `5`） |

## 成果物の置き場所

- 作成途中のファイルは、`%{EXAM_DIR}/intermediates/` に置く。
  - 問題・解説の md（`q%{NUM}.md`、`a%{NUM}.md`）は `intermediates/` 直下。大問の中に独立した小問群（〔1〕〔2〕など）が複数あるときは、`q%{NUM}_%{SUB_NUM}.md`・`a%{NUM}_%{SUB_NUM}.md` に分けてよい。複数大問を横断する総合評価・学習アドバイスを作るときは `intermediates/a0.md` に置く。
  - 画像類（PDF のページ画像、図、切り出した画像）は `intermediates/images/`。
  - 図を作るスクリプトは `intermediates/figs/`。
- 解説のアウトプット（`solutions.odt` または `solutions.docx`、配布用の PDF を求められたときは `solutions.pdf`）は、`%{EXAM_DIR}` 直下に出す。
- `intermediates/` と `intermediates/images/` は、なければ作る。

学年・科目・読み手は、作成依頼に従う。スキルでは特定しない。読み手の指定がなければ、書き始める前にユーザーに確認する（手順 1）。

## 全体の流れ

1. **入力を確認する**：試験ディレクトリと、その中の PDF・画像を特定する。
2. **問題を書き起こす**：`intermediates/q%{NUM}.md` を作る。
3. **解説を書く**：`intermediates/a%{NUM}.md` を作る。答案用紙があるときは、答案の判定も書く（手順 3-2）。
4. **図を作る**：必要な図を `intermediates/images/` に作り、md から参照する。
5. **（任意）ODT または DOCX に変換する**：解説のアウトプットとして、試験ディレクトリ直下に `.odt` か `.docx` を作る。
6. **（任意）レビューの指摘を反映する**：指摘を原本で確かめてから直す。

各段階の詳細は `references/` を参照する。

| 段階 | 参照する資料 |
|---|---|
| 1〜2 | [references/output-layout.md](references/output-layout.md) |
| 3 | [references/explanation-style.md](references/explanation-style.md) |
| 3-2 | [references/grading.md](references/grading.md)（答案の判定） |
| 2〜3 | [references/formulas.md](references/formulas.md)（数式・記号） |
| 4 | [references/figures.md](references/figures.md) |
| 5 | [references/odt-export.md](references/odt-export.md)（ODT）、[references/docx-export.md](references/docx-export.md)（DOCX） |

## 手順

### 1. 入力を確認する

- 試験ディレクトリ（`YYYYMMDD` または `YYYYMMDD_%{EXAM_LABEL}`）を特定する。
  指定がなければユーザーに聞く。
- 試験ディレクトリに案内ファイル（`index.md` など）や公式の解答・解説があるときは、最初に読んで前提・色分け・撮り直し資料の有無を確認する。
- スキャン PDF は画像として読む。
  図・表・設問番号・取り消し線など、読み取りにくい箇所は推測せず、ユーザーに確認する。
- **解説の対象と粒度は、問題から判断できないときは、書き始める前にユーザーに問い合わせる。**
  - 対象：どの大問・設問を解説するか。依頼に「すべて」などの指定がなく、PDF に複数の大問があるとき。
  - 読み手：学年と前提知識。依頼にも、試験ディレクトリの既存の解説にも指定がなければ、必ず聞く。推測や既定値で進めない。
    - 聞けないとき（ユーザーが「そのまま進めて」と言った場合など）だけ、試験の種類（高校入試など）から読み手を想定して進める。
    - 想定した読み手は、作業の最初のメッセージに書き、ユーザーが直せるようにする。ほかの試験ディレクトリの解説を、手がかりにしない。
  - 判定の範囲：答案用紙があるとき、どの設問を判定するか。依頼で範囲が決まらないとき。
  - 粒度：途中式をどこまで書くか、別解や発展を入れるか、図をどこまで作るか。依頼や既存の解説から決められないとき。
  - 問い合わせは、選択肢を添えて 1 回にまとめる。推奨があれば先頭に書く。
  - 依頼から判断できることは、聞かずに進める。聞くのは、答えで成果物が大きく変わるときだけにする。

- PDF は、`%{EXAM_DIR}/intermediates/images/` にページ画像（`page-1.png`、`page-2.png` …）として書き出して読む（ディレクトリは自動で作られる）。

  ```bash
  uv run %{SKILL_ROOT_DIR}/scripts/pdf2png.py %{EXAM_DIR}/%{SOURCE_NAME}.pdf -o %{EXAM_DIR}/intermediates/images
  ```

  既定の 200dpi は、図の切り出しにも使える解像度。読むだけなら `--dpi 120` でも足りる。PDF が複数あるときは、画像の上書きを防ぐため `--prefix` でファイルごとに頭文字を変える。
- 科目は理科に限らない（数学もある）。大問ごとに `intermediates/q%{NUM}.md`、`intermediates/a%{NUM}.md` を作る。

### 2. 問題を書き起こす

- `intermediates/q%{NUM}.md` に、問題文・図・表・選択肢を markdown で書き起こす。
- 書式は [references/output-layout.md](references/output-layout.md) に従う。
- 問題文の数式・記号は、原本のとおりに写す（[references/formulas.md](references/formulas.md)）。
- 書き起こしたら、原本と照合できるようユーザーに内容を見せ、確認を待つ。読み取りに迷った箇所があるときは、必ず確認を待つ。迷った箇所がなく、依頼が「解説まで作る」ことなら、見せたまま手順 3 に進んでよい。
- 国語の長文など問題文が長く、かつ原本や公式解説が手元にある状態で「答案の判定・講評・アドバイス」だけを求められたときは、`q%{NUM}.md` の書き起こしを省いて手順 3 に進んでよい。

### 3. 解説を書く

- `intermediates/a%{NUM}.md` に書く。構成と文体は [references/explanation-style.md](references/explanation-style.md) に従う。
- 対象読者の基礎的な理解を重視し、段階的に説明する。依頼に別の指定があれば、そちらに従う。
- 計算問題は途中式を省略しない。数値は問題文・表から取り直して検算する。
- 数式と記号は原本の記法を忠実に再現する。単純な式は Unicode の記号で、分数や根号などは行頭の `$$ ... $$` で書く（ODT・DOCX への変換時に自動で画像になる）。方針は [references/formulas.md](references/formulas.md)。
- 文体は [references/explanation-style.md](references/explanation-style.md) の「文体」に従う。読み手の学年で未習の公式を既習の前提にせず、触れるときは学年範囲内の解き方を先に示して発展コラムとして分ける。
- 書き終えたら、`natural-japanese` など日本語を整えるスキルが使える環境では、解説の文章の推敲に使ってよい。使えない環境では、この工程を省く。
  推敲の決まり（変えてよいもの、保つもの、見直し）は、[references/explanation-style.md](references/explanation-style.md) の「推敲」に従う。

### 3-2. （任意）答案を判定する

- 依頼に答案用紙（解答を書き込んだもの）があるときだけ行う。判定は、`a%{NUM}.md` の中に書く。
- 手順と書式は [references/grading.md](references/grading.md)。要点は次のとおり。
  - 判定する設問は、依頼の範囲だけにする。問題が手元にない設問は、判定しない。
  - 答案は、書いてあるとおりに読む。読めない字は、推測せずユーザーに確認する。
  - 向きの違うページは `pdf2png.py --rotate` で回し、手書きの数字・数式・文字は設問ブロックごとに 250〜300 dpi で `--crop` 拡大して読む。
  - 判定は 〇・△・✕ で書く。
  - 配点が問題用紙・答案用紙などに書かれているときだけ、得点を付ける。書かれていなければ（試験全体の満点だけが書かれている場合も含む）、点数は付けず、そのことを書く。配点を推測で決めない。
  - 本人の自己採点や誤答分析のメモがあるときは、本番の解答と区別して読み、分析への講評も書く。
  - 誤答・減点の箇所から、対象読者の理解度とつまずきやすいポイントを分析し、講評と解説の本文に反映する。
  - 冒頭に判定の表、設問ごとに講評、まとめの前に模範解答例を置く。記述設問がない、または 1 問だけの大問では、模範解答例の節を省いてよい。
  - 正答例の「〜がなければ不可」は、必要条件として読む。実際の採点と判定が割れたら、ユーザーへの報告に書く。
  - 複数大問の答案をまとめて評価するときは、全大問を横断する総合評価・講評・学習アドバイスを `intermediates/a0.md` にまとめてよい。

### 4. 図を作る

- 解説の理解に必要な図だけを作る。手順と方針は [references/figures.md](references/figures.md)。
- まず、図ごとに作り方を決める：A. 切り出し、B. 書き込み、C. データ図、D. 模式図。
  問題の図は再描画せず切り出す。写実的な絵と新しい地図は描かない。
- 図は 1 つずつスクリプト（`intermediates/figs/%{FIG_NAME}.py`）にし、`scripts/fig.py` で実行して `intermediates/images/` に PNG を作る。
- 作った画像は必ず開いて、文字の欠け・重なり、原本との一致、一直線であるべき線が折れ曲がっていないかを確かめる。

### 5. ODT または DOCX に変換する（任意）

- ユーザーが配布用の文書を求めたときだけ行う。
- 形式は、ユーザーの指定に従う。指定がなければ、LibreOffice があれば ODT、なければ DOCX にする（`fig.py --env` で確認できる）。
- 次の 4 つは、ODT と DOCX に共通する。
  - 大問が複数あるときは、すべての `intermediates/a%{NUM}.md` を **1 つの文書**（`%{EXAM_DIR}/solutions.odt` または `%{EXAM_DIR}/solutions.docx`）にまとめる。`intermediates/a0.md` があるときは先頭に並べる。大問ごとには作らない。
  - 文書は、試験ディレクトリ直下に出す。`intermediates/` には出さない。
  - 選んだ日本語フォントに合わせて、文書の東アジア言語を日本語（`ja-JP`）にする。変換後は各形式の「見た目の確認」に従い、既定のフォントと言語が一致しているか確かめる。
  - 変換時に `--pdf` で PDF も作り、`pdf2png.py --sheet` で 70dpi 以上の画像にして崩れを確認する。「余白の多いページ」と表示されたページは、開いて見る。確認用の PDF は `intermediates/solutions.pdf` に出す。ユーザーが配布用の PDF も求めたときは、`%{EXAM_DIR}/solutions.pdf` に出す。
- **ODT のとき**は `scripts/md2odt.py` を使う。LibreOffice が必須。手順と注意点は [references/odt-export.md](references/odt-export.md)。
  LibreOffice は CSS をほとんど無視するため、見た目は HTML 属性と変換後のスタイル書き換えで整える。
- **DOCX のとき**は `scripts/md2docx.py` を使う。LibreOffice は要らない。手順は [references/docx-export.md](references/docx-export.md)。

### 6. レビューの指摘を反映する（任意）

- ユーザーが、ほかの人や AI によるレビューを渡したときだけ行う。
- 指摘は、そのまま信じない。1 件ずつ、問題・答案・正答例の原本と照合する。図の指摘は、原本の画素で測る。
- 正しい指摘だけを直す。同じ種類の誤りが、ほかの大問にもないか探す。
- 誤っている指摘は、直さない。
- 直したあと、判定の表・まとめの表・`a0.md` の数と記述をそろえる。文書を作ってあれば、変換し直して見た目を確かめる。
- ユーザーには、直したものと、採用しなかったもの（理由を添える）を分けて報告する。

## 実行環境

Linux・macOS・Windows のどれでも動くようにする。

- 前提は **uv**。**LibreOffice**（Windows では Word でもよい）は推奨で、確認用 PDF を作るのに使う。ODT に変換するときは LibreOffice が必須。DOCX は LibreOffice なしで作れる（確認用の PDF は、LibreOffice がなければ Word で作る）。ほかのコマンド（pdftoppm、pandoc、ImageMagick など）は使わない。
- スクリプトはすべて、プロジェクトのルートから `uv run %{SCRIPT}` で実行する。
  依存は各スクリプトの先頭に PEP 723 の inline metadata で書いてあり、uv が自動で用意する。仮想環境の作成や `pip install` は要らない。
- 新しくスクリプトを作るときも、PEP 723 で依存を書き、`uv run` で動くようにする。依存は pip で入るものに限る。
- OS ごとの違い（日本語フォント、LibreOffice の場所、コンソールの文字コード）は `scripts/figkit/env.py` で吸収する。
  使われるものは `uv run %{SKILL_ROOT_DIR}/scripts/fig.py --env` で確認できる。見つからないときは、表示に従って環境変数で指定する。
- パスは `/` で区切って書く（Windows の PowerShell でも通る）。ディレクトリは各スクリプトが作るので、`mkdir` は要らない。

| スクリプト | 用途 |
|---|---|
| `scripts/pdf2png.py` | PDF をページ画像にする（手順 1、答案を読む 3-2、変換後の確認）。`--rotate` で向きを直し、`--crop` で拡大する |
| `scripts/fig.py` | 図のスクリプトを実行する（手順 4） |
| `scripts/figkit/` | 作図の共通部品と、OS ごとの違いの吸収 |
| `scripts/md2odt.py` | md を ODT にする（手順 5） |
| `scripts/md2docx.py` | md を DOCX にする（手順 5。LibreOffice は要らない） |

## パスの書き方

- このスキルのファイルは、SKILL.md のある場所（`%{SKILL_ROOT_DIR}`）からの相対パスで参照する。
- 成果物は、プロジェクトのルートからの相対パスで扱う。
- プロジェクト名や、特定の試験ディレクトリ名は、手順に書かない。

## 守ること

- 解説の対象や粒度が判断できないまま書き始めない。迷ったら、先に聞く（手順 1）。
- 答案は、書いてあるとおりに読む。誤りを直して読まない。読めない字は、確認する。
- 問題の内容を書き換えない。誤字や取り消しがあれば、そのまま書き起こして注記する。
- 答えは、問題文と表から導けることを確認してから書く。
- レビューの指摘は、原本で確かめてから直す（手順 6）。
- 試験ディレクトリの外にファイルを作らない。
