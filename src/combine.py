"""
combine.py
==========
きれいにした表を、縦に足して1つにします。

初心者向けメモ:
- リストに1ファイルずつ入れてから、最後に pd.concat する
- 列がそろっていない表は足さない
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.clean import clean_file
from src.loaders import list_table_files

STANDARD_COLUMNS = [
    "timestamp",
    "plant",
    "sensor",
    "value",
    "unit",
    "source_file",
]


def combine_folder(folder: Path) -> pd.DataFrame:
    """フォルダ内の表ファイルを、標準形式にしてから縦に足す。"""
    files = list_table_files(folder)
    if not files:
        raise ValueError(f"対象ファイルがありません: {folder}")

    frames = []
    for path in files:
        print("読み込み:", path.name)
        one = clean_file(path)
        frames.append(one)

    combined = pd.concat(frames, ignore_index=True)
    combined = combined[STANDARD_COLUMNS]
    return combined
