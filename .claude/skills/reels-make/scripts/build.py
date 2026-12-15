"""릴스 만들기 — 장면표(json) 하나로 세로 1080×1920 mp4 를 만든다 (Remotion).

  py -3 build.py <장면표.json>            영상 만들기
  py -3 build.py <장면표.json> --still N   N초 장면 한 장만 png 로 (빨리 보기)
  py -3 build.py <장면표.json> --4k        2160×3840 (글자·사진이 또렷, 영상은 원본 화질 이상 안 됨 — 2026-12-08 작성자 「4k로 만들어줘」)
  py -3 build.py <장면표.json> --script <대본.md>   대본(작성자가 고친 자막)을 장면표에 넣고 만든다 (2026-12-08 「글씨 대본을 주면 내가 수정」)
  py -3 build.py --setup                   작업 폴더·Remotion 설치만
  장면표에 "kind": "story" 면 장면마다 스토리 그림 한 장(png, 1080×1920) — 영상 없이

장면표:
  {"name": "20261208_우리숲시계", "brand": {"accent": "#0011ff"},
   "scenes": [{"src": "<사진·영상 절대경로>", "from": 48, "dur": 2.5, "text": "자막", "pos": "upper|top|center|bottom", "sub": "작은 글"}]}
  brand.caption = box(흰 판 검정 글자, 노하우드 기본) | outline(흰 글자 테두리) | plate · 장면마다 style 로 바꿈
  fit = contain (스크린샷·문서, 위아래 검정) · card = {"url": …} 끝 카드 (src 없으면 갈색 바탕만)

- 원본(remotion/)은 프로젝트 안(git), 설치·렌더는 ~/.cache/naverblog-reels (구글 드라이브 동기화 피함, node_modules 수만 개).
- Node 는 setup-env 가 설치: Mac ~/.local/node · Windows Program Files\\nodejs (winget) → 없으면 PATH 의 node.
- 영상은 쓸 구간만 잘라(소리 뺌) 넣는다. 음악은 인스타그램 앱에서 고른다(저작권).
- 결과: docs/30.output/35.reels/{name}/{name}.mp4 (+ 장면표 복사본)
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent
ROOT = SKILL.parents[2]
SRC = SKILL / "remotion"
WORK = pathlib.Path.home() / ".cache" / "naverblog-reels"
OUT = ROOT / "docs" / "30.output" / "35.reels"
IMG = {".jpg", ".jpeg", ".png", ".webp", ".heic"}


def env():
    e = dict(os.environ)
    nbs = [pathlib.Path.home() / ".local" / "node" / "bin"]  # Mac (setup-env)
    if os.name == "nt":  # Windows: winget OpenJS.NodeJS.LTS (터미널이 설치 전에 켜졌어도 찾게)
        nbs.append(pathlib.Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "nodejs")
    for nb in nbs:
        if nb.exists():
            e["PATH"] = str(nb) + os.pathsep + e.get("PATH", "")
    return e


def npx(*args, **kw):
    exe = "npx.cmd" if os.name == "nt" else "npx"
    e = env()
    return subprocess.run([shutil.which(exe, path=e["PATH"]) or exe, *args], cwd=WORK, env=e, **kw)


def setup():
    WORK.mkdir(parents=True, exist_ok=True)
    # 원본을 작업 폴더로 (package.json 이 바뀌었으면 다시 설치)
    old = (WORK / "package.json").read_text(encoding="utf8") if (WORK / "package.json").exists() else ""
    new = (SRC / "package.json").read_text(encoding="utf8")
    if (WORK / "src").exists():
        shutil.rmtree(WORK / "src")
    shutil.copytree(SRC / "src", WORK / "src")
    hg = WORK / "public" / "fonts" / "SeoulHangangM.woff"   # 서울한강체: 재배포 제한 글꼴이라 프로젝트에 두지 않고 눈누 CDN 에서 받아 작업 폴더에만 둔다
    if not hg.exists() or hg.stat().st_size < 100000:
        try:
            import urllib.request
            hg.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve("https://cdn.jsdelivr.net/gh/projectnoonnu/noonfonts_two@1.0/SeoulHangangM.woff", hg)
        except Exception as e:
            print("서울한강체 못 받음(기본 글꼴로 대신):", e)
    if (SRC / "public" / "fonts").exists():   # 프로젝트에 넣은 글꼴 (마루부리 등)
        shutil.copytree(SRC / "public" / "fonts", WORK / "public" / "fonts", dirs_exist_ok=True)
    # 바이트 그대로 — write_text 는 Windows 에서 줄바꿈을 CRLF 로 바꿔, setup-env 의 해시 비교가 늘 FAILED 였다 (2026-12-14)
    shutil.copyfile(SRC / "package.json", WORK / "package.json")
    if old != new or not (WORK / "node_modules" / ".bin").exists():
        exe = "npm.cmd" if os.name == "nt" else "npm"
        e = env()   # 방금 설치한 Node 는 이 창 PATH 에 없음 → 찾은 경로로 실행 (2026-12-09 Windows)
        r = subprocess.run([shutil.which(exe, path=e["PATH"]) or exe, "install", "--no-audit", "--no-fund"], cwd=WORK, env=e)
        if r.returncode:
            sys.exit("SETUP_FAIL npm install")
    print("SETUP_OK", WORK)


def other_pc(p):
    """다른 PC 에서 짠 장면표의 경로를 이 PC 경로로 (2026-12-09 작성자 「어제 저녁에 mac 에서 작업 했던 기록 여기에서도 가능하지?」).
    Mac 「…/GoogleDrive-…/다른 컴퓨터/<PC 이름>/노하우드/…」 = Windows 「D:/노하우드/…」 (구글 드라이브 백업 폴더) 처럼
    드라이브 뒤 경로가 같으면 찾아 준다. 있으면 그대로."""
    src = pathlib.Path(os.path.expanduser(p))
    if src.exists():
        return src
    s = p.replace("\\", "/")
    if "/다른 컴퓨터/" in s:                                   # Mac → Windows
        tail = s.split("/다른 컴퓨터/", 1)[1].split("/", 1)[-1]   # PC 이름 다음부터
        if os.name == "nt":
            import string
            for d in string.ascii_uppercase:
                c = pathlib.Path(f"{d}:/") / tail
                if c.exists():
                    return c
    elif len(s) > 2 and s[1] == ":":                           # Windows → Mac
        tail = s[3:]
        if tail.startswith("내 드라이브/"):   # Windows 「G:/내 드라이브/…」 = Mac 「GoogleDrive-…/내 드라이브/…」
            for drive in (pathlib.Path.home() / "Library" / "CloudStorage").glob("GoogleDrive-*"):
                if (drive / tail).exists():
                    return drive / tail
        # glob 패턴은 한글 NFC/NFD 가 다르면 못 찾는다(Python 3.12, 2026-12-15 렌더가 NO_FILE) → 폴더를 열어 exists() 로 확인
        for drive in (pathlib.Path.home() / "Library" / "CloudStorage").glob("GoogleDrive-*"):
            for pc in (drive / "다른 컴퓨터").glob("*"):
                if (pc / tail).exists():
                    return pc / tail
    return src


def prep(spec):
    """장면 재료를 public/<name>/ 에: 영상은 구간만 잘라 h264(소리 없음), 사진은 방향 바로잡아 jpg."""
    pub = WORK / "public" / spec["name"]
    if pub.exists():
        shutil.rmtree(pub)
    pub.mkdir(parents=True)
    scenes = []
    for i, s in enumerate(spec["scenes"], 1):
        t = dict(s)
        if not s.get("src"):   # 끝 카드처럼 사진 없는 장면
            scenes.append(t)
            continue
        src = other_pc(s["src"])
        if not src.exists():
            sys.exit(f"NO_FILE {i}: {src}")
        if src.suffix.lower() in IMG:
            from PIL import Image, ImageOps
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            im.thumbnail((2160, 2160))
            name = f"{i:02d}.jpg"
            im.save(pub / name, quality=90)
            t["type"] = "image"
        else:
            name = f"{i:02d}.mp4"
            dur = float(s.get("dur", 3)) * float(s.get("speed", 1)) + 0.5
            r = npx("remotion", "ffmpeg", "-v", "error", "-y", "-ss", str(s.get("from", 0)), "-i", str(src), "-t", str(dur),
                    "-an", "-vf", "scale='min(2160,iw)':-2", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p",
                    str(pub / name), capture_output=True, text=True)
            if r.returncode:
                sys.exit(f"CUT_FAIL {i}: {r.stderr[-400:]}")
            t["type"] = "video"
            t["from"] = 0
        t["file"] = f"{spec['name']}/{name}"
        t.pop("src", None)
        scenes.append(t)
    return {"fps": 30, "scenes": scenes, "brand": spec.get("brand", {}), "still": spec.get("kind") == "story"}


def apply_script(spec, path):
    """대본.md 의 「## N」 아래 글(> 설명 줄 빼고)을 N 번째 장면 text 로. 끝 카드 장면은 괄호 안내문이면 건너뜀."""
    import re
    parts = re.split(r"^## (\d+)\s*$", pathlib.Path(path).read_text(encoding="utf8"), flags=re.M)
    for n, body in zip(parts[1::2], parts[2::2]):
        i = int(n) - 1
        if not 0 <= i < len(spec["scenes"]):
            continue
        # 장면 설명 줄(「> … · N초」)만 빼고, 편집기가 이어 붙인 「> 」는 떼어 자막으로 (12-08 작성자 대본에서 모든 줄에 > 가 붙어 옴)
        lines = [l for l in body.strip("\n").splitlines() if not re.match(r"^>.*·\s*[\d.]+초\s*$", l)]
        txt = "\n".join(re.sub(r"^>\s?", "", l) for l in lines).strip()
        sc = spec["scenes"][i]
        if "card" in sc:
            if txt and not txt.startswith("("):
                sc["card"]["line"] = txt
            continue
        sc["text"] = txt
    return spec


def main():
    a = sys.argv[1:]
    if a and a[0] == "--setup":
        return setup()
    if not a:
        sys.exit(__doc__)
    spec_path = pathlib.Path(a[0]).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf8"))
    if "--script" in a:
        apply_script(spec, a[a.index("--script") + 1])
        spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf8")
    setup()
    props = prep(spec)
    pf = WORK / "props.json"
    pf.write_text(json.dumps(props, ensure_ascii=False), encoding="utf8")
    od = OUT / spec["name"]
    od.mkdir(parents=True, exist_ok=True)
    if spec_path != (od / "장면표.json").resolve():   # 결과 폴더의 장면표로 다시 렌더할 때는 복사 안 함
        shutil.copyfile(spec_path, od / "장면표.json")
    if spec.get("kind") == "story":   # 스토리: 장면마다 그림 한 장
        at = 0
        for i, s in enumerate(spec["scenes"], 1):
            png = od / f"스토리_{i:02d}.png"
            r = npx("remotion", "still", "src/index.jsx", "Reel", str(png), f"--props={pf}", "--timeout=240000", f"--frame={at + 1}")
            if r.returncode:
                sys.exit("STILL_FAIL")
            at += round(float(s.get("dur", 3)) * 30)
            print("STORY_OK", png)
        return
    if "--still" in a:
        sec = float(a[a.index("--still") + 1])
        png = od / f"미리보기_{sec:g}s.png"
        r = npx("remotion", "still", "src/index.jsx", "Reel", str(png), f"--props={pf}", "--timeout=240000", f"--frame={int(sec * 30)}")
        sys.exit(r.returncode or print("STILL_OK", png))
    mp4 = od / f"{spec['name']}.mp4"
    r = npx("remotion", "render", "src/index.jsx", "Reel", str(mp4), f"--props={pf}", "--timeout=240000", "--codec=h264", "--crf=14", "--concurrency=4", *(["--scale=2"] if "--4k" in a else []))
    if r.returncode:
        sys.exit("RENDER_FAIL")
    print("RENDER_OK", mp4, f"{mp4.stat().st_size / 1e6:.1f}MB", f"{sum(s.get('dur', 3) for s in spec['scenes']):.1f}s")


if __name__ == "__main__":
    main()
