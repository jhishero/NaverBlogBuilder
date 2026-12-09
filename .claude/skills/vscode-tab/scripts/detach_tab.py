# -*- coding: utf-8 -*-
"""작업창의 탭 하나를 새 창으로 떼어 내 모니터 가운데에 놓는다 (Windows).

2026-12-09 작성자 「글쓰기 창 분리해서 가운데에 놓아줘」.
- 탭 고르기 = UI Automation (마우스 안 씀). 탭 이름이 같은 게 여럿이면 --url 로 주소창 글자를 보고 가린다.
- 옮기기 = VS Code 명령 「Move Editor into New Window」(workbench.action.moveEditorToNewWindow).
  기본 단축키가 없어 사용자 keybindings.json 에 Ctrl+K Ctrl+Alt+N 을 한 번 넣는다(없을 때만).
  키는 이 창이 맨 앞일 때만 보낸다(다른 앱으로 새지 않게). 서브메뉴(오른쪽 클릭)는 쓰지 않는다.
- 새 창 = 그 VS Code 창이 있는 모니터 작업 영역 가운데, 너비 --w · 높이 --h 비율.

usage: py -3 -X utf8 detach_tab.py --name "blog.naver.com" [--url PostWriteForm] [--w 0.6] [--h 0.92]
       py -3 -X utf8 detach_tab.py --center-only "네이버 블로그"   # 이미 떨어진 창만 가운데로
Mac: 확장 링크가 없어 지금은 Windows 만 (Mac 은 탭 오른쪽 클릭 「Move into New Window」).
"""
import argparse, ctypes, ctypes.wintypes as wt, json, os, pathlib, re, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "start-tabs" / "scripts"))
ctypes.windll.user32.SetProcessDPIAware()
import tabs_win as tw  # noqa: E402

u32 = ctypes.windll.user32
KEY = "ctrl+k ctrl+alt+n"
CMD = "workbench.action.moveEditorToNewWindow"


def ensure_keybinding():
    p = pathlib.Path(os.environ["APPDATA"]) / "Code" / "User" / "keybindings.json"
    s = p.read_text(encoding="utf-8") if p.exists() else "[]"
    if CMD in s:
        return False
    entry = '    {\n        "key": "%s",\n        "command": "%s"\n    }' % (KEY, CMD)
    i = s.rstrip().rfind("]")
    body = s[:i].rstrip()
    sep = "" if body.endswith("[") else ","
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body + sep + "\n" + entry + "\n]\n", encoding="utf-8")
    time.sleep(1.5)                                   # VS Code 가 파일을 다시 읽을 시간
    return True


def code_windows():
    out = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
    def cb(h, _):
        n = u32.GetWindowTextLengthW(h)
        if n and u32.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1)
            u32.GetWindowTextW(h, b, n + 1)
            if "Visual Studio Code" in b.value:
                out.append((h, b.value))
        return True
    u32.EnumWindows(cb, 0)
    return out


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wt.DWORD), ("rcMonitor", wt.RECT), ("rcWork", wt.RECT), ("dwFlags", wt.DWORD)]


def center(h, ref, fw, fh):
    mon = u32.MonitorFromWindow(wt.HWND(ref), 2)
    mi = MONITORINFO(); mi.cbSize = ctypes.sizeof(MONITORINFO)
    u32.GetMonitorInfoW(mon, ctypes.byref(mi))
    r = mi.rcWork
    W, H = r.right - r.left, r.bottom - r.top
    w, hh = int(W * fw), int(H * fh)
    x, y = r.left + (W - w) // 2, r.top + (H - hh) // 2
    u32.ShowWindow(wt.HWND(h), 9)                     # 최대화돼 있으면 풀기
    u32.SetWindowPos(wt.HWND(h), None, x, y, w, hh, 0x0004 | 0x0040)   # NOZORDER | SHOWWINDOW
    u32.SetForegroundWindow(wt.HWND(h))
    return x, y, w, hh


def to_front(h, wait=20):
    """작업창이 맨 앞이고 키보드·마우스가 1초 넘게 멈췄을 때만 OK.
    다른 앱이 앞이면 빼앗지 않는다 — 키(Alt 등)를 보내지도 않는다
    (2026-12-09 게임이 앞에 있을 때 Alt 를 눌러 앞으로 가져오려다 게임에 키가 들어감 → 뺌)."""
    end = time.time() + wait
    while time.time() < end:
        if u32.GetForegroundWindow() == h and tw.idle_sec() >= 1:
            return True
        time.sleep(0.3)
    return False


def address(w):
    for e in w.descendants(control_type="Edit"):
        try:
            v = e.get_value()
        except Exception:
            v = e.window_text()
        if v and re.match(r"https?://", str(v)):
            return str(v)
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", help="탭 이름에 든 글자")
    ap.add_argument("--url", default="", help="이름이 같은 탭이 여럿일 때 주소창에 든 글자")
    ap.add_argument("--w", type=float, default=0.6)
    ap.add_argument("--h", type=float, default=0.92)
    ap.add_argument("--center-only", help="이 글자가 제목에 든 VS Code 창을 가운데로만")
    a = ap.parse_args()
    h = tw.find_window()
    if not h:
        sys.exit("NO_WINDOW")
    if a.center_only:
        hits = [x for x, t in code_windows() if a.center_only in t and x != h]
        if not hits:
            sys.exit("NO_DETACHED")
        print("CENTERED", center(hits[0], h, a.w, a.h)); return
    if not to_front(h):
        sys.exit("NOT_FRONT 작업창을 앞으로 못 가져옴 — 다른 앱으로 키가 새지 않게 멈춤")
    if ensure_keybinding():
        print("단축키 넣음:", KEY, "→", CMD)
    w = tw._win(h)
    tabs = [t for t, n, p, d in tw.editor_tabs(w) if a.name in n]
    if not tabs:
        sys.exit(f"NO_TAB {a.name}")
    pick = None
    for t in tabs:
        t.select()
        time.sleep(0.6)
        if not a.url or a.url in address(w):
            pick = t
            break
    if not pick:
        sys.exit(f"NO_TAB_URL {a.url}")
    before = {x for x, _ in code_windows()}
    from pywinauto.keyboard import send_keys
    for _ in range(2):
        if u32.GetForegroundWindow() != h:
            sys.exit("NOT_FRONT")
        try:
            pick.element_info.element.SetFocus()      # 웹 화면이 Ctrl+K 를 먹지 않게
            time.sleep(0.2)
        except Exception:
            pass
        send_keys("^k^%n")
        for _ in range(30):
            time.sleep(0.2)
            new = [x for x, _ in code_windows() if x not in before]
            if new:
                time.sleep(0.8)                       # 창이 다 그려진 뒤
                print("DETACHED", center(new[0], h, a.w, a.h))
                return
    sys.exit("NOT_MOVED 단축키가 안 먹음")


if __name__ == "__main__":
    main()
