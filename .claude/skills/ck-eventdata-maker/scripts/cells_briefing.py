"""문구 인자화·숏컷 채우기 작업 브리핑 (<STAMP>_작업브리핑.xlsx).
입력: OUTDIR/cells_log.json(apply_cells.py), proposals.json(review 목록), notes.json(머리말·주의사항, 작업마다 새로 씀)
usage: python cells_briefing.py OUTDIR STAMP proposals.json notes.json
notes.json 형식: {"title": str, "head": [[라벨, 내용], ...], "labels": [[정규식, 이벤트 표시명], ...],
                  "notes": [[구분, 내용], ...]}
"""
import sys, os, json, re, collections
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
sys.stdout.reconfigure(encoding="utf-8")
OUT, STAMP, PJ, NJ = sys.argv[1:5]
LOG = json.load(open(os.path.join(OUT, "cells_log.json"), encoding="utf-8"))
REV = json.load(open(PJ, encoding="utf-8"))["review"]
N = json.load(open(NJ, encoding="utf-8"))
YEL = PatternFill("solid", fgColor="FFFFFF00"); HEAD = PatternFill("solid", fgColor="FFD9D9D9")
B = Font(bold=True)
TIER = {"A": "같은 REQ·같은 값 형태 전례", "A'": "같은 이벤트 대상 숏컷 전례", "B": "같은 REQ 전례(값 형태 다름)",
        "C": "RequirementData 기본 숏컷", "D": "유사 REQ 전례", "E": "일반 이벤트 화면 숏컷"}
CHECK = {"B", "C", "D", "E"}

def label(mid):
    for pat, name in N["labels"]:
        if re.search(pat, mid): return name
    return ""

def put(ws, row, vals, fill=None, bold=False):
    for i, v in enumerate(vals, 1):
        c = ws.cell(row, i, v)
        if fill: c.fill = fill
        if bold: c.font = B
        c.alignment = Alignment(wrap_text=True, vertical="top")

wb = Workbook()
ws = wb.active; ws.title = "작업내역"
ws.cell(1, 1, N["title"]).font = Font(bold=True, size=13)
r = 2
for k, v in N["head"]:
    put(ws, r, [k, v]); ws.cell(r, 1).font = B; r += 1
r += 1
put(ws, r, ["이벤트", "파일", "시트", "엑셀 행", "문구 인자화", "숏컷 채움(행)", "확인 권장(행)"], HEAD, True); r += 1
grp = collections.OrderedDict()
for x in LOG:
    g = grp.setdefault((label(x["mid"]), x["ws"]), {"rows": set(), "desc": 0, "sc": set(), "chk": set()})
    g["rows"].add(x["row"])
    if x["kind"] == "desc": g["desc"] += 1
    elif x["col"] == "ShortcutId":
        g["sc"].add(x["row"])
        if x.get("tier") in CHECK: g["chk"].add(x["row"])
tot = [0, 0, 0]
for (ev, wsn), g in grp.items():
    rows = sorted(g["rows"])
    put(ws, r, [ev, "EventData_clude.xlsx", wsn, f"{rows[0]}~{rows[-1]}" if len(rows) > 1 else str(rows[0]),
                g["desc"], len(g["sc"]), len(g["chk"])]); r += 1
    tot[0] += g["desc"]; tot[1] += len(g["sc"]); tot[2] += len(g["chk"])
put(ws, r, ["합계", "", "", "", *tot], bold=True); r += 2
put(ws, r, ["표식", "노랑 + 메모 = 바꾼 셀(메모에 '이전 → 새'와 근거). 노랑 시트탭 = 바꾼 셀이 있는 시트. 행 추가·임시 ID(분홍) 없음."]); ws.cell(r, 1).font = B
for col, w in zip("ABCDEFG", (24, 22, 20, 14, 12, 14, 14)): ws.column_dimensions[col].width = w

ws2 = wb.create_sheet("변경셀")
put(ws2, 1, ["이벤트", "시트", "행", "EventMissionId", "열", "Requirement", "요구값", "이전 값", "새 값", "숏컷 근거", "근거 상세"], HEAD, True)
for i, x in enumerate(sorted(LOG, key=lambda x: (x["ws"], x["row"], x["col"])), 2):
    put(ws2, i, [label(x["mid"]), x["ws"], x["row"], x["mid"], x["col"], x["req"], x["values"], x["old"], x["new"],
                 TIER.get(x.get("tier"), "문구 인자화" if x["kind"] == "desc" else ""), x["note"]])
    ws2.cell(i, 9).fill = YEL
for col, w in zip("ABCDEFGHIJK", (20, 20, 7, 34, 22, 30, 34, 36, 36, 22, 44)): ws2.column_dimensions[col].width = w
ws2.freeze_panes = "A2"

ws3 = wb.create_sheet("임시ID_주의사항")
r = 1
ws3.cell(r, 1, "1. 확인 권장 — 같은 REQ·같은 값 형태 전례가 없어 다른 기준으로 넣은 숏컷").font = B; r += 1
put(ws3, r, ["이벤트", "EventMissionId", "Requirement", "요구값", "넣은 숏컷", "근거"], HEAD, True); r += 1
for x in LOG:
    if x.get("tier") in CHECK and x["col"] == "ShortcutId":
        sv = next((y["new"] for y in LOG if y["mid"] == x["mid"] and y["col"] == "ShortcutValue"), "")
        put(ws3, r, [label(x["mid"]), x["mid"], x["req"], x["values"], x["new"] + (f" / {sv}" if sv else ""), f'{TIER[x["tier"]]}: {x["note"]}']); r += 1
r += 1
ws3.cell(r, 1, "2. 미기입·그대로 둔 것").font = B; r += 1
put(ws3, r, ["이벤트", "EventMissionId", "Requirement", "요구값", "열", "사유"], HEAD, True); r += 1
for x in REV:
    put(ws3, r, [label(x["mid"]), x["mid"], x["req"], x["values"], "문구" if x["col"] == "desc" else x["col"], x["why"]]); r += 1
r += 1
ws3.cell(r, 1, "3. 주의사항").font = B; r += 1
for k, v in N["notes"]:
    put(ws3, r, [k, v]); ws3.cell(r, 1).font = B; r += 1
for col, w in zip("ABCDEF", (22, 34, 30, 34, 36, 70)): ws3.column_dimensions[col].width = w

p = os.path.join(OUT, f"{STAMP}_작업브리핑.xlsx")
wb.save(p); print("saved", p)
