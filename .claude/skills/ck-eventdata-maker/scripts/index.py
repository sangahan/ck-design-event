"""Build a symbolic-ID index from ck-patch-data-4 text/*.toml (read-only).
index.pkl: {
  'defs': {token: [(file, sheet, col, rec)]}   # token appears in a KEY column
  'refs': {token: [(file, sheet, col, rec)]}   # token appears anywhere
  'rows': {(file, sheet, rec): rowdict}
  'schema': {(file, sheet): {col: type}}
}
"""
import sys, re, glob, os, pickle, tomllib
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
ROOT = "C:/Users/USER/ck-patch-data-4/text"
TOK = re.compile(r"\[[^\[\]\n]+\]")
defs, refs, rows, schema = defaultdict(list), defaultdict(list), {}, {}
for path in sorted(glob.glob(ROOT + "/*.toml")):
    f = os.path.basename(path)[:-5]
    try:
        data = tomllib.loads(open(path, encoding="utf-8").read())
    except Exception as e:
        print("skip", f, e); continue
    for sheet, body in data.items():
        if not isinstance(body, dict):
            continue
        sch = body.get("_schema", {})
        schema[(f, sheet)] = sch
        keys = {c for c, t in sch.items() if isinstance(t, str) and "KEY" in t.upper()}
        recs = [v for k, v in body.items() if k != "_schema"]
        # rows may be stored as list under some key or as numbered tables
        flat = []
        for v in recs:
            if isinstance(v, list):
                flat.extend(x for x in v if isinstance(x, dict))
            elif isinstance(v, dict):
                flat.append(v)
        for i, r in enumerate(flat, 1):
            rows[(f, sheet, i)] = r
            for col, val in r.items():
                if not isinstance(val, str):
                    continue
                for t in TOK.findall(val):
                    t = re.sub(r"\s+", "", t)
                    refs[t].append((f, sheet, col, i))
                    if col in keys and val.strip().replace(" ", "") == t:
                        defs[t].append((f, sheet, col, i))
pickle.dump({"defs": dict(defs), "refs": dict(refs), "rows": rows, "schema": schema},
            open("C:/Users/USER/AppData/Local/Temp/claude/s/111770776595/scratchpad/ev/index.pkl", "wb"))
print("rows", len(rows), "tokens", len(refs), "defined", len(defs))
