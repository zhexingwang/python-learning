"""
loaders.py
==========
ファイルを読んで、pandas の DataFrame（Excel のような表）にします。

このファイルの仕事は「読むこと」だけです。
列名の統一や時刻変換は clean.py に任せます。
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# このツールが対象にする拡張子
SUPPORTED_SUFFIXES = {".csv", ".tsv", ".txt"}


def guess_separator(path: Path) -> str:
    """
    1行目を見て、カンマ / タブ / セミコロンのどれかを決める。

    拡張子が .tsv や .txt なら、まずタブとみなします。
    """
    suffix = path.suffix.lower()
    if suffix in {".tsv", ".txt"}:
        return "\t"

    first_line = _read_first_line(path)
    if first_line.count("\t") >= 2:
        return "\t"
    if first_line.count(";") >= 2:
        return ";"
    return ","


def _read_first_line(path: Path) -> str:
    """文字コードを順に試して、最初の1行を読む。"""
    encodings = ["utf-8-sig", "utf-8", "cp932"]
    for encoding in encodings:
        try:
            with path.open(encoding=encoding) as file:
                return file.readline()
        except UnicodeDecodeError:
            continue
    return ""


def load_table(path: Path) -> pd.DataFrame:
    """
    1つのファイルを表として読む。

    文字化けしやすい日本語 Windows の CSV も読めるように、
    utf-8-sig → utf-8 → cp932 の順で試します。
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"ファイルが見つかりません: {path}")

    separator = guess_separator(path)
    encodings = ["utf-8-sig", "utf-8", "cp932"]
    last_error = None

    for encoding in encodings:
        try:
            df = pd.read_csv(path, sep=separator, encoding=encoding)
            if df.empty:
                raise ValueError(f"ファイルにデータがありません: {path.name}")
            return df
        except UnicodeDecodeError as error:
            last_error = error

    raise ValueError(
        f"文字コードを判定できませんでした: {path.name} / 最後のエラー: {last_error}"
    )


def list_table_files(folder: Path) -> list[Path]:
    """フォルダの中から、対象の表ファイルを名前順で返す。"""
    folder = Path(folder)
    files = []
    for path in folder.iterdir():
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES:
            files.append(path)
    files.sort()
    return files
