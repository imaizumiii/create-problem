# create-problem

CSV ファイルから、一問一答形式の問題 PDF と解答 PDF を自動生成する Python スクリプトです。

`input/` 配下の CSV を読み込み、次の 2 種類の PDF を出力します。

- 問題用 PDF: `output/problem/`
- 解答用 PDF: `output/solution/`

日本語フォントを使った PDF 出力に対応しており、用紙サイズ、余白、タイトル、問題番号、ページ番号、表レイアウトなどを `config.yaml` で調整できます。

## 特徴

- `input/` 内の CSV をまとめて処理
- 特定の CSV ファイルだけを指定して処理可能
- 問題用 PDF と解答用 PDF を同時生成
- 日本語フォントを利用した PDF 出力
- タイトル、ページ設定、CSV 読み込み設定を `config.yaml` で変更可能

## 動作環境

- Python 3.9 以上（推奨: 3.10 以上）
- OS: Windows / macOS
- 文字コードは UTF-8 の CSV を推奨

## 依存ライブラリ

`requirements.txt`:

- `reportlab`
- `pyyaml`

インストール:

```bash
pip install -r requirements.txt
```

## ディレクトリ構成

```text
create-problem/
├─ main.py
├─ config.yaml
├─ requirements.txt
├─ font/
│  └─ fonts-japanese-gothic.ttf
├─ input/
│  ├─ sample.csv
│  └─ web_history.csv
└─ output/
   ├─ problem/
   └─ solution/
```

## CSV 形式

CSV は 1 行につき 1 問を表し、基本的に 2 列で構成します。

```csv
用語,説明
CPU,Central Processing Unitの略。コンピュータの中枢で演算や制御を行う装置。
RAM,Random Access Memoryの略。データの読み書きが可能な揮発性メモリ。
```

- 1 列目: 解答として表示する用語
- 2 列目: 問題文として表示する説明
- `config.yaml` の `csv.has_header` が `true` の場合は先頭行をヘッダーとして無視します

実装上、2 列以上ある行だけが対象です。

## 出力内容

同じ CSV から次の 2 種類の PDF が生成されます。

- 問題用 PDF
  - 説明文を表示
  - 解答欄は空欄
- 解答用 PDF
  - 説明文に加えて解答欄へ用語を表示

ファイル名は元の CSV 名を使います。たとえば `input/sample.csv` を処理すると、以下が生成されます。

- `output/problem/sample.pdf`
- `output/solution/sample.pdf`

## 使い方

### 1. Python 仮想環境を作成して有効化する（推奨）

プロジェクトルート（`README.md` と同じ階層）で実行してください。

Windows（PowerShell）:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS（zsh / bash）:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

> 仮想環境を使わない場合は、環境に応じて `pip` / `pip3` で `requirements.txt` をインストールしてください。

### 2. フォントを用意する

`config.yaml` の `font.directory` で指定したフォルダに `.ttf` または `.otf` フォントを配置します。

現在の設定では `font/` を参照します。

- `font.file` を空欄にすると、`font/` 内の最初のフォントファイルを自動検出します
- `font.file` を指定すると、そのファイル名を優先して使用します

### 3. CSV を配置する

処理したい CSV を `input/` に置きます。

### 4. スクリプトを実行する

`input/` 内のすべての CSV を処理:

```bash
python main.py
```

macOS で `python` が使えない場合:

```bash
python3 main.py
```

特定の CSV だけを処理:

```bash
python main.py sample
```

または:

```bash
python main.py sample.csv
```

複数指定も可能です。

```bash
python main.py sample web_history
```

macOS で `python3` を使う場合は、上記コマンドの `python` を `python3` に置き換えてください。

## 設定ファイル

`config.yaml` では主に次の項目を設定できます。

### `page`

- 用紙サイズ: `A4`, `B5`, `Letter`
- 向き: `portrait`, `landscape`
- 余白

### `font`

- フォント配置ディレクトリ
- 利用するフォントファイル名

### `title`

- タイトル表示の有無
- タイトル文字列
- タイトル文字サイズ
- 問題用 / 解答用の接尾辞

`title.text` が空欄の場合は、CSV ファイル名がタイトルに使われます。

### `numbering`

- 問題番号の表示有無
- 番号フォーマット
- 開始番号

### `page_number`

- ページ番号の表示有無
- 表示フォーマット

### `body`

- 本文フォントサイズ
- 行間
- 問題文と解答欄の文字サイズ

### `table`

- 解答列の幅比率
- 番号列の幅
- 各行の最小高さ

### `csv`

- 文字コード
- 区切り文字
- ヘッダー行の有無

### `output`

- 問題用 PDF の出力先
- 解答用 PDF の出力先

## 実行時の挙動

- 出力先ディレクトリが存在しない場合は自動で作成されます
- 対象 CSV が見つからない場合は警告を表示します
- 有効なデータ行がない CSV はスキップします
- フォントが見つからない場合はエラー終了します

## 主要ファイル

- `main.py`: PDF 生成処理本体
- `config.yaml`: レイアウトや入出力の設定
- `requirements.txt`: 依存ライブラリ一覧

## 補足

既存のサンプルとして、以下の入力と出力が含まれています。

- 入力例: `input/sample.csv`, `input/web_history.csv`
- 出力例: `output/problem/*.pdf`, `output/solution/*.pdf`
