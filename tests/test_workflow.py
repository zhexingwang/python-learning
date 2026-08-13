"""標準形式への変換と、日次集約の動きを確認する。"""

from pathlib import Path

import pandas as pd

from src.aggregate import make_daily_summary
from src.clean import clean_file, to_standard_format, to_timestamp
from src.combine import combine_folder
from src.inspect_csv import inspect_file
from src.loaders import list_table_files, load_table
from src.run import run

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "data" / "samples"


def test_inspect_plant_a():
    info = inspect_file(SAMPLES / "plant_a_sensor.csv")
    assert info["rows"] == 8
    assert "time" in info["columns"]


def test_load_tsv():
    df = load_table(SAMPLES / "plant_c_legacy.tsv")
    assert "DateTime" in df.columns
    assert len(df) == 8


def test_clean_japanese_headers():
    df = clean_file(SAMPLES / "plant_b_sensor.csv")
    assert list(df.columns) == [
        "timestamp",
        "plant",
        "sensor",
        "value",
        "unit",
        "source_file",
    ]
    assert df["plant"].iloc[0] == "工場B"
    assert df["timestamp"].dt.year.iloc[0] == 2026


def test_clean_drops_bad_rows():
    df = clean_file(SAMPLES / "plant_d_messy.csv")
    # 欠けた値1行 + 不正な時刻1行を除く
    assert len(df) == 4
    assert df["plant"].iloc[0] == "Plant D"


def test_compact_timestamp():
    series = pd.Series([202604011530, 202604011600])
    converted = to_timestamp(series)
    assert converted.iloc[0] == pd.Timestamp("2026-04-01 15:30:00")
    assert converted.iloc[1] == pd.Timestamp("2026-04-01 16:00:00")


def test_clean_compact_file():
    df = clean_file(SAMPLES / "plant_e_compact.csv")
    assert df["timestamp"].iloc[0] == pd.Timestamp("2026-04-01 08:00:00")
    assert df["timestamp"].dt.year.min() == 2026


def test_combine_all_samples():
    files = list_table_files(SAMPLES)
    assert len(files) == 5
    combined = combine_folder(SAMPLES)
    assert len(combined) == 8 + 8 + 8 + 4 + 4
    assert set(combined["source_file"]) == {
        "plant_a_sensor.csv",
        "plant_b_sensor.csv",
        "plant_c_legacy.tsv",
        "plant_d_messy.csv",
        "plant_e_compact.csv",
    }


def test_daily_mean_plant_a_temp():
    combined = combine_folder(SAMPLES)
    summary = make_daily_summary(combined)

    row = summary[
        (summary["plant"] == "PlantA")
        & (summary["sensor"] == "TEMP-01")
        & (summary["date"].astype(str) == "2026-04-01")
    ]
    assert len(row) == 1
    assert row["row_count"].iloc[0] == 2
    assert row["value_mean"].iloc[0] == 22.25


def test_missing_required_column():
    raw = pd.DataFrame({"time": ["2026-04-01 08:00:00"], "value": [1.0]})
    try:
        to_standard_format(raw)
        assert False, "列不足なのにエラーになりませんでした"
    except ValueError as error:
        assert "工場" in str(error)


def test_run_writes_output(tmp_path):
    output = tmp_path / "daily_summary.csv"
    saved = run(SAMPLES, output)
    assert saved.exists()
    result = pd.read_csv(saved)
    assert "value_mean" in result.columns
    assert len(result) > 0
