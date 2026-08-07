"""
preprocess.py
=============
読み込んだ表を、標準フォーマットに整えます。

標準フォーマット（このツールの約束）:
    concentration | signal
    --------------|-------
    0.0           | 0.12
    1.0           | 1.05

初心者向けメモ:
- 「別名の列名を見つける」→「2列に絞る」→「数値にする」→「空欄を消す」
  という順番で処理します。
"""

from __future__ import annotations

import pandas as pd

# 濃度・測定値として認める列名（小文字で比較）
CONCENTRATION_ALIASES = {
    "concentration",
    "conc",
    "濃度",
    "x",
    "conc_mg_l",
    "conc_ppm",
}

SIGNAL_ALIASES = {
    "signal",
    "response",
    "測定値",
    "強度",
    "y",
    "abs",
    "absorbance",
    "area",
    "peak_area",
}


def _normalize_column_name(name: object) -> str:
    """列名の前後空白を消し、比較しやすい文字列にする。"""
    return str(name).strip()


def find_column(columns: list[str], aliases: set[str]) -> str | None:
    """
    列名リストから、別名セットに合う最初の列を探す。

    見つからなければ None を返す。
    """
    lowered = {_normalize_column_name(c).lower(): c for c in columns}
    for alias in aliases:
        if alias.lower() in lowered:
            return lowered[alias.lower()]
    return None


def to_standard_format(df: pd.DataFrame) -> pd.DataFrame:
    """
    任意の表を標準2列（concentration, signal）に変換する。

    Raises
    ------
    ValueError
        必要な列が見つからない、または有効な行が残らない場合
    """
    if df is None or df.empty:
        raise ValueError("前処理するデータが空です。")

    # 列名の空白を整える
    work = df.copy()
    work.columns = [_normalize_column_name(c) for c in work.columns]

    conc_col = find_column(list(work.columns), CONCENTRATION_ALIASES)
    sig_col = find_column(list(work.columns), SIGNAL_ALIASES)

    # 別名が見つからない場合のフォールバック:
    # 数値列がちょうど2つなら「左=濃度, 右=測定値」とみなす
    if conc_col is None or sig_col is None:
        numeric_cols = [
            c for c in work.columns if pd.api.types.is_numeric_dtype(work[c])
        ]
        if len(numeric_cols) >= 2:
            conc_col = conc_col or numeric_cols[0]
            sig_col = sig_col or numeric_cols[1]
        else:
            raise ValueError(
                "濃度・測定値の列が見つかりません。"
                f"今の列名: {list(work.columns)}"
            )

    out = pd.DataFrame(
        {
            "concentration": pd.to_numeric(work[conc_col], errors="coerce"),
            "signal": pd.to_numeric(work[sig_col], errors="coerce"),
        }
    )

    # どちらかが欠損（NaN）の行は捨てる
    out = out.dropna(subset=["concentration", "signal"]).reset_index(drop=True)

    if len(out) < 2:
        raise ValueError(
            "有効なデータ点が2つ未満です。検量線を引けません。"
        )

    return out
