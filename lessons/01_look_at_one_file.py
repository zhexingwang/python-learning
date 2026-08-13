"""
レッスン01: まず1ファイルを見る
==============================
集約の前に、列名と先頭行と型を確認します。
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
path = ROOT / "data" / "samples" / "plant_a_sensor.csv"

df = pd.read_csv(path)

print("ファイル:", path.name)
print("行数と列数:", df.shape)
print("列名:", list(df.columns))
print()
print("先頭5行:")
print(df.head())
print()
print("各列の型:")
print(df.dtypes)
print()
print("次のレッスン: 02 で時刻の文字列を timestamp に変換します。")
