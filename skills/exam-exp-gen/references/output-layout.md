---
title: 成果物のレイアウト
description: 試験ディレクトリの構成と、問題の書き起こし（q*.md）の書式。手順 1〜2 で読む。
---

# 成果物のレイアウト

## ディレクトリ

試験ごとにディレクトリを作る。名前は `YYYYMMDD` か `YYYYMMDD_%{EXAM_LABEL}`。

```
%{EXAM_DIR}/
├── %{SOURCE_NAME}.pdf            # スキャン PDF（入力）
├── %{ANSWER_NAME}.pdf            # 答案用紙のスキャン PDF（入力。判定するときだけ。grading.md）
├── solutions.odt         # 解説のアウトプット（任意）。全大問の解説を 1 つにまとめたもの（DOCX なら solutions.docx）
├── solutions.pdf         # 配布用の PDF（任意。ユーザーが配布用 PDF を求めたときだけ）
└── intermediates/        # 作成途中のファイル
    ├── a0.md               # 全体の総合評価・講評・学習アドバイス（任意。複数大問を横断してまとめるとき）
    ├── q%{NUM}.md          # 問題の書き起こし
    ├── a%{NUM}.md          # 解説
    ├── figs/               # 図を作るスクリプト（1 つの図に 1 つ。figures.md）
    │   ├── q%{NUM}_fig_*.py
    │   └── a%{NUM}_fig_*.py
    ├── images/             # 画像類
    │   ├── page-%{PAGE_NO}.png        # PDF のページ画像
    │   ├── answer-*.png        # 答案用紙のページ画像・拡大画像（判定するとき。--rotate、--crop）
    │   ├── q%{NUM}_fig_*.png   # 問題に載っている図（切り出し）
    │   └── a%{NUM}_fig_*.png   # 解説用に作った図
    ├── solutions.pdf       # 変換後の確認用 PDF（--pdf）
    └── check/              # 確認用 PDF をページ画像にしたもの
```

- 番号は大問の番号。例：問題 5 なら `intermediates/q5.md`、`intermediates/a5.md`。
- 大問の中に独立した長文・英作文などの小問群（〔1〕〔2〕など）が複数あり、1 ファイルにすると見出し階層が深くなるときは、`intermediates/q%{NUM}_%{SUB_NUM}.md`、`intermediates/a%{NUM}_%{SUB_NUM}.md` に分けてよい。ODT・DOCX に変換するときは、ファイルごとに改ページされる。
- 作成途中の md と画像は、`intermediates/` 以下に置く。md は `intermediates/` 直下、画像は `intermediates/images/`。
- 解説のアウトプット（`solutions.odt` または `solutions.docx`、配布用の PDF を求められたときは `solutions.pdf`）は、試験ディレクトリ直下に置く。`intermediates/` には出さない。確認用の `solutions.pdf` と `check/` は `intermediates/` に置く。
- `intermediates/` と `intermediates/images/` は、スクリプトが自動で作る。`figs/` は、図のスクリプトを書くときに作る。
- 図の PNG は、`figs/` にある同じ名前のスクリプトから作られる。PNG だけを手で直さない。
- md と画像は同じ `intermediates/` 以下にあるので、md からは `images/…` と書いて参照する。
- 試験ディレクトリは、プロジェクトのルート直下に置く。

## q*.md の書式

```markdown
# 問題 5

%{INTRO}

## 実験

- ㋐ …

### 図

![図の説明](images/q5_fig_cup.png)

### 表

| … |

## Q.1

%{QUESTION_TEXT}
```

- 大見出しは `# 問題 %{NUM}`、設問は `## Q.%{SUB_NUM}`。
  原本の設問が `(1)`、`(2)` の形なら、見出しも `## (1)`、`## (2)` と原本に合わせる。小問の ①② は本文に書く。
- 原本の斜体の文字（*n*、*x* など）は、`*n*` のように斜体で写す。
- 選択肢は箇条書きで、`ア　…` の形に書く。
- 原本で取り消されている設問は `~~…~~` で残す。
- 読み取りに迷った箇所は、本文に書かず、ユーザーに確認する。

## a*.md

大問ごとに `intermediates/a%{NUM}.md` を 1 つ作る（`q%{NUM}.md` と同じ場所、同じ番号）。
解説の構成は [explanation-style.md](explanation-style.md) を参照する。
