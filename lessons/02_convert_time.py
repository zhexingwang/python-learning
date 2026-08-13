"""
レッスン02: 時刻の文字列を timestamp にする
==========================================
文字列のままでは、日ごとの集計ができません。
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

print("=== 普通の時刻（Plant A）===")
df_a = pd.read_csv(ROOT / "data" / "samples" / "plant_a_sensor.csv")
print("変換前の型:", df_a["time"].dtype)

df_a["timestamp"] = pd.to_datetime(df_a["time"], errors="coerce")
print("変換後の型:", df_a["timestamp"].dtype)
print("変換できなかった行:", df_a["timestamp"].isna().sum())
print(df_a[["time", "timestamp"]].head(3))
print()

print("=== 12桁の数字時刻（Plant E）===")
df_e = pd.read_csv(ROOT / "data" / "samples" / "plant_e_compact.csv")
print("変換前:")
print(df_e["timestamp"].head(3))

# 202604011530 のような形は、format を付ける
df_e["timestamp"] = pd.to_datetime(
    df_e["timestamp"].astype(str),
    format="%Y%m%d%H%M",
    errors="coerce",
)
print("変換後:")
print(df_e["timestamp"].head(3))
print()

print("日付だけ取り出す例:")
df_a["date"] = df_a["timestamp"].dt.date
print(df_a[["timestamp", "date"]].head(3))
print()
print("次のレッスン: 03 で日本語の列名を標準名に変えます。")
