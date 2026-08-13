"""
clean.py
========
読んだ表を、標準の列と型にそろえます。

標準フォーマット（このツールの約束）:
    timestamp | plant | sensor | value | unit | source_file

順番:
1. 列名の前後の空白を消す
2. 別名から標準名を見つける
3. 時刻と数値に変換する
4. 時刻か値が空の行を除く
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

TIMESTAMP_ALIASES = {
    "timestamp",
    "time",
    "時刻",
    "日時",
    "recorded_at",
    "datetime",
}

PLANT_ALIASES = {
    "plant",
    "site",
    "工場",
    "location",
    "plantname",
}

SENSOR_ALIASES = {
    "sensor",
    "tag",
    "センサー",
    "metric",
    "item",
}

VALUE_ALIASES = {
    "value",
    "reading",
    "値",
    "amount",
    "val",
}

UNIT_ALIASES = {
    "unit",
    "単位",
}


def _normalize_column_name(name: object) -> str:
    """列名の前後空白を消す。"""
    return str(name).strip()


def find_column(columns: list[str], aliases: set[str]) -> str | None:
    """列名リストから、別名セットに合う最初の列を探す。"""
    lowered = {}
    for column in columns:
        lowered[_normalize_column_name(column).lower()] = column

    for alias in aliases:
        if alias.lower() in lowered:
            return lowered[alias.lower()]
    return None


def to_timestamp(series: pd.Series) -> pd.Series:
    """
    時刻の文字列や数字を、本物の日時型にする。

    202604011530 のような12桁は、そのまま読むと1970年になってしまうので
    先に見つけて format を付けます。
    """
    text = series.astype(str).str.strip()
    # 整数が 202604010800.0 と出ることがあるので末尾の .0 を消す
    text = text.str.replace(r"\.0$", "", regex=True)

    converted = pd.to_datetime(text, errors="coerce")

    compact_mask = text.str.fullmatch(r"\d{12}").fillna(False)
    if compact_mask.any():
        compact = pd.to_datetime(text, format="%Y%m%d%H%M", errors="coerce")
        converted = converted.mask(compact_mask, compact)

    return converted


def to_standard_format(df: pd.DataFrame, source_file: str = "") -> pd.DataFrame:
    """任意の表を標準列に変換する。"""
    if df is None or df.empty:
        raise ValueError("前処理するデータが空です。")

    work = df.copy()
    work.columns = [_normalize_column_name(c) for c in work.columns]

    time_col = find_column(list(work.columns), TIMESTAMP_ALIASES)
    plant_col = find_column(list(work.columns), PLANT_ALIASES)
    sensor_col = find_column(list(work.columns), SENSOR_ALIASES)
    value_col = find_column(list(work.columns), VALUE_ALIASES)
    unit_col = find_column(list(work.columns), UNIT_ALIASES)

    missing = []
    if time_col is None:
        missing.append("時刻")
    if plant_col is None:
        missing.append("工場")
    if sensor_col is None:
        missing.append("センサー")
    if value_col is None:
        missing.append("値")
    if missing:
        raise ValueError(
            "必要な列が見つかりません: "
            + "、".join(missing)
            + f" / 今の列名: {list(work.columns)}"
        )

    if unit_col is None:
        unit_values = ""
    else:
        unit_values = work[unit_col]

    out = pd.DataFrame(
        {
            "timestamp": to_timestamp(work[time_col]),
            "plant": work[plant_col],
            "sensor": work[sensor_col],
            "value": pd.to_numeric(work[value_col], errors="coerce"),
            "unit": unit_values,
            "source_file": source_file or "",
        }
    )

    # 文字の前後空白を消す
    out["plant"] = out["plant"].astype(str).str.strip()
    out["sensor"] = out["sensor"].astype(str).str.strip()
    out["unit"] = out["unit"].astype(str).str.strip()
    out["unit"] = out["unit"].replace({"nan": "", "None": ""})

    before = len(out)
    out = out.dropna(subset=["timestamp", "value"]).reset_index(drop=True)
    dropped = before - len(out)
    if dropped > 0:
        print(f"  空の時刻・値の行を除きました: {dropped} 行 ({source_file})")

    if out.empty:
        raise ValueError(f"有効な行が残りませんでした: {source_file}")

    return out


def clean_file(path: Path) -> pd.DataFrame:
    """1ファイルを読んで、きれいにする。"""
    from src.loaders import load_table

    path = Path(path)
    raw = load_table(path)
    return to_standard_format(raw, source_file=path.name)
