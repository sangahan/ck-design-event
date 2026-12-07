"""Build <OUTDIR>/<STAMP>_작업브리핑.xlsx from writes_log.json + plan.json."""
import sys, json, re, os
from collections import OrderedDict, defaultdict
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
sys.stdout.reconfigure(encoding="utf-8")
EV = "C:/Users/USER/AppData/Local/Temp/claude/s/111770776595/scratchpad/ev/"
OUT, STAMP = sys.argv[1], sys.argv[2]
LOG = json.load(open(EV + "writes_log.json", encoding="utf-8"))
P = json.load(open(EV + "plan.json", encoding="utf-8"))
TOKRE = re.compile(r"\[[^\[\]]+\]")
ORDER = ["(a)", "(b)", "(c)", "(d)", "(e)", "(f)", "(g)", "(h)", "(i)", "(j)", "(k)", "(l)", "(m)", "(n)", "공용"]
okey = lambda lab: next((i for i, k in enumerate(ORDER) if lab.startswith(k)), 99)

HEAD = PatternFill("solid", fgColor="FF404040"); HFONT = Font(bold=True, color="FFFFFFFF")
SEC = Font(bold=True, size=13); YEL = PatternFill("solid", fgColor="FFFFFF00"); PINK = PatternFill("solid", fgColor="FFFFC0CB")
thin = Side(style="thin", color="FFBFBFBF"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")

def table(ws, r, headers, rows, fills=None):
    for j, h in enumerate(headers, 1):
        c = ws.cell(r, j, h); c.fill = HEAD; c.font = HFONT; c.border = BOX; c.alignment = WRAP
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(r + i, j, v); c.border = BOX; c.alignment = WRAP
            if fills and fills[i - 1]:
                c.fill = fills[i - 1]
    return r + len(rows) + 2

def widths(ws, ws_w):
    for j, w in enumerate(ws_w, 1):
        ws.column_dimensions[get_column_letter(j)].width = w

def ranges(nums):
    nums = sorted(nums); out = []; s = p = nums[0]
    for n in nums[1:]:
        if n == p + 1:
            p = n; continue
        out.append((s, p)); s = p = n
    out.append((s, p))
    return ", ".join(f"{a}" if a == b else f"{a}~{b}" for a, b in out)

wb = Workbook()
# ---------------- sheet 1: 작업내역 ----------------
ws = wb.active; ws.title = "작업내역"
ws.cell(1, 1, f"Neon(N1) 이벤트 가데이터 작업내역 ({STAMP})").font = Font(bold=True, size=14)
ws.cell(2, 1, f"작업 파일 위치: protobuf/{os.path.basename(OUT)}/  ·  원본 protobuf/*.xlsx 는 수정하지 않음  ·  노란색 = 작업한 시트탭/행, 분홍+굵게 = 임시 ID")
groups = OrderedDict()
for f, lg in LOG.items():
    for e in lg["append"]:
        groups.setdefault((e["label"], f, e["sheet"]), []).append(e)
rows, fills = [], []
for (lab, f, sh), es in sorted(groups.items(), key=lambda kv: (okey(kv[0][0]), kv[0][1], kv[0][2])):
    npink = sum(len(e["pink"]) for e in es)
    rows.append([lab, f"{f}_clude.xlsx", sh, ranges([e["row"] for e in es]), len(es),
                 es[0]["id"] if len(es) == 1 else f'{es[0]["id"]} ~ {es[-1]["id"]}', f"임시 ID 셀 {npink}개" if npink else ""])
    fills.append(None)
ws.cell(4, 1, "1. 추가한 행").font = SEC
r = table(ws, 5, ["이벤트", "파일", "시트", "추가 행 (엑셀 행 번호)", "행 수", "ID (첫 행 ~ 끝 행)", "비고"], rows, fills)
ws.cell(r, 1, f"합계: 새 행 {sum(len(v) for v in groups.values())}개 / 시트 {len(groups)}개 / 파일 {len(LOG)}개").font = Font(bold=True)
r += 2
ws.cell(r, 1, "2. 기존 행 수정 (매년 갱신하는 공용 행 · 셀만 노란색)").font = SEC
mrows = []
for f, lg in LOG.items():
    for m in lg["modify"]:
        mrows.append([f"{f}_clude.xlsx", m["sheet"], m["row"], ", ".join(f"{k}={v}" for k, v in m["match"].items()), m["col"], m["old"], m["new"]])
table(ws, r + 1, ["파일", "시트", "행", "대상 행", "컬럼", "이전 값", "새 값"], mrows)
widths(ws, [26, 30, 28, 26, 8, 60, 22])

# ---------------- sheet 2: 임시ID_주의사항 ----------------
ws2 = wb.create_sheet("임시ID_주의사항")
ws2.cell(1, 1, "임시 ID · 교체 필요 · 주의사항").font = Font(bold=True, size=14)
ws2.cell(2, 1, "분홍색 셀 = 기존 ID/값을 임시로 넣은 곳. 실보상이 준비되면 아래 '교체 내용'으로 바꿔야 함.")
summ = OrderedDict(); cells = []
for f, lg in LOG.items():
    for e in lg["append"]:
        for c, (val, why) in e["pink"].items():
            summ.setdefault(why, {"labels": set(), "n": 0, "where": set()})
            s = summ[why]; s["labels"].add(e["label"]); s["n"] += 1; s["where"].add(f"{f}.{e['sheet']}.{c}")
            cells.append([e["label"], f"{f}_clude.xlsx", e["sheet"], e["row"], c, val, why])
srows = []
for i, (why, s) in enumerate(sorted(summ.items(), key=lambda kv: okey(sorted(kv[1]["labels"])[0])), 1):
    tmp, _, tgt = why.partition(" → ")
    srows.append([i, tmp, tgt or why, ", ".join(sorted(s["labels"], key=okey)), s["n"], ", ".join(sorted(s["where"]))])
ws2.cell(4, 1, "1. 임시 ID 요약").font = SEC
r = table(ws2, 5, ["#", "임시로 넣은 값", "교체 내용 (실보상)", "이벤트", "셀 수", "위치 (파일.시트.컬럼)"], srows, [PINK] * len(srows))

ws2.cell(r, 1, "2. 주의사항").font = SEC
NOTES = [
    ("적용 방법", "원본(protobuf/*.xlsx)은 그대로다. _clude 파일의 노란 행을 원본 같은 시트 끝에 붙여 넣고, Excel 표(ListObject)가 있으면 표 범위를 새 행까지 늘린다. 적용 후 `bash scripts/preview-text.sh`로 덤프를 다시 만든다."),
    ("작업 폴더 Git", "작업 폴더는 로컬 .git/info/exclude에 등록해서 git status에 나타나지 않는다. 이 폴더는 커밋하지 않는다."),
    ("검증 결과", "원본 대신 _clude 14개를 넣은 임시 사본에서 `excel2ools validate --build neon1` 결과, 오류는 1건뿐이다: BeascuitAttribute A8 SixthAnniversary(Enum 미등록, 예상된 오류). 이 행만 빼고 다시 돌리면 valid. 덤프로 변환해 계획과 비교하면 1:1로 일치한다. 예외는 ItemOrder(시트 수식이 타입별 순번을 자동으로 매김)."),
    ("수식 유지", "표의 열에 수식이 있는 칸(SplitBinaryName = [@Id], #제목·#시작일 VLOOKUP, 확률 계산 열 등)은 값을 쓰지 않고 원본 행의 수식을 그대로 복사했다. 수식 셀 2,267개를 재계산한 결과, 덤프에 나가는 열은 모두 계획값과 일치한다. ItemOrder는 수식이 새 순번을 매긴다."),
    ("SixthAnniversary (j)", "BeascuitData BeascuitAttribute 8행에 AcquirementType=SixthAnniversary 행을 새로 추가했다(5주년 때 4주년 행을 두고 새 행을 추가한 선례). 5주년 행은 수정하지 않았다. 담당자가 EnumData EnumList에 BeascuitAcquirementType SixthAnniversary(EnumValue 5, DisplayName '6주년 스페셜 비스킷')를 추가하기 전에는 validate가 실패하므로, Enum 추가 후에 이 행을 원본에 넣는다. 6주년 전설 비스킷 8종(Beascuit 시트, AcquirementType=SixthAnniversary)과 선택상자는 아직 없다 → 선택상자는 5주년 것을 임시로 넣었다(분홍)."),
    ("ID 충돌 재확인", "원본에 적용하기 전에 다른 작업으로 같은 번호가 생겼는지 확인한다. 대상: 상점 [ShopSlotItem_6956~6982], 각 시트 Key(이벤트 ID, 아이템 ID 등)."),
    ("확정 사항", "6주년 기간 ##neon1_start_after_30m## ~ ##otl1_end##(2027-02-24 08:59:59). 열기구는 진행하지 않음 → 열기구 NPC·대사·상점 13번 슬롯·아이템·TimeSpentEvent·확률표를 만들지 않음. 홀 EventType = CustomEvent(4주년 선례)."),
    ("기존 행 수정 3건", "광고 [광고_3주년_룰렛돌리기토큰], 납품권 예약 ID(EventDeliveryTicket), 대장간 해금 [컨텐츠_이벤트_비스킷대장간]. 매년 갱신하는 공용 행이라 5주년 값을 덮어쓴다. 적용 시점을 확인한다. 상세는 '작업내역' 2번 표."),
    ("패스 (l)(m)", "무한생존 미니패스 구조(단계 40)와 슈가파우더 패스의 범용 미션 17개로 만들었다. 단계 보상 전체, 유료 1단계 임시 패시브(보상핫타임), 상품 ID는 패키지 담당 확정 후 교체한다. 새싹 패스 = HideCondition NewUser(신규 유저 기간 판별 포함), 웰컴백 패스 = Trigger Logout_Day_Count_UserState 45 + HideCondition ReturnUser(복귀유저가이드 선례). 확인 사항: 패스 기간은 전체 공통(neon1~otl1_end)이라 늦게 가입한 유저는 남은 기간이 짧다. 신규 기간이 패스 도중 끝나 숨겨질 때 유료 구매자의 미수령 보상이 메일(EventPassFree/PaidRewardMailId)로 지급되는지 개발 확인."),
    ("(h) 타이틀 퍼즐", "2026 타이틀 컷씬, 컷씬 해금 아이템, 액자 문구가 없어서 5주년 것을 그대로 넣었다. 기록의탑(StoryRecordGroup/StoryRecord)과 CutsceneData는 만들지 않았다(시나리오 담당)."),
    ("(i) 선물상자 쌓기", "스탬프 10개 = 5층(스탬프 2개마다 1층). 기획서 안에 3층/스탬프 6개 표기가 섞여 있어서 5층 기준으로 만들었다. [이벤트_6주년_선물상자쌓기] = 스탬프 미션 _01~_10 + 전체 달성 _11(ClearCount_EventMission 10, IsKeyReward=1, DoNotCountForClearRequirement=1, 데코 1개, 임시 [데코_2주년케이크들개탑]). 층 자체에는 보상 행이 없다. 층수(달성 스탬프 ÷ 2)와 홀 중앙 선물상자 단계(받침/1~5층/토퍼)는 데이터 없이 진행도로 표시하는지 개발 확인."),
    ("(b) 홀 일일 출석 주화", "2026-12-07 확정: 층수에 따라 일일 주화가 늘어나는 스펙은 없앴다. 3·4주년 방식으로 [이벤트_6주년_페스티벌_홀] CustomEvent 1행([이벤트_6주년_페스티벌_홀_01]: Attendance 1, isDailyMission=1, DoNotAutoClearDailyMission=1, [6주년_이벤트코인] 100개, 홀 숏컷)만 넣었다. 수량 100은 3·4주년과 같다. 기획서의 층별 주화 문구(10+층×10, 최대 60)는 수정이 필요하다."),
    ("문구 반영", "이벤트 문구 시트(마일스톤 탭 'Neon빌드 (6주년)', 'Neon빌드 (루틴)')에서 스토리 파트 검토 문구가 있으면 그것을, 없으면 기획 초안 문구를 넣었다(이번에는 모두 기획 초안). 상세와 반영하지 못한 문구는 '문구 반영' 시트. 자리표시(000 코인, 수식어, 00000)가 남은 칸은 분홍. 홀 NPC 화자 변경(석류마을 쿠키→블루베리맛 쿠키, 두리안 스태프→분홍 곰젤리, 청사과 캔디애플→스킨ver 타임쉐도우)은 대사만 바꿨고 NPC ID는 그대로다."),
    ("(n) 하우징", "하우징 RequirementType은 담당자가 만든다. 그전까지 쿠키톡 가이드 미션 조건을 임시로 넣었다(분홍). 기간은 레퍼런스대로 ##kingdom_end##."),
    ("신규 리소스 키", "neon_6th_main_map, neon_6th_main_map_button_icon_01~07, neon_6th_coin_dailymission_icon_01~10, neon_6th_puzzle_thumbnail_1~13, neon_6th_anniversary_event, neon_6th_remind, neon_daily_attendance_01, neon_collect_item_01, neon_6th_anniversary_cake, neon_housing_guide, beginner_mini_pass, return_mini_pass, neon_mini_pass_level_icon_point → 아트 리소스가 준비됐는지 확인한다."),
    ("확인 권장", "(j) 대장간 보상 [아바타_렌즈_색상_43](5주년 그대로) · (g) 픽업 쿠키 구성과 천장 150회(기획서 100회?) · (c) 신규 획득처(쿠토체스·보스러시)는 미반영, 5주년 10종 유지 · 홀 NPC에 선물상자 이벤트 연결 · 빌드 네비게이터(Navigator) 미연결 · 상점 시작일 2027-01-11(neon1 직전 월요일)."),
]
r = table(ws2, r + 1, ["항목", "내용"], [[a, b] for a, b in NOTES])
# reused previous-season resource keys that are not pink (sound/icon/prefab keys): list them so they are not forgotten
reuse = OrderedDict()
for o in P["append"]:
    for c, v in o["new_row"].items():
        if v and v == o["src_row"].get(c) and c not in o["pink"] and not TOKRE.search(v) and re.search(r"5th|_apt_|^apt_|5주년", v):
            reuse.setdefault((v, c), set()).add(f'{o["file"]}.{o["sheet"]}')
ws2.cell(r, 1, "3. 재사용한 이전 시즌 리소스 키 (분홍 표시 안 함 · 6주년 리소스 준비 시 교체)").font = SEC
r = table(ws2, r + 1, ["리소스 키", "컬럼", "위치 (파일.시트)", "행 수"],
          [[v, c, ", ".join(sorted(w)), sum(1 for o in P["append"] if o["new_row"].get(c) == v)] for (v, c), w in reuse.items()])
ws2.cell(r, 1, "4. 임시 ID 셀 위치 (전체)").font = SEC
table(ws2, r + 1, ["이벤트", "파일", "시트", "행", "컬럼", "현재 값", "교체 내용"], sorted(cells, key=lambda x: (okey(x[0]), x[1], x[2], x[3])), None)
widths(ws2, [16, 40, 46, 22, 30, 60, 50])
ws2.column_dimensions["B"].width = 40
# ---------------- sheet 3: 문구 반영 ----------------
if P.get("texts"):
    ws3 = wb.create_sheet("문구 반영")
    ws3.cell(1, 1, "이벤트 문구 반영 내역").font = Font(bold=True, size=14)
    ws3.cell(2, 1, "출처: [이벤트] 킹덤 이벤트문구 검토 및 관리 시트 (https://docs.google.com/spreadsheets/d/1UXglVu9NZqQed0x5_G74BjfM4Sw5uSQQATlkNRFoGH8). "
                   "규칙: '스토리 파트 검토 문구'가 있으면 그것, 없으면 '기획 초안 문구'. 이번에는 스토리 검토 칸이 모두 비어 있어 기획 초안을 사용했다. 스토리 검토가 채워지면 다시 반영한다.")
    rowsT, fillsT = [], []
    for t in sorted(P["texts"], key=lambda t: okey(t["label"])):
        rowsT.append([t["label"], t["where"], t["src"], f'{t["file"]}_clude.xlsx', t["sheet"], t["key"], t["col"], t["old"], t["new"], "변경" if t["changed"] else "동일", t["note"]])
        fillsT.append(PINK if re.search(r"000|수식어|설명설명|청사과", t["new"]) else (YEL if t["changed"] else None))
    ws3.cell(4, 1, "1. 반영한 문구 (노랑 = 바뀐 칸, 분홍 = 자리표시 문구라 교체 필요)").font = SEC
    r3 = table(ws3, 5, ["이벤트", "시트 위치", "기준", "파일", "시트", "대상 행", "컬럼", "이전 값", "반영 값", "결과", "메모"], rowsT, fillsT)
    ws3.cell(r3, 1, "2. 반영하지 못한 문구").font = SEC
    table(ws3, r3 + 1, ["시트 위치", "구분", "문구", "사유 / 할 일"], [list(x) for x in P.get("texts_unapplied", [])])
    widths(ws3, [22, 26, 10, 22, 22, 30, 20, 40, 40, 8, 50])

path = os.path.join(OUT, f"{STAMP}_작업브리핑.xlsx")
wb.save(path)
print(path, "summary", len(srows), "cells", len(cells), "groups", len(groups))
