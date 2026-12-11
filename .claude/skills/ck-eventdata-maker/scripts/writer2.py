"""Apply plan.json to <OUTDIR>/<Name>_clude.xlsx through Excel COM.
- append: copy reference row to the end of the same sheet, overwrite changed cells
- tables (ListObject) are extended over exactly the appended rows
- appended rows -> yellow fill, sheet tab -> yellow; temp-id cells -> pink + bold
- modify: changed cells -> yellow, tab yellow
Writes writes_log.json (row numbers) for the briefing.
usage: python writer2.py OUTDIR Name [Name...]
"""
import sys, json, re, os, tomllib
import win32com.client as win32
sys.stdout.reconfigure(encoding="utf-8")
EV = "C:/Users/USER/AppData/Local/Temp/claude/s/111770776595/scratchpad/ev/"
REPO = "C:/Users/USER/ck-patch-data-4/"
OUT = sys.argv[1]
P = json.load(open(EV + "plan.json", encoding="utf-8"))
norm = lambda s: re.sub(r"\s+", "", s)
YELLOW, PINK = 65535, 255 + 192 * 256 + 203 * 65536
DATEFMT = re.compile(r"(?i)(yy|mm|dd|hh|ss|AM/PM)")
LOGP = EV + "writes_log.json"
LOG = json.load(open(LOGP, encoding="utf-8")) if os.path.exists(LOGP) else {}

def cell_text(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else repr(v)
    return str(v)

def sheets_for(wb, name):
    return [ws for ws in wb.Worksheets if ws.Name == name or ws.Name.startswith(name + "_")]

def header(ws):
    lc = ws.Cells(3, ws.Columns.Count).End(-4159).Column
    vals = ws.Range(ws.Cells(3, 1), ws.Cells(3, lc)).Value2[0]
    return {cell_text(v).strip(): i + 1 for i, v in enumerate(vals) if v not in (None, "")}, lc

def last_row(ws):
    f = ws.Cells.Find("*", ws.Cells(1, 1), -4163, 2, 1, 2)
    return f.Row if f else 3

xl = win32.DispatchEx("Excel.Application")
xl.Visible = False; xl.DisplayAlerts = False; xl.ScreenUpdating = False
try:
    for fname in sys.argv[2:]:
        path = os.path.abspath(os.path.join(OUT, fname + "_clude.xlsx"))
        wb = xl.Workbooks.Open(path, UpdateLinks=0)
        xl.Calculation = -4135; xl.EnableEvents = False
        print("open", path, flush=True)
        toml = tomllib.loads(open(REPO + f"text/{fname}.toml", encoding="utf-8").read())
        cache = {}
        def info(ws):
            if ws.Name not in cache:
                h, lc = header(ws)
                cache[ws.Name] = {"hdr": h, "lc": lc, "cols": {}, "last": last_row(ws), "first_new": None, "pairs": []}
            return cache[ws.Name]
        def col_values(ws, col):
            inf = info(ws)
            if col not in inf["cols"]:
                ci = inf["hdr"][col]
                inf["cols"][col] = [norm(cell_text(v[0])) for v in ws.Range(ws.Cells(1, ci), ws.Cells(inf["last"], ci)).Value2]
            return inf["cols"][col]
        log = LOG[fname] = {"append": [], "modify": [], "formula_keep": []}
        nth = {}
        for o in [o for o in P["append"] if o["file"] == fname]:
            sh, owner, val = o["sheet"], o["owner"], norm(o["src_row"][o["owner"]])
            same = [r for r in toml[sh]["rows"] if norm(r.get(owner, "")) == val]
            pos = [i for i, r in enumerate(same) if r == o["src_row"]]
            assert pos, ("source row not in dump", sh, val)
            dk = (sh, owner, val, json.dumps(o["src_row"], sort_keys=True, ensure_ascii=False), o["new_row"].get(owner, ""))
            used = nth.get(dk, 0); nth[dk] = used + 1
            n = pos[min(used, len(pos) - 1)] + 1
            cnt, src_ws, src_r = 0, None, None
            for ws in sheets_for(wb, sh):
                if owner not in info(ws)["hdr"]:
                    continue
                for ri, v in enumerate(col_values(ws, owner), 1):
                    if ri > 3 and v == val:
                        cnt += 1
                        if cnt == n:
                            src_ws, src_r = ws, ri; break
                if src_ws:
                    break
            assert src_ws, ("source not found", sh, val, n)
            inf = info(src_ws); hdr = inf["hdr"]
            dest = inf["last"] + 1
            src_ws.Rows(src_r).Copy(src_ws.Rows(dest))
            inf["last"] = dest
            if inf["first_new"] is None:
                inf["first_new"] = dest
            forced = set()
            for c, ci in hdr.items():
                new, old = o["new_row"].get(c, ""), o["src_row"].get(c, "")
                if src_ws.Cells(src_r, ci).HasFormula:
                    # keep the copied formula ([@Id] etc.); recalc.py checks its result against the plan
                    log["formula_keep"].append({"sheet": src_ws.Name, "row": dest, "col": c, "ci": ci, "expected": new})
                    continue
                if new == old:
                    continue
                cell = src_ws.Cells(dest, ci)
                if new == "":
                    cell.ClearContents()
                elif re.fullmatch(r"-?\d+", new) and isinstance(src_ws.Cells(src_r, ci).Value2, float):
                    cell.Value2 = int(new)
                else:
                    if new.startswith("=") or re.fullmatch(r"-?[\d.]+|\d{4}[-/.]\d{1,2}[-/.]\d{1,2}.*|\d{1,2}:\d{2}(:\d{2})?", new):
                        cell.NumberFormat = "@"; forced.add(ci)
                    cell.Value2 = new
            inf["pairs"].append((dest, src_r, forced))
            rng = src_ws.Range(src_ws.Cells(dest, 1), src_ws.Cells(dest, inf["lc"]))
            rng.Interior.Color = YELLOW
            for c in o["pink"]:
                if c in hdr:
                    cl = src_ws.Cells(dest, hdr[c]); cl.Interior.Color = PINK; cl.Font.Bold = True
            src_ws.Tab.Color = YELLOW
            log["append"].append({"label": o["label"], "sheet": src_ws.Name, "row": dest, "id": next((o["new_row"][k] for k in ("EventMissionId", "DialogId", "PieceID", "ShopSlotItemId", "ShopSlotId", "Id", "EventScheduleId", "EventId", "RewardMailId", "ItemDataId", "ItemIds", "ItemId", "GachaId", "GroupId", "ContentsId", "AcquirementType") if o["new_row"].get(k)), ""),
                                  "pink": {c: (o["new_row"].get(c, ""), why) for c, why in o["pink"].items()}})
        # extend tables over exactly the appended block, then restore number formats of appended rows
        for name, inf in cache.items():
            if inf["first_new"] is None:
                continue
            ws = wb.Worksheets(name)
            for i in range(1, ws.ListObjects.Count + 1):
                lo = ws.ListObjects(i)
                r0, c0 = lo.Range.Row, lo.Range.Column
                rend, cend = r0 + lo.Range.Rows.Count - 1, c0 + lo.Range.Columns.Count - 1
                if rend == inf["first_new"] - 1:
                    lo.Resize(ws.Range(ws.Cells(r0, c0), ws.Cells(inf["last"], cend)))
                    print(f"  table {name}/{lo.Name}: {rend} -> {inf['last']}", flush=True)
                elif rend < inf["first_new"] - 1 and rend >= 4:
                    print(f"  ! table {name}/{lo.Name} ends at {rend}, appended from {inf['first_new']} (not extended)", flush=True)
            for dest, src_r, forced in inf["pairs"]:
                for ci in range(1, inf["lc"] + 1):
                    if ci in forced:
                        continue
                    df, sf = ws.Cells(dest, ci).NumberFormat, ws.Cells(src_r, ci).NumberFormat
                    if df != sf and DATEFMT.search(str(df)) and not DATEFMT.search(str(sf)):
                        ws.Cells(dest, ci).NumberFormatLocal = ws.Cells(src_r, ci).NumberFormatLocal
                # fill after resize so table style does not hide it
                ws.Range(ws.Cells(dest, 1), ws.Cells(dest, inf["lc"])).Interior.Color = YELLOW
            print(f"  {name}: +{len(inf['pairs'])} rows ({inf['first_new']}~{inf['last']})", flush=True)
        # re-apply pink after the yellow refill
        for e in log["append"]:
            ws = wb.Worksheets(e["sheet"]); hdr = info(ws)["hdr"]
            for c in e["pink"]:
                if c in hdr:
                    cl = ws.Cells(e["row"], hdr[c]); cl.Interior.Color = PINK; cl.Font.Bold = True
        for m in [m for m in P["modify"] if m["file"] == fname]:
            hits = []
            for ws in sheets_for(wb, m["sheet"]):
                (mc, mv), = m["match"].items()
                for ri, v in enumerate(col_values(ws, mc), 1):
                    if ri > 3 and v == norm(mv):
                        hits.append((ws, ri))
            assert len(hits) == 1, (m, len(hits))
            ws, ri = hits[0]; hdr = info(ws)["hdr"]
            for c, v in m["set"].items():
                assert not ws.Cells(ri, hdr[c]).HasFormula, ("modify target is a formula cell", m, c)
                old = cell_text(ws.Cells(ri, hdr[c]).Value2)
                assert norm(old) == norm(m["old"][c]), (c, old, m["old"][c])
                cl = ws.Cells(ri, hdr[c]); cl.Value2 = v; cl.Interior.Color = YELLOW
                log["modify"].append({"sheet": ws.Name, "row": ri, "col": c, "old": old, "new": v, "match": m["match"]})
            ws.Tab.Color = YELLOW
            print("  modified", ws.Name, ri, flush=True)
        wb.Save(); wb.Close(False)   # calc mode restored by recalc.py
        json.dump(LOG, open(LOGP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("saved", fname, flush=True)
finally:
    try:
        xl.Quit()
    except Exception:
        pass
