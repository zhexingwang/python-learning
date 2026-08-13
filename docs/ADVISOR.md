# vibe coding アドバイザー

Python / pandas / numpy の初心者が、**たくさんの CSV を整理して、ほしい情報だけを新しい CSV にする**ための案内です。

難しい書き方は使いません。中間の変数を残して、1行ずつ進めます。

---

## ミッションの全体像

```
いろいろな CSV（列名も区切りも時刻の書き方も違う）
        ↓ 1ファイルずつ見る
        ↓ 列名と型をそろえる
        ↓ 縦に足す（concat）
        ↓ グループごとに集計（groupby）
新しい集約 CSV
```

たとえ話:

- 各 CSV は、工場ごとの日報
- 列をそろえるのは、日報の項目名を同じにする作業
- 足すのは、日報を1冊のノートに綴じる作業
- 集約は、「工場ごと・日ごと」の平均や件数を出す作業

---

## 迷ったらこの7手

新しいファイルを見たら、いきなり集約しない。

| 手 | やること | よく使うコード |
|----|----------|----------------|
| 1 | 見る | `read_csv` / `shape` / `columns` / `head()` / `dtypes` |
| 2 | 列名をそろえる | `rename` と必要な列だけ選ぶ |
| 3 | 型を直す | `pd.to_datetime` / `pd.to_numeric` |
| 4 | 空の行を除く | `dropna` |
| 5 | ファイルを足す | `for` と `pd.concat` |
| 6 | 集約する | `groupby(..., as_index=False)` |
| 7 | 新しい CSV に書く | `to_csv(..., index=False)` |

元のファイルは **上書きしない**。出力は `data/output/` へ。

---

## Cursor への頼み方（vibe coding）

完成コードを一度に頼むより、今の手だけを頼むと上達が早いです。

よい頼み方:

- 「この CSV の列名と先頭5行を見るコードを、わかりやすく書いて」
- 「時刻の列を timestamp に変換して。変換できなかった行数も出して」
- 「plant と date ごとの平均を、as_index=False で出して」

避けたい頼み方:

- 「全部自動化して、最短の1行で」
- 「apply と lambda でかっこよく」

このリポジトリには Cursor 用ルール
(`.cursor/rules/pandas-vibe-advisor.mdc`)
が入っています。Cursor に聞くと、やさしい構文で返してくれます。

---

## わかりやすい構文 / わかりにくい構文

### ファイルをまとめる

わかりにくい:

```python
df = pd.concat([pd.read_csv(p).assign(src=p.name) for p in paths])
```

わかりやすい:

```python
frames = []
for path in paths:
    one = pd.read_csv(path)
    one["source_file"] = path.name
    frames.append(one)

df = pd.concat(frames, ignore_index=True)
```

### 時刻を直す

わかりにくい:

```python
df["ts"] = df["time"].map(lambda x: pd.to_datetime(x) if x else None)
```

わかりやすい:

```python
df["timestamp"] = pd.to_datetime(df["time"], errors="coerce")
failed = df["timestamp"].isna().sum()
print("変換できなかった行:", failed)
```

`errors="coerce"` は「変換できなければ空欄（NaT）にする」という意味です。

### 集約する

わかりにくい:

```python
summary = df.groupby(["plant", df["timestamp"].dt.date])["value"].agg(["mean", "count"])
```

わかりやすい:

```python
df["date"] = df["timestamp"].dt.date
summary = df.groupby(["plant", "date"], as_index=False).agg(
    value_mean=("value", "mean"),
    row_count=("value", "count"),
)
```

`as_index=False` を付けると、グループにした列が普通の列のまま残ります。CSV に書きやすいです。

---

## よくあるつまずき

| 困りごと | まず試すこと |
|----------|--------------|
| 日本語が文字化け | `encoding="utf-8-sig"` または `encoding="cp932"` |
| 列がタブで分かれる | `sep="\t"` |
| 時刻が文字列のまま | `pd.to_datetime(..., errors="coerce")` |
| `202604011530` のような数字時刻 | `format="%Y%m%d%H%M"` を付ける |
| 数字のはずなのに文字 | `pd.to_numeric(..., errors="coerce")` |
| groupby の結果が変 | `as_index=False` を付ける |
| 元ファイルを壊した | 出力先を `data/output/` にする |

---

## 学習の順番

1. この文書で地図をつかむ
2. `docs/SPEC.md` で、この練習ツールの約束を読む
3. `lessons/01` から順に実行する
4. `src/` の短い関数を読む
5. 自分の CSV を `data/my_csv/` に置いて、同じ7手で試す

numpy は「表の中の計算を助ける道具」です。今は pandas を主に使い、必要になったら足します。
