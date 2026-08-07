"""
plot.py
=======
検量線のグラフを作ります。

初心者向けメモ:
- matplotlib は Python で一番よく使うグラフライブラリです。
- このモジュールは「図（Figure）を返す」だけにしています。
  画面表示やファイル保存は呼び出し側（app.py）が決めます。
"""

from __future__ import annotations

from typing import Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .compare import CalibrationResult, predict_signal

# 日本語ラベルが豆腐になる環境向けに、できるだけ共通フォントを指定
plt.rcParams["font.family"] = ["DejaVu Sans", "sans-serif"]


def make_calibration_figure(
    new_df: pd.DataFrame,
    new_fit: CalibrationResult,
    old_df: Optional[pd.DataFrame] = None,
    old_fit: Optional[CalibrationResult] = None,
) -> Figure:
    """
    データ点と回帰直線の図を作る。

    old_* を渡すと、旧検量線も同じ図に重ねます。
    """
    fig, ax = plt.subplots(figsize=(8, 5))

    # --- 新しい検量線 ---
    ax.scatter(
        new_df["concentration"],
        new_df["signal"],
        label=f"new data (n={new_fit.n_points})",
        zorder=3,
    )
    x_new = np.linspace(
        float(new_df["concentration"].min()),
        float(new_df["concentration"].max()),
        100,
    )
    ax.plot(
        x_new,
        predict_signal(new_fit, x_new),
        label=f"new fit  R2={new_fit.r_squared:.4f}",
    )

    # --- 旧検量線（任意） ---
    if old_df is not None and old_fit is not None:
        ax.scatter(
            old_df["concentration"],
            old_df["signal"],
            marker="x",
            label=f"old data (n={old_fit.n_points})",
            zorder=3,
        )
        x_all_min = min(
            float(new_df["concentration"].min()),
            float(old_df["concentration"].min()),
        )
        x_all_max = max(
            float(new_df["concentration"].max()),
            float(old_df["concentration"].max()),
        )
        x_old = np.linspace(x_all_min, x_all_max, 100)
        ax.plot(
            x_old,
            predict_signal(old_fit, x_old),
            linestyle="--",
            label=f"old fit  R2={old_fit.r_squared:.4f}",
        )

    ax.set_xlabel("concentration")
    ax.set_ylabel("signal")
    ax.set_title("Calibration curve")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig
