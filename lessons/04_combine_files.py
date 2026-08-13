"""
レッスン04: 複数ファイルを縦に足す
================================
列がそろった表だけを、for 文で集めてから concat します。
"""

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.clean import clean_file
from src.loaders import list_table_files

folder = ROOT / "data" / "samples"
files = list_table_files(folder)

frames = []
for path in files:
    print("処理中:", path.name)
    one = clean_file(path)
    frames.append(one)

combined = pd.concat(frames, ignore_index=True)

print()
print("結合後の行数:", len(combined))
print("列名:", list(combined.columns))
print("工場の一覧:", sorted(combined["plant"].unique()))
print()
print(combined.head())
print()
print("次のレッスン: 05 で日ごとに集約して保存します。")
