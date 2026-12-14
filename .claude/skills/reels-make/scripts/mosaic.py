"""얼굴 모자이크 — 사진·영상의 얼굴을 찾아 모자이크한 사본을 만든다 (원본은 읽기만).

py -3 mosaic.py <사진|영상> <저장 경로> [--strength weak|mid|strong] [--from 초 --dur 초] [--show]
  weak = 얼굴이 어렴풋이 보임 (단체 사진용), mid = 기본, strong = 알아볼 수 없음
  --show : 찾은 얼굴에 빨간 네모만 그린 확인용 그림 (사진만)
영상은 --from/--dur 구간만 잘라 모자이크 → mp4 (소리 없음, crf 14). 인코딩은 Remotion 안 ffmpeg.
얼굴 찾기: OpenCV YuNet (scripts/models/face_detection_yunet_2023mar.onnx, 프로젝트 안).
2026-12-09 작성자 「영상에도 얼굴이 나온거 넣어도 좋은데, 모자이크 할 수 있어?」 「단체사진 … 모자이크 약하게」
"""
import argparse, subprocess, sys, tempfile, shutil
from pathlib import Path
import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
MODEL = HERE / "models" / "face_detection_yunet_2023mar.onnx"
WORK = Path.home() / ".cache" / "naverblog-reels"
BLOCKS = {"light": 18, "weak": 14, "mid": 8, "strong": 5}  # 얼굴 폭을 몇 칸으로 나눌지 (클수록 약함)
# light (2026-12-12 작성자 「앞으로 모자이크를 조금 약하게」): 작성자가 직접 고친 만안초 사진처럼 칸을 잘게, 얼굴에 딱 맞게(여백 작게)
PAD = {"light": 0.15}      # 얼굴 둘레 여백 (없으면 0.25)
MINDIV = {"light": 300}   # 칸 하나의 최소 크기 = 그림 폭 / 이 값 (없으면 220)


SCORE = 0.55  # 영상은 마스크 쓴 얼굴을 놓치지 않게 0.4 (2026-12-09 초록 옷 마스크 얼굴을 놓침)


def detector(w, h):
    # OpenCV 는 한글 경로(「내 드라이브」)의 모델을 못 읽는다 → 영문 경로 작업 폴더로 복사해 씀
    m = Path(tempfile.gettempdir()) / MODEL.name
    if not m.exists() or m.stat().st_size != MODEL.stat().st_size:
        shutil.copyfile(MODEL, m)
    return cv2.FaceDetectorYN.create(str(m), "", (w, h), SCORE, 0.3, 5000)


def find(det, img, sizes=(1280,)):
    """sizes: 긴 변을 몇 px 로 줄여 찾을지. 사진은 (1280, 2560, 원본) 여러 번 → 멀리 있는 작은 얼굴도 잡음
    (2026-12-09 청년 도마 사진: 1280 하나로는 뒤쪽·단체 사진 작은 얼굴을 놓침)"""
    h, w = img.shape[:2]
    out = []
    for size in sizes:
        s = min(1.0, size / max(w, h))
        small = cv2.resize(img, (int(w * s), int(h * s))) if s < 1 else img
        det.setInputSize((small.shape[1], small.shape[0]))
        _, faces = det.detect(small)
        if faces is None:
            continue
        for f in faces:
            x, y, fw, fh = (f[:4] / s).tolist()
            if fw > w * 0.2 or fh > h * 0.2:  # 너무 큰 것은 얼굴을 잘못 잡은 것 (기준을 낮추면 생김)
                continue
            if any(_iou((x, y, fw, fh), b) > 0.3 for b in out):
                continue
            out.append((x, y, fw, fh))
    return out


def _iou(a, b):
    ax0, ay0, ax1, ay1 = a[0], a[1], a[0] + a[2], a[1] + a[3]
    bx0, by0, bx1, by1 = b[0], b[1], b[0] + b[2], b[1] + b[3]
    iw = max(0, min(ax1, bx1) - max(ax0, bx0)); ih = max(0, min(ay1, by1) - max(ay0, by0))
    inter = iw * ih
    return inter / (a[2] * a[3] + b[2] * b[3] - inter + 1e-6)


STYLE = "pixel"  # pixel = 네모 칸 · blur = 뿌옇게 (2026-12-14 작성자 「네모난 모자이크 말고, 뿌연 모자이크로」)
BLUR = {"light": 3.5, "weak": 3, "mid": 2.2, "strong": 1.6}  # 흐림 세기 = 가린 폭 / 이 값 (작을수록 더 뿌옇게)


def blur_faces(img, boxes, blocks, pad=0.25):
    """얼굴 자리를 둥근 모양으로 뿌옇게 — 가장자리는 부드럽게 섞는다."""
    h, w = img.shape[:2]
    div = next((v for k, v in BLUR.items() if BLOCKS[k] == blocks), 5)
    for x, y, fw, fh in boxes:
        x0 = int(max(0, x - fw * pad)); y0 = int(max(0, y - fh * pad))
        x1 = int(min(w, x + fw * (1 + pad))); y1 = int(min(h, y + fh * (1 + pad)))
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        roi = img[y0:y1, x0:x1]
        s = max(3.0, (x1 - x0) / div)
        bl = cv2.GaussianBlur(roi, (0, 0), s)
        bl = cv2.GaussianBlur(bl, (0, 0), s)  # 두 번 — 눈·입 윤곽까지 풀어지게
        m = np.zeros(roi.shape[:2], np.float32)
        cv2.ellipse(m, ((x1 - x0) // 2, (y1 - y0) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1.0, -1)
        m = np.clip(cv2.GaussianBlur(m, (0, 0), max(2.0, (x1 - x0) / 20)) * 1.6, 0, 1)[..., None]  # 안쪽은 꽉, 가장자리만 부드럽게
        img[y0:y1, x0:x1] = (bl * m + roi * (1 - m)).astype(np.uint8)
    return img


def pixelate(img, boxes, blocks, pad=0.25, mindiv=220):
    if STYLE == "blur":
        return blur_faces(img, boxes, blocks, pad)
    h, w = img.shape[:2]
    for x, y, fw, fh in boxes:
        x0 = int(max(0, x - fw * pad)); y0 = int(max(0, y - fh * pad))
        x1 = int(min(w, x + fw * (1 + pad))); y1 = int(min(h, y + fh * (1 + pad)))
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        roi = img[y0:y1, x0:x1]
        # 칸 하나는 그림 폭의 1/220 보다 작지 않게 — 작은 얼굴에 약한 모자이크를 하면 거의 안 가려짐
        minpx = max(4, w / mindiv)
        bw = max(2, min(blocks, int((x1 - x0) / minpx)))
        blocks_eff = bw; bh = max(2, int(blocks_eff * (y1 - y0) / (x1 - x0)))
        small = cv2.resize(roi, (bw, bh), interpolation=cv2.INTER_LINEAR)
        img[y0:y1, x0:x1] = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
    return img


def read_img(p):
    data = np.fromfile(str(p), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    # EXIF 방향
    try:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        img = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    except Exception:
        pass
    return img


def do_photo(src, dst, blocks, show, extra=(), only=False, pad=0.25, mindiv=220):
    global SCORE
    SCORE = min(SCORE, 0.45)
    img = read_img(src)
    h, w = img.shape[:2]
    boxes = []
    if not only:  # --only: 자동 찾기 없이 --box 자리만 (잘못 잡는 곳이 있을 때)
        det = detector(w, h)
        boxes = find(det, img, sizes=(1280, 2560, max(w, h)))
    # --box x,y,w,h (그림에 대한 비율 0~1): 얼굴 찾기가 놓친 자리를 직접 가림
    for b in extra:
        bx, by, bw_, bh_ = [float(v) for v in b.split(",")]
        boxes.append((bx * w, by * h, bw_ * w, bh_ * h))
    if show:
        for x, y, fw, fh in boxes:
            cv2.rectangle(img, (int(x), int(y)), (int(x + fw), int(y + fh)), (0, 0, 255), 6)
    else:
        img = pixelate(img, boxes, blocks, pad, mindiv)
    ok, buf = cv2.imencode(Path(dst).suffix or ".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 95])
    buf.tofile(str(dst))
    print(f"PHOTO_OK faces={len(boxes)} {dst}")


def ffmpeg(args):
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    r = subprocess.run([npx, "remotion", "ffmpeg", "-y", "-loglevel", "error", *args], cwd=WORK)
    if r.returncode:
        sys.exit("FFMPEG_FAIL")


def do_video(src, dst, blocks, start, dur):
    tmp = Path(tempfile.mkdtemp())
    cut = tmp / "cut.mp4"
    a = (["-ss", f"{start}"] if start else []) + ["-i", str(src)] + (["-t", f"{dur}"] if dur else [])
    ffmpeg([*a, "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(cut)])
    cap = cv2.VideoCapture(str(cut))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    global SCORE
    SCORE = min(SCORE, 0.3)
    det = detector(w, h)
    fdir = tmp / "f"; fdir.mkdir()
    recent = []  # 최근 몇 장에서 찾은 얼굴 — 한 장 놓쳐도 모자이크가 깜빡이지 않게
    n = 0; total = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        boxes = find(det, fr)
        total += len(boxes)
        recent.append(boxes); recent = recent[-15:]  # 0.5초 동안 남겨 둠
        allb = [b for bs in recent for b in bs]
        fr = pixelate(fr, allb, blocks)
        cv2.imwrite(str(fdir / f"{n:05d}.png"), fr)
        n += 1
    cap.release()
    ffmpeg(["-framerate", f"{fps}", "-i", str(fdir / "%05d.png"), "-c:v", "libx264", "-crf", "14",
            "-pix_fmt", "yuv420p", str(dst)])
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"VIDEO_OK frames={n} faces_found={total} {dst}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--strength", default="mid", choices=BLOCKS)
    ap.add_argument("--from", dest="start", type=float, default=0)
    ap.add_argument("--dur", type=float, default=0)
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--box", action="append", default=[], help="놓친 얼굴 자리 x,y,w,h (그림 비율 0~1), 여러 번")
    ap.add_argument("--only", action="store_true", help="자동 찾기 끄고 --box 자리만")
    ap.add_argument("--style", default="pixel", choices=["pixel", "blur"], help="pixel = 네모 칸 · blur = 뿌옇게")
    a = ap.parse_args()
    global STYLE
    STYLE = a.style
    a.src = str(Path(a.src).resolve()); a.dst = str(Path(a.dst).resolve())  # ffmpeg 는 작업 폴더에서 돈다
    Path(a.dst).parent.mkdir(parents=True, exist_ok=True)
    if Path(a.src).suffix.lower() in (".mp4", ".mov", ".m4v"):
        do_video(a.src, a.dst, BLOCKS[a.strength], a.start, a.dur)
    else:
        do_photo(a.src, a.dst, BLOCKS[a.strength], a.show, a.box, a.only, PAD.get(a.strength, 0.25), MINDIV.get(a.strength, 220))


if __name__ == "__main__":
    main()
