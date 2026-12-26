# exam-exp-gen

試験問題（スキャン PDF・画像・テキスト）から解答や解説/アドバイスを作る Agent Skill です。  

- [exam-exp-gen](#exam-exp-gen)
  - [1. 概要](#1-概要)
  - [2. 機能](#2-機能)
  - [3. 実行環境](#3-実行環境)
  - [4. skill のインストール方法](#4-skill-のインストール方法)
    - [4-1. npx skills でインストールする (推奨)](#4-1-npx-skills-でインストールする-推奨)
    - [4-2. npx openskills でインストールする](#4-2-npx-openskills-でインストールする)
    - [4-3. Claude Code にプラグインとしてインストールする](#4-3-claude-code-にプラグインとしてインストールする)
    - [4-4. Codex にプラグインとしてインストールする](#4-4-codex-にプラグインとしてインストールする)
    - [4-5. Antigravity にプラグインとしてインストールする](#4-5-antigravity-にプラグインとしてインストールする)
    - [4-6. 手元のディレクトリから読み込む](#4-6-手元のディレクトリから読み込む)
  - [5. 使い方](#5-使い方)
    - [5-1. スキルを使う](#5-1-スキルを使う)
    - [5-2. 作業の流れ](#5-2-作業の流れ)
    - [5-3. 成果物の置き場所](#5-3-成果物の置き場所)
  - [6. ライセンス](#6-ライセンス)

## 1. 概要

exam-exp-gen は、試験問題を読み込んで解説を作る Agent Skill です。  
問題の書き起こしと解説は Markdown ファイルで作り、配布用に ODT (OpenOffice Document形式) または DOCX (Microsoft Word形式) へ変換します。  
答案用紙（解答を書き込んだもの）を渡すと、書かれた解答を読み、正誤の判定と模範解答例を解説に入れます。  

学年・科目・読み手は、作成依頼に従います。読み手の指定がなければ、解説を書き始める前に確認します。    

プラグインの定義は、Claude Code・Codex・Antigravity を対象として、それぞれ別のフォルダに置いてあります（`.claude-plugin/`、`.codex-plugin/`、`.antigravity-plugin/`）。スキル本体（`skills/`）は 3 つで共通です。
マーケットプレイスは別のリポジトリで管理しています。Claude Code と Codex は、マーケットプレイスからプラグインとして入れられます（[4-3](#4-3-claude-code-にプラグインとしてインストールする)、[4-4](#4-4-codex-にプラグインとしてインストールする)）。

プロジェクトの構成、開発の決まり、スクリプトのコマンドは [AGENTS.md](AGENTS.md) にあります。
Agent が従う手順は [SKILL.md](skills/exam-exp-gen/SKILL.md) にあります。

## 2. 機能

- スキャン PDF をページ画像にして問題を読み、`q%{NUM}.md` に書き起こします。
- 解説を `a%{NUM}.md` に書きます。途中式、検算、注意点が付きます。
- 答案用紙があるときは、解答を読んで 〇・△・✕ を判定し、講評と模範解答例を解説に加えます。配点が問題用紙や答案用紙に書かれていれば、得点も付けます。本人の自己採点・自己添削や誤答分析メモがあるときは講評に含め、複数大問を横断する総合評価・学習アドバイスを `a0.md` にまとめることもできます。向きの違うページの回転や、手書きの拡大にも対応しています。
- 解説に要る図を作ります。原本からの切り出し、書き込み、グラフ、模式図に対応しています。
- 数式を Unicode 記号と `$$ ... $$` で書き、文書に描画します。
- 解説を 1 つの文書（`solutions.odt` または `solutions.docx`、配布用 PDF を求めたときは `solutions.pdf`）にまとめます。
- 変換した文書の確認用 PDF とページ画像を作り、見た目を確かめられます。

## 3. 実行環境

skillが利用するpython環境のパッケージ管理に [uv](https://docs.astral.sh/uv/) を使っていますので、事前に [uv](https://docs.astral.sh/uv/) のインストールを行ってください。  

> [!NOTE]
> uv のインストール方法については [公式サイト](https://docs.astral.sh/uv/getting-started/installation/) を参照してください。  

あとは Agent が自動的に uv を利用して必要と判断したスクリプトを実行しますので、uv がインストールされていれば実行環境の準備はほぼ完了です。  

| もの | 用途 | 必須か |
| --- | --- | --- |
| uv | すべてのスクリプトの実行 | 必須 |
| 日本語フォント | 図・数式・文書（Noto Sans CJK JP、ヒラギノ、游ゴシック、メイリオなど） | 必須 |
| LibreOffice | ODT の作成、確認用 PDF の作成 | 推奨（ODT を作るときは必須） |
| Microsoft Word | DOCX の確認用 PDF の作成（LibreOffice がないとき） | Windows で、LibreOffice の代わりに推奨 |

OS ごとに要るものは次のとおりです。

| やること | Linux | Windows | macOS |
| --- | --- | --- | --- |
| DOCX を作る | 追加なし | 追加なし | 追加なし |
| DOCX の確認用 PDF | LibreOffice | LibreOffice か Word | LibreOffice |
| ODT を作る | LibreOffice | LibreOffice | LibreOffice |

LibreOffice か Word のどちらかを入れておくことを推奨します。
確認用 PDF ができると、ページの崩れを Agent が自動で確かめて手直しできるので、品質の良い文書が出力されます。 
確認用の PDF が作れない環境では、ユーザが目視で確かめてください。

使われるフォントと LibreOffice は、次のコマンドで確かめられます。

```bash
uv run %{SKILL_ROOT_DIR}/scripts/fig.py --env
```

`%{SKILL_ROOT_DIR}` は、`SKILL.md` のある場所です。このリポジトリを clone したときは `skills/exam-exp-gen`、npx でプロジェクトに入れたときは `.claude/skills/exam-exp-gen` などです。

見つからないときは、環境変数で指定してください。

| 環境変数 | 内容 |
| --- | --- |
| `EXAM_EXP_GEN_FONT` | 本文・図のフォント名（例：`Yu Gothic`） |
| `EXAM_EXP_GEN_MONO_FONT` | コードブロックのフォント名 |
| `EXAM_EXP_GEN_SOFFICE` | LibreOffice（soffice）の実行ファイルのパス |

## 4. skill のインストール方法

### 4-1. npx skills でインストールする (推奨)

[skills](https://github.com/vercel-labs/skills) CLI で、スキル `exam-exp-gen` だけを入れられます。Node.js が要ります。
Claude Code のほか、Codex や Cursor など、対応するエージェントにも入れられます。

```bash
# 現在のプロジェクトに入れる
npx skills add zv-louis/exam-exp-gen

# 全プロジェクトで使えるように、ユーザー領域に入れる
npx skills add zv-louis/exam-exp-gen --global

# Claude Code だけに入れる
npx skills add zv-louis/exam-exp-gen --agent claude-code
```

- 入れる前にスキルの一覧だけ見るには、`--list` を付けます。
- 更新は `npx skills update`、削除は `npx skills remove exam-exp-gen` です。
- Claude Code では `/exam-exp-gen`、Codex では `$exam-exp-gen` で呼び出します。

### 4-2. npx openskills でインストールする

[openskills](https://github.com/numman-ali/openskills) でも入れられます。
Claude Code 形式のスキルを、ほかのエージェントでも使えるようにするツールです。Node.js が要ります。

```bash
# 現在のプロジェクト（./.claude/skills）に入れる
npx openskills install zv-louis/exam-exp-gen

# ユーザー領域（~/.claude/skills）に入れる
npx openskills install zv-louis/exam-exp-gen --global
```

- Claude Code 以外のエージェントで使うときは、`--universal` を付けて `.agent/skills` に入れ、`npx openskills sync` で `AGENTS.md` にスキルの一覧を書き出します。
- 入れたスキルの確認は `npx openskills list`、更新は `npx openskills update` です。

### 4-3. Claude Code にプラグインとしてインストールする

[zv-plugin-marketplace](https://github.com/zv-louis/zv-plugin-marketplace) から、Claude Code にインストールします。
Claude Code の中で、次のコマンドを実行してください。

```bash
/plugin marketplace add zv-louis/zv-plugin-marketplace
/plugin install exam-exp-gen@zv-plugins
```

マーケットプレイスを追加済みなら、2 行目だけで済みます。

### 4-4. Codex にプラグインとしてインストールする

同じ [zv-plugin-marketplace](https://github.com/zv-louis/zv-plugin-marketplace) から、Codex にもインストールできます。
ターミナルで、次のコマンドを実行してください。

```bash
codex plugin marketplace add zv-louis/zv-plugin-marketplace
codex plugin add exam-exp-gen@zv-plugins
```

- マーケットプレイスを追加済みなら、2 行目だけで済みます。
- 確認は `codex plugin list`、削除は `codex plugin remove exam-exp-gen` です。
- マーケットプレイスの更新は `codex plugin marketplace upgrade` です。

インストール後は、Codex CLI または IDE 拡張で新しいセッションを開き、入力欄に次のように入力します。

```text
$exam-exp-gen:exam-exp-gen この試験問題の解説を作って
```

`$` を入力して、候補からスキルを選ぶこともできます。

### 4-5. Antigravity にプラグインとしてインストールする

Antigravity CLI（`agy`）で、GitHub リポジトリまたは手元のディレクトリからインストールできます。

```bash
# GitHub リポジトリから直接インストールする
agy plugin install https://github.com/zv-louis/exam-exp-gen

# 手元に clone したディレクトリからインストールする
agy plugin install %{PROJECT_DIR}
```

- 確認は `agy plugin list`、有効化・無効化は `agy plugin enable exam-exp-gen` / `agy plugin disable exam-exp-gen`、削除は `agy plugin uninstall exam-exp-gen` です。
- インストール後は、Antigravity App（**Customizations** / **Plugins**）と CLI の両方で同じプラグインとして管理できます。
- ローカルでプラグインの構成を検証するには、`agy plugin validate %{PROJECT_DIR}` を使います。
- この方法で入れたスキルは、`/exam-exp-gen` で呼び出します。

### 4-6. 手元のディレクトリから読み込む

開発中のプラグインを試すときは、このプロジェクトのディレクトリを指定して、Claude Code を起動します。

```bash
claude --plugin-dir %{PROJECT_DIR}
```

## 5. 使い方

### 5-1. スキルを使う

試験問題の PDF や画像を置いたディレクトリ（試験ディレクトリ）で、Claude Code や Codex などに依頼します。

```text
- 問題を読み込んで解説を作ってほしい.
- 大問 5 の解説を書いて, 解説を docx に出力して.
- この答案用紙と問題用紙を読み込んで、答案の大問 3 について正解/不正解を判定し、解答と解説・アドバイスをつけた解説docxを作りpdfにして出力してほしい.
```

スキルは、名前を指定して直接呼び出すこともできます。呼び出し名は、入れ方で変わります。

| ツール | インストール方法 | 呼び出し名 |
| --- | --- | --- |
| Claude Code | スキル単体（4-1、4-2） | `/exam-exp-gen` |
| Claude Code | プラグイン（4-3、4-6） | `/exam-exp-gen:exam-exp-gen` |
| Codex | スキル単体（4-1） | `$exam-exp-gen` |
| Codex | プラグイン（4-4） | `$exam-exp-gen:exam-exp-gen` |
| Antigravity | プラグイン（4-5） | `/exam-exp-gen` |

### 5-2. 作業の流れ

スキルでは以下の手順で作業を進めます。  

1. **入力を確認する**：試験ディレクトリと、その中の PDF・画像、案内ファイル（`index.md` など）、公式の解答・解説を特定します。
2. **問題を書き起こす**：`intermediates/q%{NUM}.md` を作ります。長文問題などで原本・公式解説が手元にあり、依頼が答案の判定・講評・アドバイスだけのときは省くことがあります。
3. **解説を書く**：`intermediates/a%{NUM}.md` を作ります。`natural-japanese` など日本語を整えるスキルが入っていれば、書いた文章の推敲に使うことがあります（数式・数値・用語は変えません）。
   答案用紙があるときは、答案の判定（〇・△・✕）、講評、模範解答例も同じ md に書きます。複数大問をまとめて評価するときは、全体の講評や学習アドバイスを `intermediates/a0.md` に置くことがあります。読めない字は、推測せずに確認します。
4. **図を作る**：必要な図を `intermediates/images/` に作り、md から参照します。
5. **ODT または DOCX に変換する**（任意）：試験ディレクトリ直下に `.odt` か `.docx`（配布用 PDF を求めたときは `solutions.pdf`）を作ります。

### 5-3. 成果物の置き場所

試験ごとに 1 つのディレクトリを作り、その中に置きます。

```text
%{EXAM_DIR}/
├── %{SOURCE_NAME}.pdf
├── solutions.docx         ← 配布用（または solutions.odt）
├── solutions.pdf          ← 配布用の PDF（求められたとき）
└── intermediates/
    ├── a0.md              ← 全体の総合評価・講評（任意）
    ├── q5.md              ← 問題の書き起こし
    ├── a5.md              ← 解説
    ├── images/            ← ページ画像・図の PNG
    ├── figs/              ← 図を作るスクリプト
    ├── solutions.pdf      ← 確認用
    └── check/             ← 確認用の PDF を画像にしたもの
```

## 6. ライセンス

このプロジェクトは MIT ライセンスの下で公開されています。
詳しくは [LICENSE](LICENSE) を参照してください。
