"""
run.py
======
見る → そろえる → 足す → 集約する → 保存する、を一度につなぎます。

使い方:
    python src/run.py
    python src/run.py data/my_csv
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.aggregate import make_daily_summary, save_csv
from src.combine import combine_folder
from src.inspect_csv import print_inspect
DEFAULT_INPUT = ROOT / "data" / "samples"
DEFAULT_OUTPUT = ROOT / "data" / "output" / "daily_summary.csv"


def run(input_folder: Path, output_path: Path) -> Path:
    print("=== 1. まず見る ===")
    from src.loaders import list_table_files

    files = list_table_files(input_folder)
    if not files:
        raise ValueError(f"対象ファイルがありません: {input_folder}")

    # 全部を詳しく出すと長いので、最初の1ファイルだけ見る
    print_inspect(files[0])
    print("対象ファイル数:", len(files))
    print()

    print("=== 2-5. そろえて足す ===")
    combined = combine_folder(input_folder)
    print("結合後の行数:", len(combined))
    print()

    print("=== 6. 日ごとに集約する ===")
    summary = make_daily_summary(combined)
    print(summary)
    print()

    print("=== 7. 新しい CSV に書く ===")
    saved = save_csv(summary, output_path)
    print("保存先:", saved)
    return saved


if __name__ == "__main__":
    if len(sys.argv) >= 2:
        folder = Path(sys.argv[1])
    else:
        folder = DEFAULT_INPUT

    run(folder, DEFAULT_OUTPUT)
