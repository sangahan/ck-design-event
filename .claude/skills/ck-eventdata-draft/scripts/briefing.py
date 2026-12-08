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
    ("이번 작업 기준", "보상 시트 'N빌드_(a)~(n)' 탭(https://docs.google.com/spreadsheets/d/1mLnvHZAqgZ0Dy1vTLsK-XTJ1V4iSbVjkBdArO6yO-u0)의 미션·보상·밸런스 값을 반영했다. 바탕은 5주년 행 복제 가데이터(20261207_1408)이고, 원본 데이터 기준은 develop HEAD fea627d9f(2026-12-08 14:30)다. 바뀐 셀 전체는 '시트 반영' 시트에 있다. 이전 폴더 20261207_1408_이벤트파일은 이 폴더로 대체된다."),
    ("적용 방법", "원본(protobuf/*.xlsx)은 그대로다. _clude 파일의 노란 행을 원본 같은 시트 끝에 붙여 넣고, Excel 표(ListObject)가 있으면 표 범위를 새 행까지 늘린다. 적용 후 `bash scripts/preview-text.sh`로 덤프를 다시 만든다."),
    ("작업 폴더 Git", "작업 폴더는 로컬 .git/info/exclude에 등록돼 있어 git status에 나타나지 않는다. 이 폴더는 커밋하지 않는다."),
    ("검증 결과", "원본 대신 _clude 14개를 넣은 임시 사본에서 `excel2ools validate --build neon1`를 돌렸다. 오류는 BeascuitAttribute A8 SixthAnniversary(Enum 미등록, 예상된 오류) 1건뿐이고, 이 행을 빼면 valid다. 덤프로 변환해 계획과 비교하면 1:1로 일치한다. 예외는 ItemOrder(시트 수식이 타입별 순번을 자동으로 매김)."),
    ("수식 유지", "수식이 있는 칸은 값을 쓰지 않고 원본 행의 수식을 그대로 복사했다. 수식 셀 2,247개를 재계산한 결과 덤프에 나가는 열은 모두 계획값과 같다. (h) 최종 미션 ID·Order는 수식이 행 순번으로 매긴다. 13번째 그룹을 빼서 [이벤트_6주년_타이틀조각모음_13] / 13이 됐다."),
    ("시트 ID 중 미등록 → 기존 ID 임시", "[뽑기재화_세인트솔트쿠키] → [뽑기재화_어둠의상징] (출석 지정 1, 보드 대박판 8·12칸, 상점 7번 풀). [뽑기재화_운명쿠키뽑기_기간제_neon] → [뽑기재화_운명쿠키뽑기_기간제_meow] (출석 7·14·21일차, 지정 3; meow는 meow2_end에 만료되므로 반드시 교체). [칭호_이벤트_6주년누적코인] → [칭호_이벤트_5주년누적코인]. [칭호_이벤트_6주년주사위] → [칭호_이벤트_5주년주사위]. (i) 3층 데코(시트: ID 미정) → [데코_2주년케이크들개탑]. 모두 분홍이다. 시트의 다른 ID와 미션 REQ는 모두 데이터에 있거나 이번 초안이 만든 6주년 아이템이다."),
    ("시트에서 반영하지 않은 것", "(o) 빛의 탐험 전체: 신규 RoadGachaEvent 타입이라 데이터 시트가 없다(구조 제안 단계). (c) 쿠토체스·빛의 탐험 전리품 획득처: 시트에도 '신규 REQ 필요'라고 돼 있다(RoadGachaReward_Count는 미등록). (g) 확률표(4주년 대비 9종 추가, 고등급 가중치 2배): 뽑기 보상 그룹은 공용 [보상_n주년_프리미엄_확률업뽑기_1회]를 그대로 쓴다. 확률 조정은 뽑기 그룹 담당과 확인한다(천장 150회는 시트와 같다). (n) 모든 미션 달성 보상2 '하우징 데코(ID 미정)': 하우징 데코 아이템이 데이터에 아직 없어서 비워 뒀다. (l)(m) 미션 오픈 조건(2-9·2-3·3-1 클리어 후 오픈): 트리거를 넣지 않았다. (b) 개요의 코인 핫타임(B1/B2 기간, 30%/100%): 4주년 참고 표라서 OperationHotTime은 5주년 복제값을 유지했다."),
    ("(a) 출석", "누적 21일 보상과 지정 출석 4회 보상을 시트대로 넣었다. 1일차가 핫타임에서 [쿠키커터_특별]로 바뀌어 [보상핫타임_6주년_쿠키하우스생산속도가속] 행은 만들지 않았다. (a)(k) 종료일은 시트(29일, 2/10)에 맞춰 ##neon2_end##로 바꿨다."),
    ("(c) 코인 모으기", "획득처는 11종이다. 1~8번 단가를 시트대로 낮췄다(예: 스태미너 10개 50→40). 9번은 레이드: 식별불가를 수호의 성전(Use_AllianceTicket, 150, 4주년 선례)으로, 10번은 운명의 결투를 보스러시(BossRush_Attend, 100)로 바꿨다. 11번 운명의 스태미너 젤리 8개당 100을 새로 넣었다(아이콘 neon_6th_coin_dailymission_icon_11은 신규). 누적 미션 5단계는 시트와 같다."),
    ("(d) 보드게임", "판·완주 보상·가중치는 5주년과 시트가 같다. 바꾼 것: 누적 5회 몰드도우 영혼석 5→3, 대박판 8·12칸 세인트솔트 뽑기재화(임시), 대박판 13칸 특수 연출 끔."),
    ("(f) 특별 상점", "시트 28개 상품과 1:1로 맞췄다. 수집 아이템 500코인 슬롯을 새로 넣었다(SlotNumber 2, 이후 슬롯 번호 +1, [ShopSlotItem_6983]). 아이싱 4종 가격 하향(2,500/2,500/2,000/2,000), 7번 풀 세인트솔트 뽑기재화 재고 3개, 16번 풀 특수 재설정 도우 10개 300코인, 4주차 언락 100,000→70,000."),
    ("(h) 타이틀 퍼즐", "2026 타이틀 12개(시트 날짜·제목을 ImageTitleString에 반영), 조각 180개, 그룹 보상, 전체 보상을 시트대로 넣었다. 13번째 그룹은 뺐다. 2026 타이틀 컷씬(CutsceneGroupId)은 아직 없어서 5주년 것을 넣었다(분홍)."),
    ("(i) 선물상자 쌓기", "시트 구성: 스탬프 미션 6개(_01~_06, 6주년 하위 이벤트별 1개, 숏컷 연결) + 층 보상 3개(_07~_09, 스탬프 2/4/6, DoNotCountForClearRequirement=1). 3층 완성 행이 IsKeyReward=1이다. 홀 일일 주화 100은 그대로다."),
    ("(e)(g)(j)(k)", "시트 값이 5주년 복제값과 같아 바꾸지 않았다(룰렛 8칸·5회 보너스 300, 대장간 미션·비용 5/60, 추억 회상 크리스탈 500 + 큐브 200)."),
    ("패스 (l)(m)", "미션을 시트 21개로 바꿨다(4행 추가). 매일 미션 3개, FromNow는 시트 기준, 이전 패스의 숏컷·트리거는 지웠다. 단계 보상 20단계(무료·유료)와 포인트 기준(18단계 5,200 등)도 시트대로 넣었다. 유료 1단계에 있던 임시 패시브는 빼고 시트 보상을 넣었다. '3배 배속' 패시브는 패스 상품(패키지) 쪽에서 설정하는지 확인한다. 패스 포인트는 이번 초안에서 만든 [신규패스포인트]/[복귀패스포인트]이고, 상품 ID는 [샵_무한생존미니패스_duck] 임시(분홍)다."),
    ("(n) 하우징", "미션 보상 5개와 설명을 시트대로 넣었다. 하우징 RequirementType이 아직 없어서 조건은 쿠키톡 미션을 임시로 둔다(분홍). 전체 달성 보상은 [쿠키커터_특별] 10개다."),
    ("SixthAnniversary (j)", "BeascuitAttribute에 AcquirementType=SixthAnniversary 행을 새로 추가했다. 5주년 행은 그대로다. 담당자가 BeascuitAcquirementType에 SixthAnniversary를 추가하기 전에는 validate가 실패한다. 6주년 전설 비스킷 선택상자는 아직 없어서 5주년 것을 임시로 넣었다(분홍)."),
    ("ID 충돌 재확인", "원본에 적용하기 전에, 다른 작업으로 같은 번호가 생겼는지 확인한다. 대상: 상점 [ShopSlotItem_6956~6983], 각 시트 Key(이벤트 ID, 아이템 ID 등)."),
    ("기존 행 수정 3건", "광고 [광고_3주년_룰렛돌리기토큰], 납품권 예약 ID(EventDeliveryTicket), 대장간 해금 [컨텐츠_이벤트_비스킷대장간]. 매년 갱신하는 공용 행이라 5주년 값을 덮어쓴다. 상세는 '작업내역' 2번 표."),
    ("문구 반영", "이벤트 문구 시트 기준은 이전 작업과 같다(스토리 파트 검토 문구 우선, 없으면 기획 초안). 상세는 '문구 반영' 시트. 자리표시(000 코인, 수식어, 00000)가 남은 칸은 분홍."),
    ("신규 리소스 키", "neon_6th_main_map, neon_6th_main_map_button_icon_01~07, neon_6th_coin_dailymission_icon_01~11, neon_6th_puzzle_thumbnail_1~12, neon_6th_anniversary_event, neon_6th_remind, neon_daily_attendance_01, neon_collect_item_01, neon_6th_anniversary_cake, neon_housing_guide, beginner_mini_pass, return_mini_pass, neon_mini_pass_level_icon_point. 아트 리소스가 준비됐는지 확인한다."),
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

# ---------------- sheet 4: 시트 반영 ----------------
if os.path.exists(EV + "sheet_log.json"):   # only when a balance/reward sheet was applied
    SL = json.load(open(EV + "sheet_log.json", encoding="utf-8"))
    ws4 = wb.create_sheet("시트 반영", 0 + 2)
    ws4.cell(1, 1, "보상 시트 (a)~(n) 반영 내역").font = Font(bold=True, size=14)
    ws4.cell(2, 1, "이전 값 = 지난 시즌 행을 복제해 바꾼 값, 반영 값 = 보상 시트 값. 분홍 = 시트 ID가 데이터에 없어 기존 ID로 넣은 셀. (행 추가)/(행 삭제)는 시트 구성에 맞춰 늘리거나 뺀 행.")
    TEMPS = {k.split("임시 ")[-1] for k in SL.get("missing", {})}   # existing ids written in place of missing sheet ids
    rows4, fills4 = [], []
    for x in sorted(SL["log"], key=lambda x: okey(x["label"])):
        rows4.append([x["label"], f'{x["file"]}_clude.xlsx', x["sheet"], x["key"], x["col"], x["old"], x["new"], x["note"]])
        fills4.append(PINK if any(t in x["new"] for t in TEMPS) else (YEL if x["col"].startswith("(") else None))
    table(ws4, 4, ["이벤트", "파일", "시트", "대상 행 (Key)", "컬럼", "이전 값", "반영 값", "메모"], rows4, fills4)
    widths(ws4, [22, 24, 22, 44, 30, 40, 40, 50])

path = os.path.join(OUT, f"{STAMP}_작업브리핑.xlsx")
wb.save(path)
print(path, "summary", len(srows), "cells", len(cells), "groups", len(groups))
