"""
aggregate.py
============
そろえた表から、日ごとの集約表を作ります。

groupby のたとえ:
- 表を「工場・センサー・日」のグループに分ける
- 各グループで件数・平均・最小・最大を計算する
- それを1行ずつ並べた新しい表にする
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


def add_date_column(df: pd.DataFrame) -> pd.DataFrame:
    """timestamp から日付だけを取り出す。"""
    out = df.copy()
    out["date"] = out["timestamp"].dt.date
    return out


def make_daily_summary(df: pd.DataFrame) -> pd.DataFrame:
    """工場・センサー・日ごとの集約表を作る。"""
    work = add_date_column(df)

    summary = work.groupby(["plant", "sensor", "date"], as_index=False).agg(
        row_count=("value", "count"),
        value_mean=("value", "mean"),
        value_min=("value", "min"),
        value_max=("value", "max"),
    )

    # numpy は数の配列を扱う道具。ここでは小数第3位にそろえる。
    summary["value_mean"] = np.round(summary["value_mean"], 3)
    summary["value_min"] = np.round(summary["value_min"], 3)
    summary["value_max"] = np.round(summary["value_max"], 3)

    summary = summary.sort_values(["plant", "sensor", "date"]).reset_index(drop=True)
    return summary


def save_csv(df: pd.DataFrame, path: Path) -> Path:
    """新しい CSV を書く。元ファイルは触らない。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path
