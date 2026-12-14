#!/usr/bin/env python3
"""결과 HTML(docs/30.output 아래)을 VS Code Simple Browser로 연다.

- 로컬 서버(server.py, 8765~8775 중 빈 포트)가 없으면 뒤에서 띄운 뒤 연다. 8765 를 vscode-tab 루트 서버가 쓰면 그다음 포트.
- 다른 스킬(keyword·blogstat 등)이 화면을 보여줄 때 공용으로 쓴다.

사용:
  python -X utf8 .claude/skills/naversearch/scripts/show.py docs/30.output/33.reports/keywords/키워드목록.html
  python -X utf8 .claude/skills/naversearch/scripts/show.py search      # 네이버 검색 화면
  python -X utf8 .claude/skills/naversearch/scripts/show.py "search?type=gtrend"                 # 구글 급상승
  python -X utf8 .claude/skills/naversearch/scripts/show.py "search?type=trend&q=재수 + 정시&period=3y"  # 검색어트렌드
"""
import os
import sys
import time
import subprocess
import urllib.parse
import urllib.request
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT_DIR = os.path.join(ROOT, "docs", "30.output")
ROOT_PORT = 8765  # vscode-tab 루트 서버(open_page.py, 플래너) 자리 — 프로젝트 루트 기준이라 docs/30.output 도 보여 줌

sys.path.insert(0, HERE)
from server import open_in_vscode, server_kind, find_ns  # noqa: E402


def start_ns():
    """naversearch 서버를 뒤에서 띄우고 포트를 돌려준다 (server.py 가 빈 포트를 고름)"""
    flags = 0
    if os.name == "nt":
        flags = subprocess.CREATE_NEW_PROCESS_GROUP | 0x00000008  # DETACHED_PROCESS
    subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(HERE, "server.py"), "--no-show"],
                     cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
    for _ in range(20):
        time.sleep(0.3)
        p = find_ns()
        if p:
            return p
    sys.exit("로컬 서버를 띄우지 못했습니다.")


def is_search(arg):
    return arg in ("search", "검색") or arg.startswith("search?")


def to_url(arg):
    if is_search(arg):  # 검색 화면은 naversearch 서버만 (/proxy·/img 가 필요)
        base = f"http://127.0.0.1:{find_ns() or start_ns()}"
        if not arg.startswith("search?"):
            return base + "/search.html"
        # 예: search?type=trend&q=재수+정시&period=3y  (값은 그대로 두고 주소용으로만 인코딩)
        q = urllib.parse.parse_qsl(arg[len("search?"):].replace("+", "%2B"), keep_blank_values=True)  # +는 키워드 구분자로 유지
        return base + "/search.html?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote)
    full = os.path.normpath(os.path.join(ROOT, arg))
    out = os.path.normpath(OUT_DIR)
    if not full.startswith(out + os.sep):
        sys.exit(f"docs/30.output 아래 파일만 열 수 있습니다: {arg}")
    if not os.path.exists(full):
        sys.exit(f"파일이 없습니다: {arg}")
    rel = urllib.parse.quote(os.path.relpath(full, out).replace(os.sep, "/"))
    ns = find_ns()
    if ns:
        return f"http://127.0.0.1:{ns}/out/{rel}"
    if server_kind(ROOT_PORT) == "other":  # 루트 서버가 떠 있으면 그대로 (2026-12-14 show.py 종류 판별)
        return f"http://127.0.0.1:{ROOT_PORT}/docs/30.output/{rel}"
    return f"http://127.0.0.1:{start_ns()}/out/{rel}"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    url = to_url(sys.argv[1])
    open_in_vscode(url)
    print("VS Code에서 열기:", url)


if __name__ == "__main__":
    main()
