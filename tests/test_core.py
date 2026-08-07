"""
コア機能のテスト（初心者向け）
==============================
pytest を使うと「この関数は期待どおり動くか？」を自動で確かめられます。

実行方法（リポジトリのルートで）:
    pytest -q
"""

from pathlib import Path

import pandas as pd
import pytest

from src.compare import compare_calibrations, fit_calibration
from src.loaders import load_table
from src.preprocess import to_standard_format

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "data" / "samples"


def test_load_and_preprocess_csv():
    raw = load_table(SAMPLES / "new_calibration.csv")
    df = to_standard_format(raw)
    assert list(df.columns) == ["concentration", "signal"]
    assert len(df) == 6


def test_load_old_tsv_japanese_headers():
    """旧フォーマット（タブ区切り・日本語ヘッダ）も読めること。"""
    raw = load_table(SAMPLES / "old_calibration.tsv")
    df = to_standard_format(raw)
    assert df["concentration"].iloc[0] == pytest.approx(0.0)
    assert len(df) == 6


def test_fit_calibration_almost_linear():
    df = to_standard_format(load_table(SAMPLES / "new_calibration.csv"))
    result = fit_calibration(df, name="new")
    # サンプルはほぼ y ≈ x なので、傾きはだいたい 1
    assert result.slope == pytest.approx(1.0, abs=0.05)
    assert result.r_squared > 0.99


def test_compare_new_and_old():
    new_df = to_standard_format(load_table(SAMPLES / "new_calibration.csv"))
    old_df = to_standard_format(load_table(SAMPLES / "old_calibration.tsv"))
    comparison = compare_calibrations(new_df, old_df)
    assert comparison.slope_diff != 0
    assert "傾きの差" in comparison.summary_lines()[2]


def test_alias_columns():
    raw = load_table(SAMPLES / "legacy_japanese.csv")
    df = to_standard_format(raw)
    assert len(df) == 5


def test_preprocess_rejects_too_few_points():
    bad = pd.DataFrame({"concentration": [1.0], "signal": [2.0]})
    with pytest.raises(ValueError):
        to_standard_format(bad)
