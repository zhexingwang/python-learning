"""
app.py
======
検量線エージェントの画面（Streamlit）。

起動方法:
    streamlit run src/app.py

データのアップロード方法（この画面）:
1. 「Browse files」またはドラッグ＆ドロップでファイルを選ぶ
2. 必要なら旧検量線も同様に選ぶ
3. 「解析する」を押す

初心者向けメモ:
- st.file_uploader が「アップロード」の本体です。
- アップロードされた中身はメモリ上のファイルオブジェクトとして
  loaders.load_table に渡します。
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

import streamlit as st

# `streamlit run src/app.py` でも import できるようにパスを追加
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.compare import compare_calibrations, fit_calibration
from src.loaders import load_table
from src.plot import make_calibration_figure
from src.preprocess import to_standard_format

st.set_page_config(page_title="検量線エージェント", layout="wide")

st.title("検量線データ処理エージェント")
st.caption(
    "濃度データの前処理・旧フォーマットとの比較・グラフ作成。"
    " Python 学習用のシンプル実装です。"
)

with st.expander("データのアップロード方法（ここを読む）", expanded=True):
    st.markdown(
        """
**方法A（おすすめ）: この画面でアップロード**
1. 下の「新しい検量線データ」に CSV / Excel / TSV をドラッグ＆ドロップ
2. 比較したいときは「旧検量線データ」も同様に選択
3. 「解析する」を押す

アップロードしたファイルは解析のために一時的に読み込むだけで、
勝手にディスクへ保存しません。結果は画面からダウンロードできます。

**方法B: `data/` フォルダに置く**
- 左サイドバーからサンプルやローカルファイルを選べます。
"""
    )

# ----- サイドバー: サンプル / ローカルファイル -----
st.sidebar.header("ローカルファイル（任意）")
sample_dir = ROOT / "data" / "samples"
sample_files = sorted(sample_dir.glob("*")) if sample_dir.exists() else []
sample_names = [p.name for p in sample_files]

use_sample_new = st.sidebar.selectbox(
    "新しい検量線（サンプル）",
    options=["（使わない）"] + sample_names,
    index=1 if "new_calibration.csv" in sample_names else 0,
)
use_sample_old = st.sidebar.selectbox(
    "旧検量線（サンプル）",
    options=["（使わない）"] + sample_names,
    index=1 if "old_calibration.tsv" in sample_names else 0,
)

st.subheader("1. データを用意する")
col1, col2 = st.columns(2)

with col1:
    new_upload = st.file_uploader(
        "新しい検量線データ",
        type=["csv", "xlsx", "xls", "tsv", "txt"],
        key="new_file",
        help="標準: concentration, signal 列。日本語ヘッダや別名も可。",
    )

with col2:
    old_upload = st.file_uploader(
        "旧検量線データ（任意）",
        type=["csv", "xlsx", "xls", "tsv", "txt"],
        key="old_file",
        help="旧フォーマット（タブ区切り・別名列）でもOK。",
    )

run = st.button("解析する", type="primary")


def _resolve_source(upload, sample_choice: str):
    """アップロード優先。なければサンプルを使う。"""
    if upload is not None:
        return upload, upload.name, "upload"
    if sample_choice != "（使わない）":
        path = sample_dir / sample_choice
        return path, path.name, "sample"
    return None, None, None


if run:
    new_src, new_name, new_kind = _resolve_source(new_upload, use_sample_new)
    old_src, old_name, old_kind = _resolve_source(old_upload, use_sample_old)

    if new_src is None:
        st.error("新しい検量線データがありません。アップロードするか、サンプルを選んでください。")
        st.stop()

    try:
        st.subheader("2. 読み込みと前処理")
        raw_new = load_table(new_src, filename=new_name)
        new_df = to_standard_format(raw_new)
        st.write(f"新しいデータ元: `{new_name}`（{new_kind}）")
        st.dataframe(new_df, use_container_width=True)

        old_df = None
        if old_src is not None:
            raw_old = load_table(old_src, filename=old_name)
            old_df = to_standard_format(raw_old)
            st.write(f"旧データ元: `{old_name}`（{old_kind}）")
            st.dataframe(old_df, use_container_width=True)

        st.subheader("3. 検量線の計算")
        if old_df is not None:
            comparison = compare_calibrations(new_df, old_df)
            new_fit = comparison.new
            old_fit = comparison.old
            st.code("\n".join(comparison.summary_lines()))
        else:
            new_fit = fit_calibration(new_df, name="new")
            old_fit = None
            st.code(new_fit.equation())

        st.subheader("4. グラフ")
        fig = make_calibration_figure(new_df, new_fit, old_df, old_fit)
        st.pyplot(fig)

        # ダウンロード用に PNG をメモリへ書く
        png_buf = io.BytesIO()
        fig.savefig(png_buf, format="png", dpi=150)
        png_buf.seek(0)
        st.download_button(
            "グラフをPNGでダウンロード",
            data=png_buf,
            file_name="calibration_curve.png",
            mime="image/png",
        )

        csv_buf = new_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "前処理後データ（新）をCSVでダウンロード",
            data=csv_buf,
            file_name="new_calibration_standardized.csv",
            mime="text/csv",
        )

        st.success("解析が完了しました。")

    except Exception as exc:  # 学習用: エラー内容を画面に出す
        st.error(f"解析中にエラーが発生しました: {exc}")
        st.exception(exc)
else:
    st.info("ファイルを選んで「解析する」を押してください。サンプルだけでも動けます。")
