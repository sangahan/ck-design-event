"""mission_text_shortcut.py 제안 json을 <OUTDIR>/<Name>_clude.xlsx의 기존 행에 적용한다 (Excel COM).
- 행 찾기: toml 시트명과 같거나 '<시트명>_'로 시작하는 엑셀 시트(예: CustomEvent → CustomEvent_Mission)에서 EventMissionId
- 바꾼 셀: 노랑 + 메모('이전 → 새', 근거), 시트탭 노랑
- 수식 셀이면 멈춘다 (수식 셀은 값으로 덮어쓰지 않는다)
- 결과 행 번호를 <OUTDIR>/cells_log.json에 남긴다 (브리핑용)
usage: python apply_cells.py OUTDIR Name proposals.json
"""
import sys, os, json
import win32com.client as win32
sys.stdout.reconfigure(encoding="utf-8")
OUT, NAME, PJ = sys.argv[1], sys.argv[2], sys.argv[3]
CH = json.load(open(PJ, encoding="utf-8"))["changes"]
YELLOW = 65535

def text(v):
    if v is None: return ""
    if isinstance(v, float): return str(int(v)) if v.is_integer() else repr(v)
    return str(v)

xl = win32.DispatchEx("Excel.Application")
xl.Visible = False; xl.DisplayAlerts = False; xl.ScreenUpdating = False
log = []
try:
    path = os.path.abspath(os.path.join(OUT, NAME + "_clude.xlsx"))
    wb = xl.Workbooks.Open(path, UpdateLinks=0)
    xl.Calculation = -4135; xl.EnableEvents = False
    index = {}  # (toml 시트) -> {mid: (ws, row, hdr)}
    def build(sh):
        if sh in index: return index[sh]
        m = {}
        for ws in wb.Worksheets:
            if not (ws.Name == sh or ws.Name.startswith(sh + "_")): continue
            lc = ws.Cells(3, ws.Columns.Count).End(-4159).Column
            hdr = {text(v).strip(): i + 1 for i, v in enumerate(ws.Range(ws.Cells(3, 1), ws.Cells(3, lc)).Value2[0]) if v not in (None, "")}
            if "EventMissionId" not in hdr: continue
            lr = ws.Cells(ws.Rows.Count, hdr["EventMissionId"]).End(-4162).Row
            col = ws.Range(ws.Cells(1, hdr["EventMissionId"]), ws.Cells(lr, hdr["EventMissionId"])).Value2
            for r, (v,) in enumerate(col, 1):
                if r > 3 and v not in (None, ""):
                    m.setdefault(text(v), []).append((ws, r, hdr))
        index[sh] = m
        return m
    for c in CH:
        hits = build(c["sheet"]).get(c["mid"], [])
        if len(hits) != 1:
            raise SystemExit(f'행을 하나로 못 찾음: {c["sheet"]} {c["mid"]} ({len(hits)})')
        ws, r, hdr = hits[0]
        col = hdr.get(c["col"])
        if not col:
            raise SystemExit(f'열 없음: {ws.Name} {c["col"]}')
        cell = ws.Cells(r, col)
        if cell.HasFormula:
            raise SystemExit(f'수식 셀: {ws.Name} R{r} {c["col"]}')
        old = text(cell.Value2)
        if old != c["old"]:
            raise SystemExit(f'현재 값이 다름: {ws.Name} R{r} {c["col"]} {old!r} != {c["old"]!r}')
        cell.NumberFormat = "@"
        cell.Value2 = c["new"]
        cell.Interior.Color = YELLOW
        if cell.Comment is not None: cell.Comment.Delete()
        cell.AddComment(f'{old or "(빈칸)"} → {c["new"]}\n{c.get("note", "")}')
        ws.Tab.Color = YELLOW
        log.append({**c, "ws": ws.Name, "row": r})
    xl.Calculation = -4105
    wb.Save(); wb.Close(False)
    print("applied", len(log))
finally:
    xl.Quit()
json.dump(log, open(os.path.join(OUT, "cells_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
