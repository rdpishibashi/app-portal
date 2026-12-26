"""DesignDoc-register の「起動」: 他のカードと同じ表示で、起動できないときは案内を出す。

ボタンの JS は node で実行する（ブラウザは使わない。node が無ければ fail）。
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import windows_launch_button as button  # noqa: E402

MESSAGE = "Windows PC で DesignDoc-register-Setup.exe をインストールする必要があります。"
WINDOWS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/140.0"
MAC = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/605.1.15"

# ブラウザの代わり。event は起動用リンクを開いた直後に起きること
HARNESS = """
const [userAgent, event, data] = JSON.parse(process.argv[1]);
const listeners = {};
const target = {
  addEventListener: (name, f) => { listeners[name] = f; },
  removeEventListener: (name) => { delete listeners[name]; },
};
globalThis.window = target;
globalThis.document = target;
Object.defineProperty(globalThis, "navigator", { value: { userAgent } });
let pending = null;
globalThis.setTimeout = (f) => { pending = f; return 1; };
globalThis.clearTimeout = () => { pending = null; };
const p = {};
const link = {};
const dialog = { open: false, querySelector: () => p, showModal() { this.open = true; } };
const parentElement = { querySelector: (s) => (s === "dialog" ? dialog : link) };
const mount = (await import("data:text/javascript," + encodeURIComponent(process.env.JS))).default;
mount({ parentElement, data });
let prevented = false;
link.onclick({ preventDefault: () => { prevented = true; } });
if (event && listeners[event]) listeners[event]();
if (pending) pending();
console.log(JSON.stringify({ href: link.href, launched: !prevented, message: dialog.open ? p.textContent : null }));
"""


def click(user_agent, event=None):
    data = {
        "url": "designdoc-register://",
        "message": MESSAGE,
        "notLaunchedMessage": button.NOT_LAUNCHED_PREFIX + MESSAGE,
        "waitMs": button.WAIT_MS,
    }
    result = subprocess.run(
        ["node", "--input-type=module", "-e", HARNESS, "--", json.dumps([user_agent, event, data])],
        env={"JS": button.JS, "PATH": __import__("os").environ["PATH"]},
        capture_output=True, text=True, check=True,
    )
    return json.loads(result.stdout)


def test_not_windows_shows_dialog_without_launching():
    assert click(MAC) == {"href": "designdoc-register://", "launched": False, "message": MESSAGE}


def test_windows_nothing_happens_shows_dialog():
    result = click(WINDOWS)
    assert result["launched"]
    assert result["message"] == "起動しない場合は、" + MESSAGE


@pytest.mark.parametrize("event", ["blur", "visibilitychange"])
def test_windows_page_left_shows_nothing(event):
    result = click(WINDOWS, event)
    assert result["launched"]
    assert result["message"] is None


def test_card_looks_like_other_apps():
    app = AppTest.from_file(str(ROOT / "app.py")).run()
    assert not app.exception
    assert not [c.value for c in app.caption if "Setup.exe" in c.value]
    assert "DesignDoc-register" in [s.value for s in app.subheader]
