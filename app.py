import streamlit as st

from windows_launch_button import windows_launch_button

st.set_page_config(
    page_title="電気設計Tools ポータル",
    layout="wide",
)

# 2列で左上から行ごとに並ぶ（左・右・左・右…）
APPS = [
    {
        "name": "DXF-diff-manager",
        "name_ja": "図面差分管理ツール",
        "description": "図面の流用元との差分抽出・図面管理台帳の作成",
        "url": "https://dxf-diff-manager-cyapxlphcaajzu5mcchlcp.streamlit.app/",
        "placeholder": False,
    },
    {
        "name": "DesignDoc-register",
        "name_ja": "設計データ登録ツール（Windowsアプリ）",
        "description": "設計データや図面管理台帳などの検図・承認のための登録を実施",
        "url": "designdoc-register://",  # Windows のインストーラーが登録する起動用リンク
        "installer": "DesignDoc-register-Setup.exe",  # Windows アプリ。起動できないときの案内に使う
        "placeholder": False,
    },
    {
        "name": "Index-comparer",
        "name_ja": "出図目録･図面台帳比較ツール",
        "description": "指番の出図目録と図面台帳の整合性を確認",
        "url": "https://index-comparer-dpyarihgplsrx2urehbgma.streamlit.app/",
        "placeholder": False,
    },
    {
        "name": "Cable-checker",
        "name_ja": "展開図-ケーブル図 ケーブル番号比較",
        "description": "展開接続図とケーブル図面のケーブル番号の整合性を確認",
        "url": "https://cable-checker-c8v5eaugrnrxlvp7brqktq.streamlit.app/",
        "placeholder": False,
    },
    {
        "name": "DXF-browser-viewer",
        "name_ja": "DXFファイル表示ツール",
        "description": "DXFファイルをブラウザーで表示",
        "url": "https://dxf-browser-viewer-jjxbu9ywwbmnn9eajdxmhx.streamlit.app/",
        "placeholder": False,
    },
    {
        "name": "Drawing-genealogy",
        "name_ja": "図番親子関係グラフツール",
        "description": "図番管理台帳から図番の親子関係を家系図として可視化",
        "url": "https://drawinggenealogy-tgk8fi3darlzaewppqmd7e.streamlit.app/",
        "placeholder": False,
    },
    {
        "name": "DXF-extract-labels",
        "name_ja": "機器符号抽出ツール",
        "description": "回路図（領域の特定可）から機器符号を抽出",
        "url": "https://dxf-extract-labels-imdh5agzzybji7epk5pvuq.streamlit.app/",
        "placeholder": False,
    },
    {
        "name": "DXF-cross-checker",
        "name_ja": "展開図・内結線図整合性チェックツール",
        "description": "展開接続図とUNIT内結線図のラベルの整合性を確認",
        "url": "https://dxf-cross-checker-nkrjyzetanndragwrw4uk7.streamlit.app/",
        "placeholder": False,
    },
    {
        "name": "HostPL-comparer",
        "name_ja": "部品表比較ツール",
        "description": "パーツリストの発注用と回路図面との整合性を確認",
        "url": "https://hostpl-comparer-jja7upksm4amgjvqd7nuhv.streamlit.app/",
        "placeholder": False,
    },
]

st.title("電気設計ツール ポータル")
st.caption("各アプリはそれぞれ独立したアプリとして動作します。カードの「起動」をクリックすると新しいタブで開きます（Windowsアプリは PC 上で起動します。ブラウザの確認が出たら許可してください）。")

# st.divider()

COLUMNS_PER_ROW = 2
rows = [APPS[i:i + COLUMNS_PER_ROW] for i in range(0, len(APPS), COLUMNS_PER_ROW)]

for row in rows:
    cols = st.columns(COLUMNS_PER_ROW)
    for col, app in zip(cols, row):
        with col:
            with st.container(border=True):
                st.subheader(app["name"])
                st.markdown(
                    f"<div style='font-size:1.1rem; font-weight:600; margin:-0.5rem 0 0.5rem 0;'>{app['name_ja']}</div>",
                    unsafe_allow_html=True,
                )
                st.write(app["description"])
                if app["placeholder"]:
                    st.caption("URLは仮のプレースホルダーです（デプロイ後に差し替え）")
                if "installer" in app:
                    windows_launch_button(app["url"], app["installer"], key=f"launch-{app['name']}")
                else:
                    st.link_button("起動", app["url"], type="primary")
