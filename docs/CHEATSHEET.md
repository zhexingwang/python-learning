# pandas かんたんチートシート

コピーして使ってよい、短い文例です。

## 見る

```python
df = pd.read_csv("data/samples/plant_a_sensor.csv")
print(df.shape)       # 行数と列数
print(df.columns)     # 列名
print(df.head())      # 先頭5行
print(df.dtypes)      # 各列の型
```

文字化けしたら:

```python
df = pd.read_csv(path, encoding="utf-8-sig")
# まだダメなら
df = pd.read_csv(path, encoding="cp932")
```

タブ区切りなら:

```python
df = pd.read_csv(path, sep="\t")
```

## 列をそろえる

```python
df = df.rename(columns={"時刻": "timestamp", "値": "value"})
df = df[["timestamp", "plant", "sensor", "value", "unit"]]
```

## 型を直す

```python
df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
df["value"] = pd.to_numeric(df["value"], errors="coerce")
```

数字だけの時刻（例: `202604011530`）:

```python
df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    format="%Y%m%d%H%M",
    errors="coerce",
)
```

日付だけ取り出す:

```python
df["date"] = df["timestamp"].dt.date
```

## 空の行を除く

```python
df = df.dropna(subset=["timestamp", "value"])
```

## ファイルを足す

```python
from pathlib import Path
import pandas as pd

frames = []
for path in Path("data/samples").glob("*.csv"):
    one = pd.read_csv(path)
    one["source_file"] = path.name
    frames.append(one)

all_df = pd.concat(frames, ignore_index=True)
```

## 集約する

```python
summary = all_df.groupby(["plant", "sensor", "date"], as_index=False).agg(
    row_count=("value", "count"),
    value_mean=("value", "mean"),
    value_min=("value", "min"),
    value_max=("value", "max"),
)
```

平均だけなら:

```python
summary = all_df.groupby(["plant", "date"], as_index=False)["value"].mean()
```

## 保存する

```python
summary.to_csv("data/output/daily_summary.csv", index=False)
```

`index=False` は、左端の 0, 1, 2... を CSV に書かない、という意味です。
