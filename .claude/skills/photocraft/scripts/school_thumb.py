# -*- coding: utf-8 -*-
"""출강 썸네일 (2026-12-08 작성자: 「유치원, 초등학교 출강다녀와서 블로그 쓸 때, 그 초등학교 배경을 넣고,
ooo 유치원, ooo 초등학교 목공 수업 이런식으로 넣고 싶어」 · 「노하우드 목공방 이름도 넣어죠. 노하우드 로고도 넣어줘.」).

학교 건물 사진 배경(원본 해상도 정사각) + 위쪽 남색 그늘
  + 로고 심볼(흰색) · 「노하우드 목공방」  (맨 위 작은 줄)
  + 흰 글자 「학교 이름」
  + 갈색 알약 「목공 수업」
PhotoCraft(창 없는 엔진)가 있으면 PNG + PSD(레이어·글자 고치기 가능), 없으면 PIL 로 PNG 만.

usage: py -3 -X utf8 school_thumb.py <학교 건물 사진> <결과.png> "<학교 이름>"
          [--line2 "목공 수업"] [--y 200] [--brand "노하우드 목공교육공방"] [--logo <흰색 심볼 png>] [--pil]
  - 세로 사진이면 y 부터 정사각으로 자른다(기본 200 — 하늘이 위에 남게). 간판이 가려지면 y 를 바꾼다.
  - 학교 이름이 85% 폭을 넘으면 알린다 → 줄여 쓰기 (예: 「○○초등학교」→「○○초」).
  - 로고 기본값 = docs/10.input/images/로고/노하우드_심볼_흰색.png (여백 자른 복사본, 원본 D:/노하우드/노하우드 로고 최종/PNG (투명배경)/PNG (6).png)
"""
import argparse, os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("line1")
ap.add_argument("--line2", default="목공 수업"); ap.add_argument("--y", type=int, default=200)
ap.add_argument("--brand-up", type=int, default=0)   # 공방 이름 줄만 위로 올림(3024 기준 px) — 12-30 작성자 「노하우드 목공교육공방을 조금 위로 올리자」
ap.add_argument("--brand", default="노하우드 목공교육공방")   # 12-08 작성자 「노하우드 목공교육공방으로 바꿔줘」
ap.add_argument("--logo", default=os.path.join(ROOT, "docs", "10.input", "images", "로고", "노하우드_심볼_흰색.png"))
ap.add_argument("--pil", action="store_true", help="PhotoCraft 가 있어도 PIL 로")
a = ap.parse_args()
BROWN, NAVY = "#6B4426", "#0E2340"
# 자리 (3024 기준, 크기에 맞춰 S 배)
BRAND_Y, BRAND_H, BRAND_SIZE = 405, 215, 150      # 12-08 작성자: 185 로 키웠다가 「한단계 뒤 크기로 줄이자」 → 150      # 로고 줄: 가운데 높이·심볼 높이·글자 크기
L1_Y, L1_SIZE = 790, 250
PILL = (930, 1260); L2_Y, L2_SIZE = 1180, 230
# 글자 묶음 전체를 아래로 — 묶음 가운데가 그림 가운데보다 약간 위 (12-08 작성자 「전체적으로 글씨를 중앙보다 약간 위로 옮기자」)
DY = 480
BRAND_Y, L1_Y, L2_Y, PILL = BRAND_Y + DY, L1_Y + DY, L2_Y + DY, (PILL[0] + DY, PILL[1] + DY)
BRAND_Y -= a.brand_up
# 그늘: 글자 묶음 뒤를 어둡게 (위치 0=맨 위 ~ 1=맨 아래, 불투명도)
SHADE = [(0, 0.28), (0.22, 0.52), (0.58, 0.52), (0.76, 0)]


def square_size():
    w0, h0 = ImageOps.exif_transpose(Image.open(a.src)).size
    return w0, h0, min(w0, h0)


def by_photocraft():
    sys.path.insert(0, HERE)
    try:
        import pcraft
        if not os.path.exists(pcraft.CLI):
            return False
    except Exception:
        return False
    src, out = os.path.abspath(a.src), os.path.abspath(a.out)
    if Image.open(src).size != ImageOps.exif_transpose(Image.open(src)).size:   # EXIF 회전이 남은 사진 → PIL
        return False
    w0, h0, W = square_size(); S = W / 3024
    roots = [os.path.dirname(src)] + ([os.path.dirname(os.path.abspath(a.logo))] if a.logo and os.path.exists(a.logo) else [])
    app = pcraft.Headless(roots, os.path.dirname(out))
    app.new(W, W, background="white")
    app.place(src, scale=100, center=[W / 2, h0 / 2 - a.y if h0 > w0 else h0 / 2], name="학교 배경")
    app.shape("rect", [0, 0, W, W], name="글자 그늘", fill={"gradient": {"stops": [[0, NAVY], [1, NAVY]],
              "opacityStops": [list(x) for x in SHADE], "angle": -90}})
    shadow = lambda lid, op=55: (app.select(lid), app.ex("layer.layerStyle.dropShadow", {"color": "#000000", "opacity": op, "angle": 90, "distance": 8 * S, "size": 26 * S}, soft=True))
    # 로고 줄: [심볼] 노하우드 목공방 — 가운데 정렬
    fb = ImageFont.truetype(FONT, int(BRAND_SIZE * S)); _var(fb, 800)
    tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(a.brand, font=fb)
    lw = lh = 0
    if a.logo and os.path.exists(a.logo):
        lw0, lh0 = Image.open(a.logo).size; lh = BRAND_H * S; lw = lw0 * lh / lh0
    gap = 40 * S if lw else 0
    x0 = W / 2 - (lw + gap + tw) / 2
    if lw:
        lg = app.place(os.path.abspath(a.logo), scale=lh / lh0 * 100, center=[x0 + lw / 2, BRAND_Y * S], name="로고")
        shadow(lg, 45)
    tb = app.text(x0 + lw + gap, BRAND_Y * S + BRAND_SIZE * S * 0.36, a.brand, BRAND_SIZE * S, "#FFFFFF", font="Noto Sans KR", weight=800, name="공방 이름")
    shadow(tb, 45)
    t1 = app.text(W / 2, L1_Y * S, a.line1, L1_SIZE * S, "#FFFFFF", font="Noto Sans KR", weight=900, align="center", name="학교 이름")
    shadow(t1)
    f2 = ImageFont.truetype(FONT, int(L2_SIZE * S)); _var(f2, 900)
    pw = max(1520 * S, ImageDraw.Draw(Image.new("L", (1, 1))).textlength(a.line2, font=f2) + 360 * S)
    pill = app.shape("roundedRect", [W / 2 - pw / 2, PILL[0] * S, pw, (PILL[1] - PILL[0]) * S], fill=BROWN, radius=(PILL[1] - PILL[0]) / 2 * S, name="알약")
    shadow(pill, 40)
    app.text(W / 2, L2_Y * S, a.line2, L2_SIZE * S, "#FFFFFF", font="Noto Sans KR", weight=900, align="center", name="목공 수업")
    app.save(out); app.save(os.path.splitext(out)[0] + ".psd")
    print("saved (PhotoCraft)", out, "+ .psd", (W, W))
    return True


FONT = r"C:\Windows\Fonts\NotoSansKR-VF.ttf" if os.name == "nt" else "/System/Library/Fonts/AppleSDGothicNeo.ttc"


def _var(f, w):
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f


def font(size, w=900):
    return _var(ImageFont.truetype(FONT, size), w)


def by_pil():
    w0, h0, W = square_size(); S = W / 3024
    im = ImageOps.exif_transpose(Image.open(a.src)).convert("RGB")
    im = im.crop((0, a.y, W, a.y + W)) if h0 > w0 else im.crop(((w0 - W) // 2, 0, (w0 - W) // 2 + W, W))
    im = im.convert("RGBA")
    g = Image.new("L", (1, W), 0)
    for y in range(W):
        t = y / W
        al = SHADE[-1][1]
        for (p0, o0), (p1, o1) in zip(SHADE, SHADE[1:]):
            if p0 <= t <= p1:
                al = o0 + (o1 - o0) * (t - p0) / (p1 - p0); break
        g.putpixel((0, y), int(255 * max(al, 0)))
    shade = Image.new("RGBA", (W, W), (14, 35, 64, 255)); shade.putalpha(g.resize((W, W)))
    im = Image.alpha_composite(im, shade)

    def with_shadow(draw_fn, alpha=140):
        sh = Image.new("RGBA", (W, W), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(sh), (0, 0, 0, alpha), 8 * S)
        return sh.filter(ImageFilter.GaussianBlur(26 * S))
    # 로고 줄
    fb = font(int(BRAND_SIZE * S), 800); tw = ImageDraw.Draw(im).textlength(a.brand, font=fb)
    logo = None
    if a.logo and os.path.exists(a.logo):
        logo = Image.open(a.logo).convert("RGBA"); lh = int(BRAND_H * S); logo = logo.resize((int(logo.width * lh / logo.height), lh), Image.LANCZOS)
    lw = logo.width if logo else 0; gap = int(40 * S) if logo else 0
    x0 = int(W / 2 - (lw + gap + tw) / 2)
    if logo:
        ls = Image.new("RGBA", (W, W), (0, 0, 0, 0)); sil = Image.new("RGBA", logo.size, (0, 0, 0, 120)); sil.putalpha(logo.getchannel("A").point(lambda v: v * 120 // 255))
        ls.alpha_composite(sil, (x0, int(BRAND_Y * S - logo.height / 2 + 8 * S))); im = Image.alpha_composite(im, ls.filter(ImageFilter.GaussianBlur(20 * S)))
        im.alpha_composite(logo, (x0, int(BRAND_Y * S - logo.height / 2)))
    bt = lambda d, col, off=0: d.text((x0 + lw + gap, BRAND_Y * S + off), a.brand, font=fb, fill=col, anchor="lm")
    im = Image.alpha_composite(im, with_shadow(bt, 110)); bt(ImageDraw.Draw(im), "white")
    f1 = font(int(L1_SIZE * S))
    t1 = lambda d, col, off=0: d.text((W / 2, L1_Y * S + off), a.line1, font=f1, fill=col, anchor="ms")
    im = Image.alpha_composite(im, with_shadow(t1, 150)); t1(ImageDraw.Draw(im), "white")
    f2 = font(int(L2_SIZE * S)); pw = max(1520 * S, ImageDraw.Draw(im).textlength(a.line2, font=f2) + 360 * S)
    box = [W / 2 - pw / 2, PILL[0] * S, W / 2 + pw / 2, PILL[1] * S]
    pl = lambda d, col, off=0: d.rounded_rectangle([box[0], box[1] + off, box[2], box[3] + off], radius=(PILL[1] - PILL[0]) / 2 * S, fill=col)
    im = Image.alpha_composite(im, with_shadow(pl, 110)); pl(ImageDraw.Draw(im), BROWN)
    ImageDraw.Draw(im).text((W / 2, L2_Y * S), a.line2, font=f2, fill="white", anchor="ms")
    im.convert("RGB").save(a.out); print("saved (PIL)", a.out, im.size)


w1 = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(a.line1, font=font(int(L1_SIZE * square_size()[2] / 3024)))
print("학교 이름 폭", int(w1), "/", square_size()[2], "→ 줄이기" if w1 > square_size()[2] * 0.85 else "OK")
if a.pil or not (a.out.lower().endswith(".png") and by_photocraft()):
    by_pil()
