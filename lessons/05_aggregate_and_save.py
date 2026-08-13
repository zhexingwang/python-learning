"""
レッスン05: 集約して新しい CSV を書く
====================================
元のファイルは触らず、data/output/ に保存します。
"""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.aggregate import make_daily_summary, save_csv
from src.combine import combine_folder

folder = ROOT / "data" / "samples"
output_path = ROOT / "data" / "output" / "lesson05_daily_summary.csv"

combined = combine_folder(folder)
summary = make_daily_summary(combined)

print("集約結果:")
print(summary)
print()

saved = save_csv(summary, output_path)
print("保存しました:", saved)
print("元の samples フォルダは変更していません。")
