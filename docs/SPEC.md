# CSV 集約練習ツール 仕様書（初心者向け）

このツールは、フォーマットの違う測定 CSV をそろえて、日ごとの集約 CSV を作ります。

---

## 1. 何をする？

1. いろいろな区切り・列名・時刻表記のファイルを読む
2. 標準の5列にそろえる
3. 複数ファイルを1つの表に足す
4. 工場・センサー・日ごとに件数と平均・最小・最大を出す
5. 新しい CSV として保存する

---

## 2. 標準フォーマット（このツールの約束）

中では、次の列名に揃えます。

| 標準列 | 意味 |
|--------|------|
| timestamp | 時刻（本物の日時型） |
| plant | 工場・拠点の名前 |
| sensor | センサーの名前 |
| value | 測定値（数） |
| unit | 単位（空でもよい） |
| source_file | どのファイルから来たか（後から追う用） |

### 列名の別名

違う名前でも、次なら見つけます。

- 時刻: `timestamp`, `time`, `時刻`, `日時`, `recorded_at`, `DateTime`
- 工場: `plant`, `site`, `工場`, `location`, `PlantName`
- センサー: `sensor`, `tag`, `センサー`, `metric`, `Item`
- 値: `value`, `reading`, `値`, `amount`, `Val`
- 単位: `unit`, `単位`

---

## 3. 受け入れ可能な入力

| 形式 | 拡張子 | 備考 |
|------|--------|------|
| CSV | `.csv` | カンマ区切り。UTF-8 / BOM付き / cp932 を順に試す |
| タブ区切り | `.tsv` / `.txt` | 旧フォーマット想定 |
| セミコロン区切り | `.csv` | 中身を見て自動判定 |

サンプルは `data/samples/` にあります。わざと列名と時刻の書き方を変えています。

---

## 4. 集約の約束

そろえた表から、次の列の集約 CSV を作ります。

| 列 | 意味 |
|----|------|
| plant | 工場 |
| sensor | センサー |
| date | 日付（時刻から作る） |
| row_count | その日の行数 |
| value_mean | 平均 |
| value_min | 最小 |
| value_max | 最大 |

---

## 5. 処理の流れ

```
[ファイル] → inspect_csv.py（見る）
          → loaders.py（読む）
          → clean.py（列と型をそろえる）
          → combine.py（足す）
          → aggregate.py（集計して保存）
          → run.py（全部をつなぐ）
```

---

## 6. 初心者が読む順番

1. `docs/ADVISOR.md`
2. この仕様書
3. `lessons/01_look_at_one_file.py` から 05 まで
4. `src/clean.py` → `loaders.py` → `combine.py` → `aggregate.py`
5. `tests/test_workflow.py`
