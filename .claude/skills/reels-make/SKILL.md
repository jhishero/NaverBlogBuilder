---
name: reels-make
description: 인스타 릴스(세로 1080×1920 mp4)와 스토리(세로 그림 png)를 Remotion 으로 만든다. 페르소나 instagram 칸(작성자 계정에서 잰 자막·스토리 모양)을 따른다. 작업 사진·영상에서 장면을 골라 장면표(json)를 짜고, 쓸 구간만 잘라 자막·확대·끝 안내를 넣어 렌더. 음악은 인스타 앱에서. 캡컷 PC 프로젝트 목록에 작업을 넣어 주기도 한다(capcut.py). '/reels-make', '릴스 만들어', '릴스로 만들자', '스토리 만들어', '리모션으로', '캡컷으로 만들자', '캡컷 작업' 요청 시 사용. (참고 릴스 모으기는 /reels-ref)
model: opus
allowed-tools:
  - Bash
  - Read
  - Write
---

# /reels-make — 릴스·스토리 만들기 (Remotion)

2026-12-08 작성자 「리모션으로 하자」 (캡컷도 쓰지만, 이것은 Claude 가 끝까지 만드는 길).

## 저장 위치 (필수 준수)
- 결과: `docs/30.output/35.reels/{YYYYMMDD}_{주제}/{YYYYMMDD}_{주제}.mp4` + `장면표.json` + 미리보기 png (git 제외)
- 캡컷: 같은 결과 폴더에 `캡컷장면표.json`·`대본.md` · 캡컷 작업은 캡컷 폴더(Windows `%LOCALAPPDATA%/CapCut/User Data/Projects/com.lveditor.draft/{draft}`)
- Remotion 원본: `.claude/skills/reels-make/remotion/` (git) · 설치·렌더 작업 폴더: `~/.cache/naverblog-reels` (구글 드라이브 밖 — node_modules 수만 개를 동기화하지 않게)
- 받은 사진·영상 원본은 읽기만 한다.

## 준비 (처음 한 번)
- `/setup-env` 한 번이면 된다(7-4단계): Node.js LTS(Mac `~/.local/node` · Windows winget) + Remotion(`~/.cache/naverblog-reels`).
- 글꼴(Noto Sans KR·나눔고딕·Poppins·고운바탕·나눔명조)은 npm `@fontsource` 로 설치 폴더에 깔린다 — 구글에서 받지 않는다 (2026-12-09 Windows 에서 구글 글꼴 조각 수백 개가 60초 제한에 걸려 렌더가 멈췄음). 마루부리는 `remotion/public/fonts`.
- 다른 PC 에서 짠 장면표도 그대로 쓴다: Mac 「…/다른 컴퓨터/<PC>/노하우드/…」 ↔ Windows 「D:/노하우드/…」 처럼 구글 드라이브 백업 폴더 경로를 알아서 찾는다 (`other_pc`, 2026-12-09).
- 손으로 다시: `py -3 .claude/skills/reels-make/scripts/build.py --setup` → Remotion 설치. 영상 자르기·장면 뽑기는 Remotion 안 ffmpeg(`npx remotion ffmpeg`) 를 쓴다(따로 설치 없음).

## 흐름
> **노하우드 기본 (2026-12-08 작성자 「앞으로 이런식으로 릴스를 만들자」)**: 장면표 → ink·gowun 자막(판 없는 검정 + 얇은 흰 테두리, 고운바탕 66px) → 1080 렌더 → **대본.md 를 열어 주고 작성자가 자막을 고친다** → `--script` 로 다시 렌더. 4K 는 시킬 때만. 자세한 것은 페르소나 `instagram.reels.workflow`.

1. **페르소나 먼저 끝까지 읽는다** (avoid·말투 — 「제가」 금지, 금지어 `config/ai_words.json` 「자리 잡」 등). **`instagram` 칸을 따른다** — 자막 모양·자리·훅 문장·끝 카드·스토리 글 모양을 작성자 계정에서 잰 것(2026-12-08 「다음에 스토리나 릴스 만들어 달라고 하면 비슷하게」 · 「릴스 글씨는 최근 올린 3개가 가장 중요해」). 참고 장면은 `docs/90.reference/99.private/인스타/`.
2. 재료 보기: 사진은 모아 보기 한 장, 영상은 `npx remotion ffprobe` 로 길이 → 영상마다 4장면 뽑아 모아 보기 → 쓸 구간(초) 고르기. 긴 영상(수 분)은 중간 장면을 본다.
3. 장면표(json) — 페르소나 `instagram.reels` 대로 (`caption_choice` 가 있으면 그것이 먼저 — 노하우드 = `brand: {caption: ink, font: gowun}`, 12-08 작성자가 고름). 노하우드 = `brand.caption: box`, 자막은 위 1/4(`upper`, 기본), 한 컷 한 문장 2~3줄, 첫 컷은 큰따옴표 훅, 1인칭 이야기, 자막 하나에 2~4초. 긴 영상 장면은 길게 써도 된다. 끝 = 끝 카드 장면 `{"dur": 3, "card": {"url": "<블로그 주소>"}}` (짧은 릴스는 빼도 됨)
   - 페르소나에 instagram 칸이 없으면: 7~9컷, 컷당 2.4~3.2초, 합 20~30초, `plate` 모양
   - 자막은 사진·작성자 말에 있는 사실만. 줄당 10자 안팎, 두 줄까지(`\n`).
4. 스토리는 `"kind": "story"` 장면표 — 장면마다 `스토리_NN.png` 한 장 (영상 아님). 노하우드 스토리 = 사진 꽉 채움 + 작은 흰 판 글(`size` 40~44) 2~3줄, 이모지 양쪽 하나씩 또는 끝에, 말 끝 생략(「~준비 완료」 「~가기전」).
4-1. **대본**: 결과 폴더에 `대본.md`(장면마다 「## N」 + `> 장면 설명·초` + 자막)를 만들어 `code -r` 로 열어 준다 — 작성자가 고친 뒤 「대본 고쳤어」면 `build.py 장면표.json --script 대본.md` (2026-12-08 「글씨 대본을 주면 내가 수정 할 수 있어?」)
5. `build.py 장면표.json --still 1.5` 로 첫 장면 한 장 확인 → `build.py 장면표.json` 렌더.
   - `--4k` = 2160×3840 (2026-12-08 작성자 「4k로 만들어줘」, 31초에 약 2분·160MB). 자막·사진은 또렷해지지만 영상은 원본 화질을 넘지 못한다 — **카카오톡으로 받은 영상(1080p·2.5Mbps)보다 휴대폰 원본 영상**이 있으면 그것을 쓴다. 자를 때 crf 12, 렌더 crf 14.
6. 결과 영상에서 컷마다 한 장씩 뽑아 겹침·잘림·금지어를 확인한 뒤 `code -r <mp4>` 로 작업창에 열고 보고.

## 장면표 칸
`name` · `kind`(`story` 면 그림) · `brand.caption`(box·ink·outline·plate) · `brand.accent`(plate 밑줄 색) · `scenes[]`: `src`(절대경로, 끝 카드는 없어도 됨) · `from`(영상 시작 초) · `dur`(초) · `speed`(영상 빠르기, 기본 1) · `text` · `pos`(upper·top·center·bottom) · `style`(장면만 다른 모양) · `font`(maruburi·gowun·myeongjo·noto — `brand.font` 또는 장면마다) · `size`(글자 px — box 50 · ink 66 · outline 54 · plate 76) · `fit`(`contain` = 스크린샷·문서, 위아래 검정, 글은 아래) · `sub`(작은 글) · `card`(끝 카드: `url` · `line`·`sub` 에서 `[ ]` 안은 금색)
- **샘플 4번 모양** (2026-12-14 작성자 「릴스 샘플 4번처럼」 — 「내 아이폰 화면 나만 보는 법」): `brand.caption: pop`(굵은 흰 글자 + 두꺼운 검정 테두리, `[ ]` 안은 노랑) + 장면 `pos: low`(화면 70% 높이) + `brand.title: {"text": "첫 줄\n[둘째 줄]", "scenes": 4, "size": 88}`(위에 고정 제목, 앞 N장면). 예: `35.reels/20261214_만안초진저맨_샘플4/장면표.json`

## 화면 규칙
- 릴스 UI 에 가리는 곳 피함: 위 ~10%, 아래 ~20%, 오른쪽 단추 줄 → 자막 좌우 여백 100/100px (가운데 — 2026-12-14 작성자 「중심이 아니라 약간 왼쪽」, 자막은 위쪽이라 오른쪽 단추 줄과 안 겹침), 위치 260·820·1240px
- 자막 모양: `box` = 흰 둥근 판 + 검정 Noto Sans KR 500 (인스타 글자 도구 배경 모양) · `outline` = 흰 나눔고딕 + 검정 테두리 (캡컷 기본 자막 모양) · `ink` = 검정 Noto Sans KR 700 + 흰 테두리, 판 없음 (2026-12-08 작성자 「뒷배경 없애고, 검은글씨에 흰테두리로」 — 우리숲시계 릴스) · `plate` = 반투명 검정 판 + 흰 900 + 밑줄 accent
- 끝 카드: 어두운 갈색 바탕 Poppins WELCOME TO / KNOW-HOWOOD + 「여기는 “노하우드” 입니다.」 (`src` 를 주면 그 사진 위에)
- 사진은 천천히 확대(1.0→1.08), 컷 시작 0.2초 페이드
- 소리는 뺀다 (영상 원래 소리·음악 없음). 음악은 인스타그램 앱에서 고른다(저작권).

## 얼굴 모자이크 (2026-12-09 작성자 「영상에도 얼굴이 나온거 넣어도 좋은데, 모자이크 할 수 있어?」 「단체사진 … 모자이크 약하게」)
- 얼굴 나오는 사진·영상은 모자이크한 사본을 만들어 장면표 `src` 로 쓴다 (원본은 읽기만):
  `py -3 .claude/skills/reels-make/scripts/mosaic.py <원본> <결과폴더>/소재/<이름> [--strength weak|mid|strong] [--from 초 --dur 초]`
  - 단체 사진 = `weak`(어렴풋이), 영상 기본 `mid`. 영상은 쓸 구간만(`--from/--dur`) 잘라 처리.
  - 얼굴 찾기 = OpenCV YuNet (`scripts/models/` 프로젝트 안). 영상은 기준 0.3 + 화면 폭 20% 넘는 것 버림 + 0.5초 동안 가린 자리 유지(마스크 얼굴 놓침 대비).
  - 끝나면 영상은 8장면을 뽑아 빠진 얼굴이 없는지 본다. 화면 끝에 반쯤 걸린 얼굴은 놓칠 수 있다.
- 작성자가 모자이크를 허락하면 얼굴 장면도 쓴다 (따로 묻지 않음).

## 캡컷으로 만들기 (2026-12-09 작성자 「캡컷도 할 수 있어?」 → 「캡컷으로 만들자」 → 「스킬에 넣어줘」)
Remotion 처럼 mp4 를 끝까지 만들지 않고, **캡컷 PC 프로젝트 목록에 작업을 넣어 준다** — 작성자가 열어 음악·효과를 더하고 내보낸다.
- 「캡컷으로」 「캡컷 작업으로」라고 하면 이 길. 그냥 「릴스」면 Remotion.
- 캡컷 작업 파일(`draft_content.json`)은 잠겨 있지 않은 JSON → **작성자가 캡컷에서 직접 만든 최근 작업을 틀로** 복사해 컷·자막·소재만 바꾼다. 렌즈 줌(사진에만)·글꼴·자막 자리가 작성자 방식 그대로 남는다.
- 명령: `py -3 .claude/skills/reels-make/scripts/capcut.py <결과폴더>/캡컷장면표.json` — 캡컷이 켜져 있으면 **알아서 끄고 → 넣고 → 다시 켠다** (편집 중이던 것은 캡컷이 스스로 저장). 목록 `--list` · 창 찍기 `--snap <png>`.
- 캡컷 장면표 칸: `name`(결과 폴더) · `draft`·`title`(캡컷 폴더·목록 이름, 같은 draft 로 다시 하면 덮어씀) · `template`(틀, 없으면 자막 있는 최근 작업) · `caption`(`ink` 기본 = 페르소나 caption_choice · `white` · `template`) · `scenes[]`: `src` · `from` · `dur` · `text`(비우면 자막 없음) · `fx`(사진 효과, false 로 끔) · `scale`(없으면 꽉 채움) · `card`(끝 카드 → build.py 4K 로 렌더해 넣음).
- **영상 위주** (작성자 「사진보다는 영상이 많으면 좋겠어」): 같은 장면에 영상이 있으면 영상을 쓰고, 영상이 없는 장면(오일·단체 사진 등)만 사진.
- **끝 장면** = 학부모연수 도마 릴스 마지막 장면(도마 사진 위 WELCOME TO KNOW-HOWOOD) — `{"src": <그 사진>, "dur": 3.5, "card": {"url": "https://blog.naver.com/jhishero"}}`. **완성 릴스에서 잘라 쓰지 않는다** (두 번 압축돼 흐려짐 → 작성자 「화질이 많이 안좋네?」). 이미 만든 것: `35.reels/20261209_청년도마/소재/끝카드_노하우드.mp4`.
- 얼굴은 위 「얼굴 모자이크」로 먼저 가린 파일을 `src` 로. 결과 폴더에 `대본.md`(컷 목록)·`root_meta_info_백업.json`.
- 확인: 캡컷 목록에 떴는지 `--snap` 으로 보고, 작성자에게 열어 달라고 한다(대신 누르면 마우스를 뺏음). 열린 뒤 다시 찍어 타임라인 컷·자막 개수를 본다. 캡컷 미리보기는 흐리게 보일 수 있음 — 내보낼 때 1080p 이상.
- Mac: 작업 폴더 `~/Movies/CapCut/User Data/Projects/com.lveditor.draft` (캡컷 판에 따라 다를 수 있음 — 처음 쓸 때 `--list` 로 확인). `--snap` 은 Windows 만.

## 하지 않는 것
- 인스타그램 업로드 (작성자가 앱에서)
- 사람 얼굴이 나오는 장면은 쓰기 전에 작성자에게 묻는다
