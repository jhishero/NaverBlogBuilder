---
name: reels-make
description: 인스타 릴스(세로 1080×1920 mp4)를 Remotion 으로 만든다. 작업 사진·영상에서 장면을 골라 장면표(json)를 짜고, 쓸 구간만 잘라 자막·확대·끝 안내를 넣어 렌더. 음악은 인스타 앱에서. '/reels-make', '릴스 만들어', '릴스로 만들자', '리모션으로' 요청 시 사용. (참고 릴스 모으기는 /reels-ref)
model: opus
allowed-tools:
  - Bash
  - Read
  - Write
---

# /reels-make — 릴스 만들기 (Remotion)

2026-12-08 작성자 「리모션으로 하자」 (캡컷도 쓰지만, 이것은 Claude 가 끝까지 만드는 길).

## 저장 위치 (필수 준수)
- 결과: `docs/30.output/35.reels/{YYYYMMDD}_{주제}/{YYYYMMDD}_{주제}.mp4` + `장면표.json` + 미리보기 png (git 제외)
- Remotion 원본: `.claude/skills/reels-make/remotion/` (git) · 설치·렌더 작업 폴더: `~/.cache/naverblog-reels` (구글 드라이브 밖 — node_modules 수만 개를 동기화하지 않게)
- 받은 사진·영상 원본은 읽기만 한다.

## 준비 (처음 한 번)
- `/setup-env` 한 번이면 된다(7-4단계): Node.js LTS(Mac `~/.local/node` · Windows winget) + Remotion(`~/.cache/naverblog-reels`).
- 손으로 다시: `py -3 .claude/skills/reels-make/scripts/build.py --setup` → Remotion 설치. 영상 자르기·장면 뽑기는 Remotion 안 ffmpeg(`npx remotion ffmpeg`) 를 쓴다(따로 설치 없음).

## 흐름
1. **페르소나 먼저 끝까지 읽는다** (avoid·말투 — 「제가」 금지, 금지어 `config/ai_words.json` 「자리 잡」 등).
2. 재료 보기: 사진은 모아 보기 한 장, 영상은 `npx remotion ffprobe` 로 길이 → 영상마다 4장면 뽑아 모아 보기 → 쓸 구간(초) 고르기. 긴 영상(수 분)은 중간 장면을 본다.
3. 장면표(json) — 7~9컷, 컷당 2.4~3.2초, 합 20~30초:
   - 1컷 = 결과물 + 궁금하게 만드는 한 줄(위쪽 `pos: top`, 크게) · 중간 = 과정(각 컷 한 줄 자막, 아래쪽) · 끝 = 공방 이름 가운데 + `sub` 로 하는 일
   - 자막은 사진·작성자 말에 있는 사실만. 줄당 10자 안팎, 두 줄까지(`\n`).
4. `build.py 장면표.json --still 1.5` 로 첫 장면 한 장 확인 → `build.py 장면표.json` 렌더.
5. 결과 영상에서 컷마다 한 장씩 뽑아 겹침·잘림·금지어를 확인한 뒤 `code -r <mp4>` 로 작업창에 열고 보고.

## 장면표 칸
`name` · `brand.accent`(자막 밑줄 색, 노하우드 #0011ff) · `scenes[]`: `src`(절대경로) · `from`(영상 시작 초) · `dur`(초) · `speed`(영상 빠르기, 기본 1) · `text` · `pos`(top/center/bottom) · `size`(글자 px, 기본 76) · `sub`(작은 글)

## 화면 규칙
- 릴스 UI 에 가리는 곳 피함: 위 ~10%, 아래 ~20%, 오른쪽 단추 줄 → 자막 좌우 여백 70/130px, 위치 260·820·1240px
- 글꼴 Noto Sans KR 900, 흰 글자 + 반투명 검정 판 + 밑줄 accent
- 사진은 천천히 확대(1.0→1.08), 컷 시작 0.2초 페이드
- 소리는 뺀다 (영상 원래 소리·음악 없음). 음악은 인스타그램 앱에서 고른다(저작권).

## 하지 않는 것
- 인스타그램 업로드 (작성자가 앱에서)
- 사람 얼굴이 나오는 장면은 쓰기 전에 작성자에게 묻는다
