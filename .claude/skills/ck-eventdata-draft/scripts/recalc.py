"""Restore automatic calc, CalculateFull, save; then check kept formula cells against the plan.
usage: python recalc.py OUTDIR Name [Name...]
Mismatches are stored in writes_log.json[Name]["formula_mismatch"] and printed (formula is never replaced).
"""
import sys, os, json, re
import win32com.client as win32
sys.stdout.reconfigure(encoding="utf-8")
EV = "C:/Users/USER/AppData/Local/Temp/claude/s/111770776595/scratchpad/ev/"
LOGP = EV + "writes_log.json"
OUT = sys.argv[1]
LOG = json.load(open(LOGP, encoding="utf-8"))
norm = lambda s: re.sub(r"\s+", "", s)
import pickle
SCHEMA = pickle.load(open(EV + "index.pkl", "rb"))["schema"]   # exported columns per (file, sheet)
AUTO = {"ItemOrder"}   # formula-assigned sequence: differs from the source row on purpose

def cell_text(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else repr(v)
    return str(v)

for fname in sys.argv[2:]:
    xl = win32.DispatchEx("Excel.Application"); xl.Visible = False; xl.DisplayAlerts = False
    try:
        wb = xl.Workbooks.Open(os.path.abspath(os.path.join(OUT, fname + "_clude.xlsx")), UpdateLinks=0)
        xl.Calculation = -4105
        xl.CalculateFull()
        wb.Save()
        mism = []
        for k in LOG.get(fname, {}).get("formula_keep", []):
            if k["col"] not in SCHEMA.get((fname, k["sheet"].split("_")[0]), {}) or k["col"] in AUTO:
                continue   # helper/#columns are not exported; AUTO columns are expected to change
            cell = wb.Worksheets(k["sheet"]).Cells(k["row"], k["ci"])
            got = cell_text(cell.Value2)
            if not cell.HasFormula or norm(got) != norm(k["expected"]):
                mism.append(dict(k, got=got, has_formula=bool(cell.HasFormula)))
        wb.Close(False)
        LOG[fname]["formula_mismatch"] = mism
        n = len(LOG.get(fname, {}).get("formula_keep", []))
        print(f"recalc+saved {fname}: formula cells kept {n}, mismatch {len(mism)}", flush=True)
        for m in mism[:20]:
            print("   !", m["sheet"], m["row"], m["col"], "expected", repr(m["expected"][:60]), "got", repr(m["got"][:60]), flush=True)
    finally:
        try: xl.Quit()
        except Exception: pass
json.dump(LOG, open(LOGP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
