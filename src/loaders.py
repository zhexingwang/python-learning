"""
loaders.py
==========
ファイルを読み込んで、pandas の DataFrame（表）にします。

初心者向けメモ:
- DataFrame は「Excel の表」のようなものだと思ってください。
- このファイルの仕事は「読むこと」だけです。前処理は preprocess.py に任せます。
"""

from __future__ import annotations

from pathlib import Path
from typing import BinaryIO, Union

import pandas as pd

# ファイルパス（文字）か、アップロードされたバイナリのどちらかを受け取る型
FileLike = Union[str, Path, BinaryIO]


def _extension_of(file: FileLike, fallback_name: str | None = None) -> str:
    """ファイルの拡張子を小文字で返す（例: '.csv'）。"""
    if isinstance(file, (str, Path)):
        return Path(file).suffix.lower()

    # Streamlit の UploadedFile など、name 属性がある場合
    name = getattr(file, "name", None) or fallback_name or ""
    return Path(name).suffix.lower()


def load_table(file: FileLike, filename: str | None = None) -> pd.DataFrame:
    """
    CSV / Excel / タブ区切りテキストを読み込む。

    Parameters
    ----------
    file:
        パス文字列、Path、またはアップロードされたファイルオブジェクト
    filename:
        アップロード時に拡張子判定用の名前（任意）

    Returns
    -------
    pd.DataFrame
        読み込んだ表。列名はまだ元のまま（前処理前）。
    """
    ext = _extension_of(file, filename)

    if ext in {".xlsx", ".xls"}:
        # Excel: 最初のシートだけ読む（単純さを優先）
        df = pd.read_excel(file)
    elif ext in {".tsv", ".txt"}:
        # 旧フォーマット想定: タブ区切り
        df = pd.read_csv(file, sep="\t")
    elif ext == ".csv":
        df = pd.read_csv(file)
    else:
        # 拡張子が不明なときは CSV として試し、ダメならタブ区切り
        try:
            if hasattr(file, "seek"):
                file.seek(0)
            df = pd.read_csv(file)
        except Exception:
            if hasattr(file, "seek"):
                file.seek(0)
            df = pd.read_csv(file, sep="\t")

    if df.empty:
        raise ValueError("ファイルにデータがありません。中身を確認してください。")

    return df
