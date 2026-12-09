"""캡컷(CapCut PC) 작업 만들기 — 캡컷 장면표(json) 하나로 캡컷 프로젝트 목록에 새 작업을 넣는다.

  py -3 capcut.py <캡컷장면표.json>          만들기 (캡컷이 켜져 있으면 끄고 → 넣고 → 다시 켬)
  py -3 capcut.py <캡컷장면표.json> --keep   캡컷이 켜져 있으면 끄지 않고 멈춤 (CAPCUT_RUNNING)
  py -3 capcut.py --list                      캡컷 작업 목록 (이름·길이·자막 있는지)
  py -3 capcut.py --snap <out.png>            캡컷 창만 찍기 (Windows, 가려져 있어도)

2026-12-09 작성자 「캡컷으로 만들자」 → 「스킬에 넣어줘」. 캡컷 작업 파일(draft_content.json)은 잠겨 있지 않은 JSON 이라
작성자가 캡컷에서 직접 만든 최근 작업을 「틀」로 복사해 컷·자막·소재만 바꾼다 → 렌즈 줌·글꼴·자막 자리 같은 작성자 방식이 그대로 남는다.
음악·캡컷 효과·템플릿은 작성자가 캡컷에서 고른다.

캡컷 장면표 (결과 폴더 docs/30.output/35.reels/{name}/캡컷장면표.json 에 둔다):
  {"name": "20261209_청년도마",            결과 폴더 이름
   "draft": "1209", "title": "1209 청년도마",   캡컷 작업 폴더·목록 이름 (같은 draft 로 다시 만들면 덮어씀, 작업 번호는 그대로)
   "template": "1207",                     틀로 쓸 캡컷 작업 (없으면 자막 있는 가장 최근 작업)
   "caption": "ink",                       ink = 검은 글자 + 얇은 흰 테두리 (페르소나 caption_choice) · white = 흰 글자 + 검은 테두리 · template = 틀 그대로
   "scenes": [
     {"src": "<사진·영상 절대경로>", "from": 6.5, "dur": 2.6, "text": "“훅”\\n둘째 줄"},
     {"src": "...jpg", "dur": 2.6, "text": "...", "fx": false, "scale": 1.0},   fx = 틀의 사진 효과(렌즈 줌 등) · scale 없으면 화면 꽉 채움
     {"src": "<배경 사진>", "dur": 3.5, "card": {"url": "https://blog.naver.com/…"}}   끝 카드 = build.py 로 4K 렌더해 넣음 (재사용)
   ]}
- 사진에는 틀의 효과(1207 = 렌즈 줌)를 넣고 영상에는 넣지 않는다. 자막 없는 장면은 "text" 를 비운다.
- 얼굴은 mosaic.py 로 먼저 가린 파일을 src 로. 결과 폴더에 대본.md(컷 목록)·root_meta_info_백업.json 을 남긴다.
- 캡컷 미리보기는 흐리게 보일 수 있다 — 내보낼 때 1080p 이상.
"""
import copy
import json
import os
import pathlib
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "docs" / "30.output" / "35.reels"
MAC = sys.platform == "darwin"
DRAFTS = (pathlib.Path.home() / "Movies/CapCut/User Data/Projects/com.lveditor.draft" if MAC else
          pathlib.Path(os.environ.get("LOCALAPPDATA", "")) / "CapCut/User Data/Projects/com.lveditor.draft")
US = 1_000_000
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")
EFFECTS = {"video_effects"}                      # 사진에만 붙이는 틀의 효과
REGEN = {"videos", "texts", "canvases", "material_animations", "placeholder_infos", "speeds", "video_effects",
         "sound_channel_mappings", "material_colors", "loudnesses", "vocal_separations"}


def uid():
    return str(uuid.uuid4()).upper()


def jread(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


def jwrite(p, d, compact=False):
    pathlib.Path(p).write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":") if compact else None), encoding="utf-8")


# ---------- 캡컷 켜기·끄기 ----------
def running():
    if MAC:
        return subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe", "/NH"], capture_output=True,   # 바이트로 (없을 때 한글 안내가 cp949)
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return b"CapCut.exe" in r.stdout


def stop():
    """편집 창은 캡컷이 스스로 저장하므로 끈다 (처음 화면은 닫기 단추로 안 꺼져서 강제)."""
    if MAC:
        subprocess.run(["osascript", "-e", 'quit app "CapCut"'], capture_output=True); time.sleep(4)
        subprocess.run(["pkill", "-x", "CapCut"], capture_output=True)
    else:
        subprocess.run(["taskkill", "/IM", "CapCut.exe"], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        time.sleep(4)
        subprocess.run(["taskkill", "/F", "/IM", "CapCut.exe"], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    for _ in range(20):
        if not running():
            return True
        time.sleep(0.5)
    return False


def start():
    if MAC:
        subprocess.run(["open", "-a", "CapCut"])
        return
    exe = DRAFTS.parents[2] / "Apps" / "CapCut.exe"
    if exe.exists():
        subprocess.Popen([str(exe)], creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))


# ---------- 소재 ----------
def probe(p):
    """(kind, w, h, 길이us). 한글 경로는 OpenCV 가 못 열어 임시 영문 경로로 복사해 읽는다."""
    import cv2
    import numpy as np
    if p.suffix.lower() in IMG_EXT:
        im = cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_REDUCED_GRAYSCALE_2)
        return "photo", im.shape[1] * 2, im.shape[0] * 2, 10800 * US
    t = pathlib.Path(tempfile.gettempdir()) / f"cc_{secrets.token_hex(4)}{p.suffix}"
    shutil.copyfile(p, t)
    c = cv2.VideoCapture(str(t))
    n, fps, w, h = c.get(7), c.get(5) or 30, int(c.get(3)), int(c.get(4))
    c.release(); t.unlink()
    return "video", w, h, int(n / fps * US)


def frame(p, sec):
    import cv2
    import numpy as np
    if p.suffix.lower() in IMG_EXT:
        return cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_COLOR)
    t = pathlib.Path(tempfile.gettempdir()) / f"cc_cov{p.suffix}"
    shutil.copyfile(p, t)
    c = cv2.VideoCapture(str(t)); c.set(cv2.CAP_PROP_POS_MSEC, sec * 1000); ok, f = c.read(); c.release()
    return f if ok else None


def card_clip(spec, sc, od):
    """끝 카드 장면을 build.py 로 4K 렌더 (이미 있으면 재사용). 완성 릴스에서 잘라 쓰면 두 번 압축돼 흐려짐 (2026-12-09)."""
    dst = od / "소재" / f"끝카드_{pathlib.Path(sc.get('src', 'card')).stem}.mp4"
    if dst.exists():
        return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    name = f"{spec['name']}__card"
    tmp = pathlib.Path(tempfile.gettempdir()) / f"{name}.json"
    jwrite(tmp, {"name": name, "brand": spec.get("brand", {"caption": "ink", "font": "gowun"}),
                 "scenes": [{k: v for k, v in sc.items() if k in ("src", "dur", "card", "from")}]})
    r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "build.py"), str(tmp), "--4k"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    made = OUT / name / f"{name}.mp4"
    if r.returncode or not made.exists():
        sys.exit("CARD_FAIL " + (r.stdout + r.stderr)[-600:])
    shutil.move(str(made), dst); shutil.rmtree(OUT / name, ignore_errors=True)
    return dst


# ---------- 틀 ----------
def drafts():
    root = jread(DRAFTS / "root_meta_info.json")
    return sorted(root["all_draft_store"], key=lambda x: -x.get("tm_draft_modified", 0))


def pick_template(name, target):
    if name:
        return DRAFTS / name
    for e in drafts():
        p = pathlib.Path(e["draft_fold_path"])
        if p.name == target or not (p / "draft_content.json").exists():
            continue
        d = jread(p / "draft_content.json")
        types = [t["type"] for t in d["tracks"]]
        if "video" in types and "text" in types:
            return p
    sys.exit("NO_TEMPLATE 자막이 있는 캡컷 작업이 하나도 없음 — 캡컷에서 사진+자막 작업을 하나 만들어 두세요")


def video_material(photo):
    """영상 소재 모양: 아무 작업에서나 type=video 하나를 빌림. 없으면 사진 소재를 영상으로 바꿔 씀."""
    for e in drafts():
        f = pathlib.Path(e["draft_fold_path"]) / "draft_content.json"
        if f.exists():
            for v in jread(f)["materials"].get("videos", []):
                if v.get("type") == "video":
                    return v
    v = copy.deepcopy(photo); v["type"] = "video"
    return v


def caption(tm, text, mode):
    c = json.loads(tm["content"]); st = c["styles"][0]
    if mode in ("ink", "white"):
        ink = mode == "ink"
        st["fill"]["content"]["solid"]["color"] = [0.0] * 3 if ink else [1.0] * 3
        if st.get("strokes"):
            st["strokes"][0]["content"]["solid"]["color"] = [1.0] * 3 if ink else [0.0] * 3
            st["strokes"][0]["width"] = 0.04 if ink else 0.06
        tm.update(text_color="#000000" if ink else "#ffffff", border_color="#ffffff" if ink else "#000000", border_width=0.05 if ink else 0.08)
    st["range"] = [0, len(text)]
    c["text"], c["styles"] = text, [st]
    tm["content"] = json.dumps(c, ensure_ascii=False)


# ---------- 만들기 ----------
def build(spec_path, keep=False):
    spec = jread(spec_path)
    od = OUT / spec["name"]; od.mkdir(parents=True, exist_ok=True)
    draft = spec.get("draft") or time.strftime("%m%d")
    title = spec.get("title") or draft
    new = DRAFTS / draft
    was_running = running()
    if was_running:
        if keep:
            sys.exit("CAPCUT_RUNNING 캡컷을 닫고 다시 하세요 (--keep 없이 하면 알아서 끄고 켬)")
        if not stop():
            sys.exit("CAPCUT_STILL_RUNNING")
    tpl = pick_template(spec.get("template"), draft)
    work = pathlib.Path(tempfile.mkdtemp()) / "tpl"
    shutil.copytree(tpl, work, ignore=shutil.ignore_patterns("audio_record", "textReading", "agent", "patch"))  # 틀이 target 이어도 안전
    keep_id = jread(new / "draft_meta_info.json")["draft_id"] if (new / "draft_meta_info.json").exists() else None
    scenes = []
    for sc in spec["scenes"]:
        sc = dict(sc)
        if sc.get("card"):
            sc.update(src=str(card_clip(spec, sc, od)), text="", fx=False, scale=1.0)
            sc.pop("from", None)
        scenes.append(sc)

    base = jread(work / "draft_content.json")
    M = base["materials"]
    byid = {x["id"]: (k, x) for k, v in M.items() if isinstance(v, list) for x in v if isinstance(x, dict) and "id" in x}
    vtrack = copy.deepcopy(next(t for t in base["tracks"] if t["type"] == "video"))
    ttrack = copy.deepcopy(next(t for t in base["tracks"] if t["type"] == "text"))
    vseg0, tseg0 = vtrack["segments"][0], ttrack["segments"][0]
    photo0, text0 = byid[vseg0["material_id"]][1], byid[tseg0["material_id"]][1]
    vid0 = video_material(photo0)
    for k in REGEN:
        if k in M:
            M[k] = []
    vtrack.update(id=uid(), segments=[]); ttrack.update(id=uid(), segments=[])
    W, H = base["canvas_config"]["width"], base["canvas_config"]["height"]
    now = int(time.time() * US)
    t0, dm, size = 0, [], 0
    for sc in scenes:
        p = pathlib.Path(sc["src"])
        kind, w, h, mdur = probe(p)
        dur, ss, text = int(sc["dur"] * US), int(sc.get("from", 0) * US), sc.get("text", "")
        size += p.stat().st_size
        mat = copy.deepcopy(photo0 if kind == "photo" else vid0)
        mat.update(id=uid(), path=p.as_posix(), material_name=p.name, width=w, height=h, duration=mdur, type=kind)
        if kind == "video":
            mat.update(has_audio=True, local_material_id=str(uuid.uuid4()), unique_id=secrets.token_hex(16))
        M.setdefault("videos", []).append(mat)
        refs = []
        for r in vseg0["extra_material_refs"]:
            k, x = byid[r]
            if k in EFFECTS and (kind == "video" or sc.get("fx") is False):
                continue
            y = copy.deepcopy(x); y["id"] = uid(); M.setdefault(k, []).append(y); refs.append(y["id"])
        fit_h = W / w * h                                       # 캔버스 폭에 맞췄을 때 높이 → 꽉 채우는 배율
        fill = H / fit_h if fit_h < H else 1.0
        sc_ = sc.get("scale", fill)
        s = copy.deepcopy(vseg0)
        s.update(id=uid(), material_id=mat["id"], extra_material_refs=refs,
                 source_timerange={"start": ss, "duration": dur}, target_timerange={"start": t0, "duration": dur})
        s["clip"]["scale"] = {"x": round(sc_, 4), "y": round(sc_, 4)}
        s["clip"]["transform"] = {"x": 0.0, "y": 0.0}
        vtrack["segments"].append(s)
        dm.append({"ai_group_type": "", "create_time": now // US, "duration": mdur if kind == "video" else 5 * US, "enter_from": 0,
                   "extra_info": p.name, "file_Path": p.as_posix(), "height": h, "id": str(uuid.uuid4()), "import_time": now // US,
                   "import_time_ms": now, "item_source": 1, "material_color_tag": "", "md5": "", "metetype": kind,
                   "roughcut_time_range": {"duration": -1, "start": -1}, "sub_time_range": {"duration": -1, "start": -1}, "type": 0, "width": w})
        if text:
            tm = copy.deepcopy(text0); tm["id"] = uid()
            caption(tm, text, spec.get("caption", "ink"))
            M["texts"].append(tm)
            trefs = []
            for r in tseg0["extra_material_refs"]:
                k, x = byid[r]; y = copy.deepcopy(x); y["id"] = uid(); M.setdefault(k, []).append(y); trefs.append(y["id"])
            ts = copy.deepcopy(tseg0)
            ts.update(id=uid(), material_id=tm["id"], extra_material_refs=trefs, target_timerange={"start": t0, "duration": dur})
            ttrack["segments"].append(ts)
        t0 += dur

    old_tl, new_tl = base["id"], uid()
    base.update(id=new_tl, duration=t0, name="",
                tracks=[vtrack, ttrack] + [t for t in base["tracks"] if t["type"] not in ("video", "text") and not t["segments"]])
    txt = json.dumps(base, ensure_ascii=False, separators=(",", ":"))
    tl = work / "Timelines"
    if (tl / old_tl).exists():
        (tl / old_tl).rename(tl / new_tl)
    for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp"):
        for d in (work, tl / new_tl):
            if d.exists():
                (d / f).write_text(txt, encoding="utf-8")
    (work / "key_value.json").write_text("{}", encoding="utf-8")
    meta = jread(work / "draft_meta_info.json")
    old_id, new_id = meta["draft_id"], keep_id or uid()
    for f in (tl / "project.json", tl / "project.json.bak"):
        if f.exists():
            f.write_text(f.read_text(encoding="utf-8").replace(old_tl, new_tl).replace(old_id, new_id), encoding="utf-8")
    for g in meta.get("draft_materials", []):
        g["value"] = dm if g["type"] == 0 else []
    meta.update(draft_id=new_id, draft_name=title, draft_fold_path=new.as_posix(), tm_draft_create=now, tm_draft_modified=now,
                tm_duration=t0, draft_timeline_materials_size_=size)
    jwrite(work / "draft_meta_info.json", meta)
    f = frame(pathlib.Path(scenes[0]["src"]), scenes[0].get("from", 0) + 1)
    if f is not None:
        import cv2
        cov = cv2.imencode(".jpg", cv2.resize(f, (540, int(540 * f.shape[0] / f.shape[1]))))[1].tobytes()
        for d in (work, tl / new_tl):
            if d.exists():
                (d / "draft_cover.jpg").write_bytes(cov)
    if new.exists():
        shutil.rmtree(new)
    shutil.move(str(work), new)

    shutil.copyfile(DRAFTS / "root_meta_info.json", od / "root_meta_info_백업.json")
    root = jread(DRAFTS / "root_meta_info.json")
    store = [x for x in root["all_draft_store"] if pathlib.Path(x["draft_fold_path"]) != new]
    e = copy.deepcopy(next((x for x in root["all_draft_store"] if pathlib.Path(x["draft_fold_path"]) == tpl), store[0]))
    sep = "/" if MAC else "\\"
    e.update(draft_id=new_id, draft_name=title, draft_fold_path=new.as_posix(), draft_cover=new.as_posix() + sep + "draft_cover.jpg",
             draft_json_file=new.as_posix() + sep + "draft_content.json", tm_draft_create=now, tm_draft_modified=now, tm_duration=t0,
             draft_timeline_materials_size=size)
    root["all_draft_store"] = [e] + store
    root["draft_ids"] = len(root["all_draft_store"])
    jwrite(DRAFTS / "root_meta_info.json", root)

    lines = [f"# {title} — 캡컷 대본", "", f"캡컷 작업: {title} (폴더 {draft}) · 틀 {tpl.name} · {t0 / US:.1f}초 · {len(scenes)}컷", "",
             "| # | 소재 | 초 | 자막 |", "|---|---|---|---|"]
    for i, sc in enumerate(scenes, 1):
        p = pathlib.Path(sc["src"])
        frm = f" ({sc.get('from', 0)}s~)" if p.suffix.lower() not in IMG_EXT else ""
        lines.append(f"| {i} | {p.name}{frm} | {sc['dur']} | {sc.get('text', '').replace(chr(10), ' / ') or '(자막 없음)'} |")
    (od / "대본.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    jwrite(od / "캡컷장면표.json", spec) if pathlib.Path(spec_path).resolve() != (od / "캡컷장면표.json").resolve() else None
    if was_running or not keep:
        start()
    print(f"CAPCUT_OK {title} {t0 / US:.1f}s {len(scenes)}컷 틀={tpl.name} → {new}")


def snap(out):
    """캡컷 창(가장 큰 것)만 PrintWindow 로 찍기 — Windows."""
    import ctypes
    from ctypes import wintypes as WT
    from PIL import Image
    u, g = ctypes.windll.user32, ctypes.windll.gdi32
    u.SetProcessDPIAware()
    pids = {int(l.split(",")[1].strip('"')) for l in subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe", "/FO", "CSV", "/NH"],
            capture_output=True).stdout.decode("ascii", "replace").splitlines() if l.startswith('"CapCut')}
    found = []

    @ctypes.WINFUNCTYPE(WT.BOOL, WT.HWND, WT.LPARAM)
    def cb(h, _):
        pid = WT.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if u.IsWindowVisible(h) and pid.value in pids:
            r = WT.RECT(); u.GetWindowRect(h, ctypes.byref(r)); found.append(((r.right - r.left) * (r.bottom - r.top), h, r))
        return True
    u.EnumWindows(cb, 0)
    if not found:
        sys.exit("NO_WINDOW")
    _, h, r = max(found, key=lambda x: x[0])
    w, hh = r.right - r.left, r.bottom - r.top
    dc = u.GetWindowDC(h); mdc = g.CreateCompatibleDC(dc); bmp = g.CreateCompatibleBitmap(dc, w, hh); g.SelectObject(mdc, bmp)
    u.PrintWindow(h, mdc, 2)

    class BI(ctypes.Structure):
        _fields_ = [("a", WT.DWORD), ("w", WT.LONG), ("h", WT.LONG), ("p", WT.WORD), ("b", WT.WORD), ("c", WT.DWORD),
                    ("s", WT.DWORD), ("x", WT.LONG), ("y", WT.LONG), ("u", WT.DWORD), ("i", WT.DWORD)]
    bi = BI(ctypes.sizeof(BI), w, -hh, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * hh * 4); g.GetDIBits(mdc, bmp, 0, hh, buf, ctypes.byref(bi), 0)
    im = Image.frombuffer("RGBA", (w, hh), buf, "raw", "BGRA", 0, 1).convert("RGB")
    im.thumbnail((1400, 1400)); im.save(out)
    print("SNAP_OK", out)


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--list":
        for e in drafts():
            p = pathlib.Path(e["draft_fold_path"]) / "draft_content.json"
            has = p.exists() and "text" in [t["type"] for t in jread(p)["tracks"]]
            print(f"{e['draft_name']}\t{p.parent.name}\t{e.get('tm_duration', 0) / US:.1f}s\t{'자막' if has else '-'}")
    elif a[0] == "--snap":
        snap(a[1])
    else:
        build(a[0], keep="--keep" in a)


if __name__ == "__main__":
    main()
