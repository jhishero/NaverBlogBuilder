"""UserPromptSubmit 훅: 예약 발행 글이 올라갔는지 Claude 가 먼저 확인하게 한다
(2026-12-11 작성자 「예약 발행 해서 올라갔어. 앞으로는 니가 확인해줘」).

플래너(docs/30.output/플래너/{페르소나}/YYYY-Www.md, 이번 주·지난 주)의 글 파이프라인에서
단계가 「예약」이고 날짜(MM-DD)가 오늘이거나 지난 글을 찾는다.
있으면 Claude 에게 알린다 → Claude 가 `naver.py latest <블로그 ID>` 로 올라갔는지 보고,
올라갔으면 `planner.py post … 발행 --day` + 그날 「○요일 글 1편」 ✓ + 글 md 의 published 를 적는다.
같은 알림은 1시간에 한 번만 (상태: docs/20.working/22.state/.post_due_hook.json). Windows·Mac 공통(파이썬만).
"""
import datetime as dt, json, os, re, sys

root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
plan_dir = os.path.join(root, "docs", "30.output", "플래너")
st_path = os.path.join(root, "docs", "20.working", "22.state", ".post_due_hook.json")
now = dt.datetime.now(); today = now.date()
ROW = re.compile(r"^\|\s*예약\s*\|\s*(.+?)\s*\|\s*(\d{2})-(\d{2})\s*\|", re.M)

def week_file(d):
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}.md"

due = []
try:
    personas = [p for p in os.listdir(plan_dir) if os.path.isdir(os.path.join(plan_dir, p))]
except Exception:
    sys.exit(0)
for p in personas:
    seen = set()
    for d in (today, today - dt.timedelta(days=7)):
        f = os.path.join(plan_dir, p, week_file(d))
        if not os.path.exists(f):
            continue
        for name, mm, dd in ROW.findall(open(f, encoding="utf-8").read()):
            try:
                day = dt.date(today.year, int(mm), int(dd))
            except ValueError:
                continue
            if day > today + dt.timedelta(days=180):      # 12월에 본 1월 날짜 = 작년
                day = day.replace(year=today.year - 1)
            if day <= today and name not in seen:
                seen.add(name); due.append((p, name, f"{mm}-{dd}"))
if not due:
    sys.exit(0)

try:
    st = json.load(open(st_path, encoding="utf-8"))
except Exception:
    st = {}
key = "|".join(f"{p}/{n}" for p, n, _ in due)
last = st.get("last", {}).get(key)
if last and (now - dt.datetime.fromisoformat(last)).total_seconds() < 3600:
    sys.exit(0)
st.setdefault("last", {})[key] = now.isoformat(timespec="seconds")
os.makedirs(os.path.dirname(st_path), exist_ok=True)
json.dump(st, open(st_path, "w", encoding="utf-8"), ensure_ascii=False)

def blog_id(p):
    try:
        return json.load(open(os.path.join(root, "config", "personas", f"{p}.json"), encoding="utf-8")).get("blog_id") or "?"
    except Exception:
        return "?"

items = " · ".join(f"[{p}] 「{n}」 {d} (블로그 {blog_id(p)})" for p, n, d in due)
msg = (f"[예약 글 확인] 발행일이 된 예약 글: {items}. 답하는 김에 먼저 "
       "`py -3 -X utf8 .claude/skills/naver-browser/scripts/naver.py latest <블로그 ID>`(Mac `python3`)로 올라갔는지 본다. "
       "올라갔으면 묻지 않고 `planner.py post \"<글>\" 발행 --day MM-DD --p <페르소나>` · 그날 「○요일 글 1편」 `set … ✓` · "
       "글 md frontmatter 에 published(주소)·published_title(작성자가 제목을 바꿨으면 그 제목)를 적고 한 줄로 알린다. "
       "아직 안 올라갔으면(예약 시각 전) 한 줄로만 알리고 넘어간다.")
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": msg}}, ensure_ascii=False))
