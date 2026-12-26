"""Windows アプリを起動用リンクで開く「起動」ボタン。

ブラウザは起動用リンクの成否をページに知らせない。そのため次のように扱う。
- Windows 以外: 起動を試さず、インストールが必要という案内を出す（確実）
- Windows: リンクを開き、WAIT_MS の間に画面がフォーカスを失わなければ（アプリにも
  ブラウザの確認画面にも移らなければ）、起動していないとみなして案内を出す（推定。
  外れても誤りにならないよう「起動しない場合は、」を付ける）
"""
import streamlit as st

WAIT_MS = 5000
INSTALL_MESSAGE = "Windows PC で {installer} をインストールする必要があります。"
NOT_LAUNCHED_PREFIX = "起動しない場合は、"

HTML = """
<a class="launch" role="button">起動</a>
<dialog>
  <p></p>
  <form method="dialog"><button>閉じる</button></form>
</dialog>
"""

# 見た目は st.link_button(type="primary") に合わせる
CSS = """
.launch {
  display: inline-flex; align-items: center; justify-content: center;
  box-sizing: border-box; min-height: 2.5rem; padding: 0.25rem 0.75rem;
  border: 1px solid var(--st-primary-color); border-radius: var(--st-button-radius, 0.5rem);
  background: var(--st-primary-color); color: #fff;
  font-family: var(--st-font); font-size: var(--st-base-font-size, 1rem); line-height: 1.6;
  text-decoration: none; cursor: pointer; user-select: none;
}
.launch:hover { filter: brightness(0.85); }
.launch:focus-visible { outline: 2px solid var(--st-primary-color); outline-offset: 2px; }
dialog {
  max-width: min(32rem, 90vw); padding: 1.5rem;
  border: 1px solid var(--st-border-color); border-radius: 0.5rem;
  background: var(--st-background-color); color: var(--st-text-color);
  font-family: var(--st-font); font-size: var(--st-base-font-size, 1rem); line-height: 1.6;
}
dialog::backdrop { background: rgba(0, 0, 0, 0.4); }
dialog p { margin: 0 0 1rem 0; }
dialog form { text-align: right; }
dialog button {
  min-height: 2.5rem; padding: 0.25rem 1rem;
  border: 1px solid var(--st-border-color); border-radius: var(--st-button-radius, 0.5rem);
  background: var(--st-background-color); color: var(--st-text-color);
  font: inherit; cursor: pointer;
}
"""

JS = """
export default function (component) {
  const { parentElement, data } = component;
  const link = parentElement.querySelector("a.launch");
  const dialog = parentElement.querySelector("dialog");
  let timer = null;
  let left = false;

  const onLeave = () => { left = true; };
  const stopWatching = () => {
    clearTimeout(timer);
    window.removeEventListener("blur", onLeave);
    document.removeEventListener("visibilitychange", onLeave);
  };
  const show = (text) => {
    dialog.querySelector("p").textContent = text;
    if (!dialog.open) dialog.showModal();
  };

  link.href = data.url;
  link.onclick = (event) => {
    stopWatching();
    if (!/Windows NT/.test(navigator.userAgent)) {
      event.preventDefault();
      show(data.message);
      return;
    }
    // リンクの既定の動作（同じ画面で開く）で起動する。新しいタブで開くと、それだけで画面が離れてしまう
    left = false;
    window.addEventListener("blur", onLeave);
    document.addEventListener("visibilitychange", onLeave);
    timer = setTimeout(() => {
      stopWatching();
      if (!left) show(data.notLaunchedMessage);
    }, data.waitMs);
  };
  return stopWatching;
}
"""

# 部品の定義（HTML/CSS/JS）が変わったときだけ登録し直す（同名の再登録は警告になる）
@st.cache_resource(show_spinner=False)
def _get_component(definition_sig):
    return st.components.v2.component("windows_launch_button", html=HTML, css=CSS, js=JS)


def windows_launch_button(url: str, installer: str, key: str) -> None:
    message = INSTALL_MESSAGE.format(installer=installer)
    _get_component(hash((HTML, CSS, JS)))(
        key=key,
        data={
            "url": url,
            "message": message,
            "notLaunchedMessage": NOT_LAUNCHED_PREFIX + message,
            "waitMs": WAIT_MS,
        },
    )
