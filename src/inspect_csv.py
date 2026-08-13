"""
inspect_csv.py
==============
集約の前に、ファイルを「見る」ための道具です。

初心者向けメモ:
- いきなり groupby しない
- まず行数・列名・先頭行・型を確認する
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.loaders import load_table


def inspect_file(path: Path) -> dict:
    """1ファイルの基本情報を辞書で返す。"""
    df = load_table(path)
    info = {
        "path": str(path),
        "name": Path(path).name,
        "rows": int(len(df)),
        "columns": [str(c) for c in df.columns],
        "dtypes": {str(c): str(t) for c, t in df.dtypes.items()},
        "head": df.head(5),
    }
    return info


def print_inspect(path: Path) -> pd.DataFrame:
    """基本情報を画面に出して、読んだ表も返す。"""
    info = inspect_file(path)
    print("ファイル:", info["name"])
    print("行数:", info["rows"])
    print("列名:", info["columns"])
    print("型:")
    for column, dtype in info["dtypes"].items():
        print("  -", column, ":", dtype)
    print("先頭5行:")
    print(info["head"])
    print()
    return info["head"]
