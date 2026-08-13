# pandas CSV 集約（初心者向け vibe coding）

フォーマットの違う CSV をそろえて、ほしい情報を新しい集約 CSV にする練習用リポジトリです。

Python / pandas / numpy の初心者が、**わかりやすい構文**のまま上達できるように作っています。

詳しい案内は [`docs/ADVISOR.md`](docs/ADVISOR.md) を見てください。

---

## このリポジトリで身につくこと

1. まず1ファイルを見る（列名、先頭行、型）
2. 列名の違いを標準名にそろえる
3. 時刻の文字列を timestamp に変換する
4. たくさんのファイルを縦に足す
5. グループごとに集計して、新しい CSV を書く

難しい1行チェーンは使いません。中間変数と `for` 文を残します。

---

## フォルダ構成

```
docs/ADVISOR.md              … 迷ったときの案内（まずここ）
docs/SPEC.md                 … この練習ツールの約束
docs/CHEATSHEET.md           … 短い文例
lessons/                     … 01 から順に実行する練習
src/                         … 7手を関数に分けた本番用
data/samples/                … わざと形を変えた練習CSV
data/output/                 … 新しく作る集約CSVの置き場
tests/test_workflow.py       … 自動テスト
.cursor/rules/               … Cursor への「やさしく教えて」ルール
```

---

## セットアップ

Python 3.10 以上を想定しています。

```bash
cd python-learning
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## 使い方

### 1. レッスンを上から実行する（おすすめ）

```bash
python lessons/01_look_at_one_file.py
python lessons/02_convert_time.py
python lessons/03_rename_columns.py
python lessons/04_combine_files.py
python lessons/05_aggregate_and_save.py
```

画面に出る説明を読みながら、同じ操作を自分の CSV でも試してください。

### 2. サンプル全部を一度に集約する

```bash
python src/run.py
```

結果は `data/output/daily_summary.csv` に保存されます。元のサンプルは変更しません。

### 3. 自分の CSV で試す

1. ファイルを `data/my_csv/` に置く
2. まず `lessons/01` のパスを自分のファイルに変える
3. 列名が別名表に無いときは `src/clean.py` の別名セットに足す
4. `python src/run.py data/my_csv` で集約する

---

## サンプルがわざと違う理由

| ファイル | しかけ |
|----------|--------|
| `plant_a_sensor.csv` | いちばん普通の CSV |
| `plant_b_sensor.csv` | 日本語の列名、`2026/04/01 8:00` 形式 |
| `plant_c_legacy.tsv` | タブ区切り、単位列なし |
| `plant_d_messy.csv` | 列名の空白、欠けた値、`01-Apr-2026` 形式 |
| `plant_e_compact.csv` | `202604011530` のような数字時刻 |

現場のファイルも、だいたいこのどれかに似ています。

---

## テスト

```bash
pytest -q
```

---

## Cursor で vibe coding するとき

「全部書いて」より、今の1手だけを頼むと上達が早いです。

例:

- 「この CSV の列名と先頭5行を見るコードを、わかりやすく書いて」
- 「時刻列を timestamp にして、変換できなかった行数も出して」

ルールファイル `.cursor/rules/pandas-vibe-advisor.mdc` が、やさしい構文を守るよう Cursor に伝えます。

---

## ライセンス / 用途

社内の Python 学習・業務自動化のたたき台です。
本番データに使う前に、列の意味と集約の単位を現場の約束に合わせてください。
