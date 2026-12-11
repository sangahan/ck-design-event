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
    ("이번 작업 기준", "보상 시트 'N빌드_(a)~(o)' 탭 최신값(2026-12-11 확인, https://docs.google.com/spreadsheets/d/1mLnvHZAqgZ0Dy1vTLsK-XTJ1V4iSbVjkBdArO6yO-u0)을 반영했다. 원본 데이터 기준은 develop HEAD 080b4665b(2026-12-11 pull)다. 바뀐 셀 전체는 '시트 반영' 시트에 있다. 이전 폴더 20261208_1729_이벤트파일은 이 폴더로 대체된다."),
    ("12-08 대비 달라진 것", "(a) 21일차 [쿠키커터_확률업_6주년] 3. (c) 3번 킹덤 아레나 → 아케이드 아레나(ArcadePvp_Attend 40), 수호의 성전 150→180, 보스러시 제외(N2 시작), 운명의 스태미너 젤리가 10번으로 당겨져 획득처 10종. (f) 4주차 [선별뽑기재화_00000] 10개 10,000코인 슬롯 추가(29개). (j) develop에 SixthAnniversary 비스킷 속성·6주년 전설 비스킷 8종·선택상자가 등록돼 복제 대신 기존 행 수정. (o) 빛의 탐험 신규 반영."),
    ("적용 방법", "원본(protobuf/*.xlsx)은 그대로다. _clude 파일의 노란 행을 원본 같은 시트 끝에 붙여 넣고, Excel 표(ListObject)가 있으면 표 범위를 새 행까지 늘린다. 노란 칸만 있는 기존 행(수정 4건)은 해당 칸 값만 옮긴다. 적용 후 `bash scripts/preview-text.sh`로 덤프를 다시 만든다."),
    ("작업 폴더 Git", "작업 폴더는 로컬 .git/info/exclude에 등록돼 있어 git status에 나타나지 않는다. 이 폴더는 커밋하지 않는다."),
    ("검증 결과", "원본 대신 _clude 14개를 넣은 임시 사본에서 `excel2ools validate --build neon1`를 돌렸다. 결과 valid(오류 0). 덤프로 변환해 계획과 비교하면 1:1로 일치한다. 예외는 ItemOrder(시트 수식이 타입별 순번을 자동으로 매김)."),
    ("수식 유지", "수식이 있는 칸은 값을 쓰지 않고 원본 행의 수식을 그대로 복사했다. (h) 최종 미션 ID·Order는 수식이 행 순번으로 매긴다. 13번째 그룹을 빼서 [이벤트_6주년_타이틀조각모음_13] / 13이 됐다."),
    ("시트 ID 중 미등록 → 기존 ID 임시", "[뽑기재화_세인트솔트쿠키] → [뽑기재화_어둠의상징] (출석 지정 1, 보드 대박판 8·12칸, 상점 7번 풀, 빛의 탐험 누적·상자). [뽑기재화_운명쿠키뽑기_기간제_neon] → [뽑기재화_운명쿠키뽑기_기간제_meow] (출석 7·14일차, 지정 3, 빛의 탐험 누적·상자; meow는 meow2_end에 만료되므로 반드시 교체). [칭호_이벤트_6주년누적코인] → [칭호_이벤트_5주년누적코인]. [칭호_이벤트_6주년주사위] → [칭호_이벤트_5주년주사위]. (i) 3층 데코(ID 미정) → [데코_2주년케이크들개탑]. (f) [선별뽑기재화_00000] → [선별뽑기재화_시간지기]. (o) [세인트솔트쿠키영혼석] → [어둠마녀쿠키영혼석], [선택상자_특별토핑_세인트솔트_10종] → [선택상자_특별토핑_명계_10종]. 모두 분홍이다. 시트의 다른 ID와 미션 REQ는 데이터에 있거나 이번 초안이 만든 6주년·빛의 탐험 ID다."),
    ("(o) 빛의 탐험", "RoadGachaEvent 타입과 RoadGacha 시트가 데이터에 없어서, 최신 전리품 이벤트([이벤트_가챠_전리품_06] 지하명왕, GaugeGachaEvent)를 복제해 만들 수 있는 부분만 넣었다. 들어간 것: EventInfo/Schedule([이벤트_빛의탐험_세인트솔트], 1/13 07:00~##neon2_end##), 탐험 포인트 [전리품용활동포인트07](종료 후 1점당 10코인), 탐험 포인트 미션 5종(월드 탐험 100·현상수배 300·광산 탐사 1,000·아케이드 아레나 200·열기구 800, 하루 4,000), 누적 전리품 보상 10/50/100, 상자 4등급 RandomReward(일반 20·고급 12·희귀 11·전설 11종, 시트 수량·가중치 그대로), EventGachaInfo(전설→희귀→고급→일반). GaugeGachaEvent 14행은 자리 유지용 임시다(하급→일반 320, 중급 1~3→고급 480, 중급 4~5→희귀 640, 상급→전설 960, 분홍). 누적 보상 REQ는 GaugeGachaReward_Count 임시(분홍)."),
    ("시트에서 반영하지 않은 것", "(o) 보드 구조 전체: RoadGachaEventInfo(보드 3칸·노출 7열·쿠키 3열·전설 보장 15열·? 칸 비용 350·자동 탐험 HighGradeFirst), RoadGachaTileRate(60/25/12/1/?10), RoadGachaObject(20행, 몬스터 280/320/400 등), RoadGachaLightLevel(누적 10/40) — 신규 시트가 생기면 시트 A-1~A-5 값으로 넣는다. (c) 쿠토체스·빛의 탐험 전리품 획득처: 신규 REQ 필요(RoadGachaReward_Count 미등록). (g) 확률표: 공용 [보상_n주년_프리미엄_확률업뽑기_1회] 그대로. (n) 전체 달성 보상2 '하우징 데코(ID 미정)': 비워 둠. (l)(m) 미션 오픈 조건: 트리거 없음. (b) 코인 핫타임 표: OperationHotTime 5주년 복제값 유지."),
    ("(a) 출석", "누적 21일 보상과 지정 출석 4회 보상을 시트대로 넣었다. 1일차가 [쿠키커터_특별]이라 쿠키하우스 가속 핫타임 행은 만들지 않았다. (a)(k) 종료일은 ##neon2_end##(29일, 2/10)."),
    ("(c) 코인 모으기", "획득처 10종: 스태미너 40, 두툼한 스태미너 100, 아케이드 아레나 40, 현상수배 100, 소원나무 20, 열차 70, 무역선 180, 광산 탐사 180, 수호의 성전 180(Use_AllianceTicket, 레이드 대체), 운명의 스태미너 젤리 8개당 100(아이콘 neon_6th_coin_dailymission_icon_10). 누적 미션 5단계는 시트와 같다."),
    ("(d) 보드게임", "바꾼 것: 누적 5회 몰드도우 영혼석 3, 대박판 8·12칸 세인트솔트 뽑기재화(임시), 대박판 13칸 특수 연출 끔."),
    ("(f) 특별 상점", "시트 29개 상품과 1:1. 수집 아이템 500코인(SlotNumber 2)과 선별뽑기 재화 10개 10,000코인(4주차 비스킷 뒤, SlotNumber 27, 계정 한정 1회)을 새로 넣었다. 아이싱 4종 가격 하향, 7번 풀 세인트솔트 뽑기재화 재고 3, 16번 풀 특수 재설정 도우 10개 300코인, 4주차 언락 70,000."),
    ("(h) 타이틀 퍼즐", "2026 타이틀 12개, 조각 180개, 그룹·전체 보상을 시트대로. 13번째 그룹 제외. 2026 컷씬은 아직 없어 5주년 것(분홍)."),
    ("(i) 선물상자 쌓기", "스탬프 미션 6개(_01~_06) + 층 보상 3개(_07~_09, 스탬프 2/4/6, DoNotCountForClearRequirement=1). 3층 완성 행이 IsKeyReward=1."),
    ("(j) 비스킷 대장간", "미션 5개·최종 보상은 시트와 같다(최종 보상은 develop에 등록된 실제 [선택상자_비스킷_6주년_레전더리_8종]). BeascuitAttribute SixthAnniversary 행은 develop(309b8c232)에 이미 있어 새로 만들지 않고, 재설정·특수 재설정 비용 아이템을 [5주년_이벤트코인] → [6주년_이벤트코인], 숏컷 값을 [이벤트_5주년_비스킷_대장간] → [이벤트_6주년_비스킷_대장간]으로만 바꿨다(노랑). 리소스 키·종료일(##otl2_end##)은 등록값 유지. 담당자와 확인한다."),
    ("(e)(g)(k)", "시트 값이 5주년 복제값과 같아 바꾸지 않았다(룰렛 8칸·5회 보너스 300, 추억 회상 크리스탈 500 + 큐브 200)."),
    ("패스 (l)(m)", "미션 시트 21개(4행 추가), 단계 보상 20단계(무료·유료)와 포인트 기준을 시트대로. 패스 포인트는 [신규패스포인트]/[복귀패스포인트], 상품 ID는 [샵_무한생존미니패스_duck] 임시(분홍)."),
    ("(n) 하우징", "미션 보상 5개와 설명을 시트대로. 하우징 RequirementType이 없어 쿠키톡 미션 조건 임시(분홍). 전체 달성 보상 [쿠키커터_특별] 10개."),
    ("ID 충돌 재확인", "원본에 적용하기 전에, 다른 작업으로 같은 번호가 생겼는지 확인한다. 대상: 상점 [ShopSlotItem_6998~7026], 각 시트 Key(이벤트 ID, 아이템 ID, [전리품용활동포인트07] 등)."),
    ("기존 행 수정 4건", "광고 [광고_3주년_룰렛돌리기토큰], 납품권 예약 ID(EventDeliveryTicket), 대장간 해금 [컨텐츠_이벤트_비스킷대장간], 비스킷 속성 SixthAnniversary. 상세는 '작업내역' 2번 표."),
    ("문구 반영", "스토리 파트 검토 문구 우선, 없으면 기획 초안. 상세는 '문구 반영' 시트. 자리표시(000 코인, 수식어, 00000)가 남은 칸은 분홍. (o) 이벤트명·설명은 가문구('빛의 탐험', '탐험 포인트로 어둠 속 길을 밝히고 전리품을 획득해보세요!')."),
    ("신규 리소스 키", "neon_6th_main_map, neon_6th_main_map_button_icon_01~07, neon_6th_coin_dailymission_icon_01~10, neon_6th_puzzle_thumbnail_1~12, neon_6th_anniversary_event, neon_6th_remind, neon_daily_attendance_01, neon_collect_item_01, neon_6th_anniversary_cake, neon_housing_guide, beginner_mini_pass, return_mini_pass, neon_mini_pass_level_icon_point. (o)는 지하명왕 전리품 프리팹·아이콘(home_*)을 그대로 쓴다."),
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
SL = json.load(open(EV + "sheet_log.json", encoding="utf-8"))
ws4 = wb.create_sheet("시트 반영", 0 + 2)
ws4.cell(1, 1, "보상 시트 (a)~(n) 반영 내역").font = Font(bold=True, size=14)
ws4.cell(2, 1, "이전 값 = 5주년 행을 복제해 6주년으로 바꾼 값, 반영 값 = 보상 시트 값. 분홍 = 시트 ID가 데이터에 없어 기존 ID로 넣은 셀. (행 추가)/(행 삭제)는 시트 구성에 맞춰 늘리거나 뺀 행.")
pinkset = {(o["sheet"], c) for o in P["append"] for c in o["pink"]}
rows4, fills4 = [], []
for x in sorted(SL["log"], key=lambda x: okey(x["label"])):
    rows4.append([x["label"], f'{x["file"]}_clude.xlsx', x["sheet"], x["key"], x["col"], x["old"], x["new"], x["note"]])
    fills4.append(PINK if any(t in x["new"] for t in ("어둠의상징", "기간제_meow", "5주년누적코인", "5주년주사위", "2주년케이크들개탑")) else (YEL if x["col"].startswith("(") else None))
table(ws4, 4, ["이벤트", "파일", "시트", "대상 행 (Key)", "컬럼", "이전 값", "반영 값", "메모"], rows4, fills4)
widths(ws4, [22, 24, 22, 44, 30, 40, 40, 50])

path = os.path.join(OUT, f"{STAMP}_작업브리핑.xlsx")
wb.save(path)
print(path, "summary", len(srows), "cells", len(cells), "groups", len(groups))
