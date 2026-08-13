"""
レッスン03: 列名をそろえる
========================
工場Bのファイルは日本語の列名です。
集約する前に、標準の名前へ変えます。
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
path = ROOT / "data" / "samples" / "plant_b_sensor.csv"

df = pd.read_csv(path)
print("変換前の列名:", list(df.columns))

df = df.rename(
    columns={
        "時刻": "timestamp",
        "工場": "plant",
        "センサー": "sensor",
        "値": "value",
        "単位": "unit",
    }
)
print("変換後の列名:", list(df.columns))

df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
df["value"] = pd.to_numeric(df["value"], errors="coerce")

# 使う列だけ残す
df = df[["timestamp", "plant", "sensor", "value", "unit"]]
print()
print(df.head())
print()
print("次のレッスン: 04 で複数ファイルを縦に足します。")
