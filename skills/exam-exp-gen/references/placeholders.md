---
title: プレースホルダー
description: SKILL.md と references で使うプレースホルダーの一覧。`%{...}` の意味がわからないときに読む。
---

# プレースホルダー

SKILL.md と references では、実行時に値が決まるものを `%{...}` で書く。
シェルの変数（`${...}`）と混同しないよう、`$` ではなく `%` にしてある。コマンドを実行するときは、値に置き換えて書く。`%{...}` のまま実行しない。

## パス

| 名前 | 意味 | 例 |
| --- | --- | --- |
| `%{SKILL_ROOT_DIR}` | スキルのルートディレクトリ。SKILL.md のある場所 | `skills/exam-exp-gen`、`.claude/skills/exam-exp-gen` |
| `%{PROJECT_DIR}` | このプロジェクトのルートディレクトリ | |
| `%{EXAM_DIR}` | 試験ディレクトリ。試験ごとに 1 つ作る | `20250115`、`20250115_A高校` |
| `%{EXAM_LABEL}` | 試験ディレクトリ名の `YYYYMMDD_` の後ろ。学校名など | |
| `%{SOURCE_NAME}` | 原本のファイル名（拡張子を除く） | |
| `%{ANSWER_NAME}` | 答案用紙のファイル名（拡張子を除く） | |
| `%{TMP_DIR}` | 一時フォルダ | |
| `%{OUT_DIR}` | 出力先のフォルダ | |
| `%{INPUT_HTML}` | 変換元の HTML ファイル | |

## ファイル名の一部

| 名前 | 意味 | 例 |
| --- | --- | --- |
| `%{NUM}` | 大問の番号 | 問題 5 なら `5`（`q5.md`） |
| `%{SUB_NUM}` | 設問・小問群の番号 | `1`（`## Q.1`、`q2_1.md`） |
| `%{PAGE_NO}` | PDF のページ番号（1 始まり） | `page-2.png` の `2` |
| `%{FIG_NAME}` | 図の名前。図のスクリプトと PNG の名前をそろえる | `a5_fig_dewpoint` |
| `%{EQ_NAME}` | 数式の名前。数式の画像のスクリプトと PNG の名前をそろえる | `a5_eq_xxx` の `xxx` |
| `%{PREFIX}` | `pdf2png.py` が付けるファイル名の頭 | `page` |

## コマンドの引数

| 名前 | 意味 |
| --- | --- |
| `%{SCRIPT}` | `uv run` で実行するスクリプト |
| `%{A_MD_FILES}` | 変換する解説の md（`a%{NUM}.md`）。複数なら並べる |

## 書式の型の中身

[explanation-style.md](explanation-style.md)、[output-layout.md](output-layout.md)、[grading.md](grading.md) の型に出てくる。型の中の、書く内容を入れる場所。

| 名前 | 入れる内容 |
| --- | --- |
| `%{THEME}` | 解説のテーマ |
| `%{PREREQUISITES}` | 用語の定義・公式・前提 |
| `%{QUESTION_SUMMARY}` | 設問の要点（一句） |
| `%{SUMMARY_TABLE}` | まとめの表（問・答え・ポイント） |
| `%{TAKEAWAYS}` | 覚えておくこと |
| `%{INTRO}` | 問題の導入文 |
| `%{QUESTION_TEXT}` | 設問文 |
| `%{QUESTION_ID}` | 答案の判定の表に書く設問の番号 |
| `%{STUDENT_ANSWER}` | 答案に書かれていた解答 |
| `%{INTENT}` | 大問のねらい（何の力を見る問題か） |
| `%{PATTERN}` | よく出る問題の、出題の形 |
| `%{FIRST_STEP}` | その形の問題で、最初にすること |
| `%{PRACTICE_QUESTION}` | 類題の問題文 |
| `%{PRACTICE_ANSWER}` | 類題の答え |
