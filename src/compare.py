"""
compare.py
==========
検量線（直線近似）の計算と、新旧データの比較をします。

直線の式:  y = slope * x + intercept

初心者向けメモ:
- numpy.polyfit は「点群に一番近い直線」を計算してくれます。
- R²（決定係数）は「直線がデータにどれだけ合っているか」の指標です。
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd


@dataclass
class CalibrationResult:
    """1本の検量線の計算結果をまとめた箱。"""

    name: str
    slope: float
    intercept: float
    r_squared: float
    n_points: int

    def equation(self) -> str:
        """人が読みやすい式の文字列を返す。"""
        sign = "+" if self.intercept >= 0 else "-"
        return (
            f"y = {self.slope:.6g} * x {sign} {abs(self.intercept):.6g}"
            f"  (R² = {self.r_squared:.6f})"
        )

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ComparisonResult:
    """新旧検量線の差。"""

    new: CalibrationResult
    old: CalibrationResult
    slope_diff: float
    intercept_diff: float
    r_squared_diff: float

    def summary_lines(self) -> list[str]:
        return [
            f"新: {self.new.equation()}",
            f"旧: {self.old.equation()}",
            f"傾きの差 (新-旧): {self.slope_diff:.6g}",
            f"切片の差 (新-旧): {self.intercept_diff:.6g}",
            f"R²の差 (新-旧): {self.r_squared_diff:.6g}",
        ]


def calc_r_squared(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """決定係数 R² を計算する。"""
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    if ss_tot == 0:
        # 全部同じ値だと分母が0。その場合は「説明できない」とみなす
        return 0.0
    return 1.0 - ss_res / ss_tot


def fit_calibration(df: pd.DataFrame, name: str = "curve") -> CalibrationResult:
    """
    標準フォーマットの表から直線検量線を求める。

    Parameters
    ----------
    df:
        concentration / signal 列を持つ DataFrame
    name:
        結果に付ける名前（例: "new", "old"）
    """
    x = df["concentration"].to_numpy(dtype=float)
    y = df["signal"].to_numpy(dtype=float)

    # 1次式フィット: [slope, intercept]
    slope, intercept = np.polyfit(x, y, deg=1)
    y_pred = slope * x + intercept
    r2 = calc_r_squared(y, y_pred)

    return CalibrationResult(
        name=name,
        slope=float(slope),
        intercept=float(intercept),
        r_squared=float(r2),
        n_points=int(len(df)),
    )


def compare_calibrations(
    new_df: pd.DataFrame,
    old_df: pd.DataFrame,
) -> ComparisonResult:
    """新しい検量線と旧検量線を比較する。"""
    new_fit = fit_calibration(new_df, name="new")
    old_fit = fit_calibration(old_df, name="old")

    return ComparisonResult(
        new=new_fit,
        old=old_fit,
        slope_diff=new_fit.slope - old_fit.slope,
        intercept_diff=new_fit.intercept - old_fit.intercept,
        r_squared_diff=new_fit.r_squared - old_fit.r_squared,
    )


def predict_signal(result: CalibrationResult, concentrations: np.ndarray) -> np.ndarray:
    """検量線を使って、濃度から測定値を予測する。"""
    return result.slope * concentrations + result.intercept
