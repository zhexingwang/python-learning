# 検量線データ処理エージェント（Python学習用）

濃度（検量線）データの **前処理・旧フォーマット比較・グラフ作成** を行う小さなツールです。  
Python 初心者の後輩が読んで追えるように、仕様書とコードをシンプルに分けています。

詳しい仕様は [`docs/SPEC.md`](docs/SPEC.md) を見てください。

---

## データのアップロードはどうすればよいか？

**いちばん簡単: Web画面でドラッグ＆ドロップ**

```bash
pip install -r requirements.txt
streamlit run src/app.py
```

ブラウザが開いたら:

1. 「新しい検量線データ」にファイルをドロップ（CSV / Excel / TSV / TXT）
2. 比較するなら「旧検量線データ」もドロップ
3. 「解析する」を押す

ポイント:

- `st.file_uploader` がアップロードの仕組みです（`src/app.py`）
- ファイルは解析のために一時的にメモリへ読むだけで、勝手に保存しません
- 結果のグラフ（PNG）と前処理後CSVは画面からダウンロードできます

**別案: フォルダに置く**

1. ファイルを `data/` か `data/samples/` にコピー
2. 画面左のサイドバーでサンプル名を選ぶ

学習用のサンプル:

| ファイル | 内容 |
|----------|------|
| `data/samples/new_calibration.csv` | 新しい検量線（標準CSV） |
| `data/samples/old_calibration.tsv` | 旧フォーマット（タブ区切り・日本語ヘッダ） |
| `data/samples/legacy_japanese.csv` | 別名列（conc / absorbance） |

---

## できること

1. いろいろな形式の検量線データを読む
2. 列名を統一し、空欄・非数値を除く（前処理）
3. 直線近似 `y = a*x + b` と R² を計算
4. 旧検量線と比べる（傾き・切片・R²の差）
5. 点と回帰直線のグラフを作る

---

## フォルダ構成

```
docs/SPEC.md          … 仕様書（まずここ）
src/loaders.py        … ファイル読み込み
src/preprocess.py     … 前処理
src/compare.py        … 回帰と比較
src/plot.py           … グラフ
src/app.py            … Streamlit画面（アップロードUI）
data/samples/         … 練習用データ
tests/test_core.py    … 自動テスト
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

### 画面を起動

```bash
streamlit run src/app.py
```

### テストを実行

```bash
pytest -q
```

---

## 後輩へのおすすめ学習順

1. `docs/SPEC.md` で全体像をつかむ
2. サンプルだけで `streamlit run src/app.py` を動かしてみる
3. `src/preprocess.py` → `loaders.py` → `compare.py` → `plot.py` の順に読む
4. `tests/test_core.py` で「期待する動き」の書き方を見る
5. 自分のCSVをアップロードして試す

---

## ライセンス / 用途

社内の Python 学習・業務自動化のたたき台です。  
本番の品質管理に使う前に、列定義や許容差のルールを現場仕様に合わせてください。
