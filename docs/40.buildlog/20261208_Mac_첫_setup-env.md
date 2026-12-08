---
title: Mac 에서 처음 /setup-env — 한글 폴더 이름 하나가 조용한 브라우저를 막고 있었다
date: 2026-12-08
base: 51cefe6
tags: [setup-env, vscode-quiet-browser, mac, git]
posted: ""
---

# Mac 에서 처음 /setup-env — 한글 폴더 이름 하나가 조용한 브라우저를 막고 있었다

## 작성자 원본
수고했어

## 무엇을 바꿨나
- Mac 에서 `/setup-env` 를 처음으로 끝까지 돌렸다. 설치 22개 항목 FAILED 0 (VS Code·Python 3.12·패키지·Playwright·확장 6개·플러그인 humanize-korean 등).
- `qb.py`(조용한 브라우저 연결): 등록 파일의 폴더와 프로젝트 폴더를 비교할 때 **NFC 로 맞춰서** 비교하게 고쳤다 (`_same()` 추가).
- `Mac에서 쓸 때.md` 「확인 기록」에 첫 Mac 결과 3줄을 더했다 (setup-env 전체 · API 키 확인 · 조용한 브라우저).
- 손으로 할 일(MANUAL)까지 끝냄: 손쉬운 사용 권한, Reload Window, 네이버·제미나이·ChatGPT 로그인, VS Code 로 GitHub 로그인 후 push.

## 왜 바꿨나
넘겨받는 사람이 Mac 일 수 있어서, setup-env 「한 번으로 끝」이 Mac 에서도 맞는지 실제로 확인해야 했다. 설치 표는 전부 OK 였는데, 정작 조용한 브라우저가 `NOT_RUNNING` 으로 응답하지 않았다. 네이버·제미나이 로그인도 이 브라우저로 하기 때문에 여기서 막히면 세팅이 끝난 게 아니었다.

## 막혔던 점과 해결
- **문제**: API 키 확인(`keys.py check`)이 0/4 — 「requests 미설치」.
  **해결**: 패키지는 깔려 있었다. 시스템 `python3` 로 돌려서 그랬고, setup-env 가 만든 가상환경(`~/.venvs/naverblog/bin/python`, 또는 `py -3`)으로 돌리니 4/4.
- **문제**: 확장 설치·Reload Window 를 해도 조용한 브라우저가 `NOT_RUNNING`.
  **해결**: 확장은 떠 있었고 직접 부르면 응답했다. 원인은 경로 비교 — Mac 이 「내 드라이브」를 자모가 나뉜 NFD 로 넘겨 주고, 스크립트는 NFC 로 들고 있어서 같은 폴더를 「다른 폴더」로 보고 건너뛰었다. 두 쪽을 NFC 로 맞춰 비교하게 고쳤다.
- **문제**: Reload Window 를 Claude 가 실행하면 VS Code 안에서 돌고 있는 지금 대화가 끊긴다.
  **해결**: 명령 창에 `Developer: Reload Window` 까지만 넣어 두고 Enter 는 사용자가 눌렀다. 한글 입력기 때문에 글자를 직접 치지 않고 클립보드로 붙여 넣었다.
- **문제**: 두 파일 커밋이 몇 분씩 걸렸다.
  **해결**: 멈춘 게 아니었다. `sample` 로 보니 git 이 `.git` 안 기록 파일을 하나씩 읽는 중이었고, 구글 드라이브 「온라인 전용」 파일이라 읽을 때마다 내려받고 있었다. 기다리니 끝남.
- **문제**: 로그인 직후 브라우저 탭 연결이 끊김 (`Connection is closed`).
  **해결**: 로그인하면서 페이지가 바뀌어 탭 연결이 사라진 것. 탭을 닫고 다시 열면 로그인된 화면으로 붙는다.
- **문제**: `git push` 가 「Username 을 읽을 수 없음」. GitHub 로그인 도구(`gh`)를 받아 깔려 했으나 자동 승인이 외부 프로그램 설치를 막았다.
  **해결**: VS Code 소스 제어의 동기화(↑1)로 push. VS Code 가 GitHub 로그인을 맡아 처리했고, 한 번 하면 기억한다.

## 배운 것
- Mac 에서 한글 경로를 문자열로 비교하는 곳은 **반드시 NFC 로 맞춰서** 비교한다. 화면에는 똑같이 보여서 눈으로는 못 찾는다.
- Mac 에서 스크립트는 시스템 `python3` 가 아니라 `py -3`(= 프로젝트 가상환경)로 돌린다.
- 프로젝트가 구글 드라이브에 있으면 git 이 느릴 수 있다. 오래 걸리면 `ps`·`sample` 로 멈췄는지 일하는 중인지부터 본다.
- 결과 표가 전부 OK 여도 실제로 한 번 불러 봐야 한다 (ping·키 호출·로그인 화면 확인).

## 글감
> 이 작업에서 나올 수 있는 블로그 글. 한 줄에 하나: 읽는 사람의 질문 | 장면(막힌 것→푼 것) | 증거(사진·숫자). 대화에 실제로 있었던 것만.
- Mac 에서 같은 폴더인데 왜 다른 폴더라고 하지? | 조용한 브라우저 NOT_RUNNING → 「내 드라이브」 NFD/NFC 차이 발견 → 맞춰 비교 | `equal False / NFC equal True` 한 줄
- 패키지를 깔았는데 왜 미설치라고 나오지? | keys.py 0/4 → 가상환경 파이썬으로 4/4 | 0/4 → 4/4 표
- 설치 프로그램 한 번으로 새 컴퓨터 세팅이 될까 (Mac 편) | 22개 항목 FAILED 0, 그래도 손으로 남은 것(손쉬운 사용·로그인·push) | RESULT 표
- git commit 이 안 끝나요 — 멈춘 걸까? | 구글 드라이브 온라인 전용 파일을 git 이 하나씩 내려받던 것 | sample 로 본 `loose_object_info` → `mmap`

## 다음 할 일
- [ ] `/make-public` 으로 공개판에 qb.py 고친 것 내보내기 (Mac 받는 사람도 같은 문제를 겪으므로)
- [ ] setup-env 결과 보고의 `keys.py check` 를 Mac 에서는 가상환경 파이썬으로 돌리게 하기 (SKILL.md 에 `py -3` 로 적혀 있으나 시스템 python3 로 돌리기 쉬움)
- [ ] Mac 에서 `/write`·`/naver-browser` 를 실제로 써 보고 확인 기록에 더하기

## 변경 파일
- `.claude/skills/vscode-quiet-browser/scripts/qb.py` (+7 −1)
- `docs/90.reference/98.setup/Mac에서 쓸 때.md` (+3 −1)
- 그 밖은 PC 쪽만 바뀜 (설치·확장·로그인), 프로젝트 파일 아님
