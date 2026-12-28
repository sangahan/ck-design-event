"""미션 문구 인자화({n}) + 숏컷 채우기 제안 (2026-12-28 규칙).

대상 이벤트의 미션 행(CustomEvent / CustomGroupEvent / EventTaskInfo)을 보고
1) 문구에 숫자로 박힌 요구치를 {n}(Requirement 값 리스트 0부터 번호)으로 바꾸고
2) 비어 있는 ShortcutId/ShortcutValue를 같은 Requirement 기존 행에서 찾아 채운다.

인자 번호 기준: RequirementData.Requirement.RequiredCountIndex(요구 카운트)와
GameDataParameterType의 RawValue 위치. 이벤트 전례 문구의 {k}와 교차 확인한다.

숏컷 우선순위
  A  같은 REQ + 같은 값 형태의 기존 행 (현행 EventData 우선, 없으면 zArchiveEventData)
  A' 값이 이벤트 ID인 REQ: 그 이벤트 ID를 ShortcutValue로 쓰는 기존 행의 숏컷
  B  같은 REQ 기존 행(값 형태 다름) 중 ShortcutValue가 비어 있는 숏컷
  C  RequirementData 기본 ShortcutId (값이 null인데 값이 필요한 Requirement_*·포커싱 숏컷은 제외)
  D  유사 REQ 전례 (SIMILAR 표) → 브리핑 '확인 권장'
  -  못 찾으면 비워 두고 '미기입'으로 보고 (지어내지 않는다)

usage: python mission_text_shortcut.py <dump_dir> <event_regex> <out.json> [--skip-desc REGEX] [--skip-sc REGEX]
  dump_dir: origin/develop의 EventData.toml, zArchiveEventData.toml, RequirementData.toml이 있는 폴더
  --skip-desc / --skip-sc: EventMissionId 정규식. 임시 REQ 행(신규 REQ 대기) 등 손대지 않을 행.
"""
import sys, re, json, tomllib, collections, argparse
sys.stdout.reconfigure(encoding="utf-8")

ap = argparse.ArgumentParser()
ap.add_argument("dump"); ap.add_argument("event_re"); ap.add_argument("out")
ap.add_argument("--skip-desc", default=None); ap.add_argument("--skip-sc", default=None)
a = ap.parse_args()
D = a.dump.rstrip("/") + "/"
EV = re.compile(a.event_re)
SKIP_D = re.compile(a.skip_desc) if a.skip_desc else None
SKIP_S = re.compile(a.skip_sc) if a.skip_sc else None

cur = tomllib.load(open(D + "EventData.toml", "rb"))
arc = tomllib.load(open(D + "zArchiveEventData.toml", "rb"))
REQ = {r["EnumName"]: r for r in tomllib.load(open(D + "RequirementData.toml", "rb"))["Requirement"]["rows"]}

SPEC = {  # toml 시트: (이벤트 ID 열, REQ 타입 열, REQ 값 열, 문구 열)
    "CustomEvent": ("Id", "EventMissionClearRequirementTypes", "EventMissionClearRequirementValues", "MissionDescription"),
    "CustomGroupEvent": ("Id", "EventMissionClearRequirementTypes", "EventMissionClearRequirementValues", "MissionDescription"),
    "EventTaskInfo": ("EventId", "RequirementTypes", "RequirementValues", "RequirementDescription"),
}
# 숫자 바로 뒤에 올 수 있는 단위 / 앞에 올 수 있는 말. 이 밖의 숫자(예: '1일차')는 바꾸지 않고 확인 대상으로 남긴다.
UNIT_AFTER = r"\s?(?:회|개|번|명|바퀴|레벨|대|칸|종|단계|마리|장|스테이지)"
WORD_BEFORE = r"(?:레벨|lv\.|Lv\.|LV\.)\s?"
# 유사 REQ (같은 REQ 전례·기본 숏컷이 없을 때만)
SIMILAR = {
    "Land_Clear": "Multiple_EpisodeGroups_Land_Clear",           # 아무 스테이지 클리어 = 월드탐험 아무 곳이나
    "Land_Clear_DifficultMode": "Multiple_EpisodeGroups_Land_Clear",
}
# 자기 이벤트 화면 안에서 진행하는 REQ: 값에 자기 이벤트 ID가 있으면 숏컷을 넣지 않는다.
NO_SC_TYPES = {"Attendance", "Attendance_SpecifiedPeriod"}

def split_vals(v):
    return [x.strip() for x in v.split(",")] if v else []

def pattern(vals):
    return ", ".join("#" if re.fullmatch(r"-?\d+", x) else x for x in vals)

def rows(doc):
    for sh, (ek, tk, vk, dk) in SPEC.items():
        for r in doc.get(sh, {}).get("rows", []):
            yield sh, r, r.get(ek, ""), r.get(tk, ""), r.get(vk, ""), (r.get(dk) or "")

# ---- 전례 수집 (대상 이벤트 제외) ----
prec_sc = collections.defaultdict(list)        # REQ -> [(prio, sid, sval, vals)]
sc_by_event = collections.Counter()            # 이벤트 ID(ShortcutValue) -> 숏컷
prec_idx = collections.defaultdict(collections.Counter)  # REQ -> {k} 사용 횟수
for prio, doc in ((0, cur), (1, arc)):
    for sh, r, eid, t, v, ds in rows(doc):
        sid, sval = r.get("ShortcutId", ""), r.get("ShortcutValue", "")
        if sid and sval.startswith("[이벤트"):
            sc_by_event[(sval, sid)] += 1
        if EV.search(eid) or "\n" in t:
            continue
        for k in re.findall(r"\{(\d+)\}", ds):
            prec_idx[t][int(k)] += 1
        if sid:
            prec_sc[t].append((prio, sid, sval, split_vals(v)))

def usable(c, vals):
    """전례 숏컷을 이 행에 쓸 수 있으면 (sid, sval)을 돌려준다.
    ShortcutValue가 비었거나, 전례 행 자기 요구값 안의 값이면(같은 자리 값으로 바꿔 씀) 사용.
    요구값과 무관한 특정 대상(예: 지난 한정뽑기 [퍼플한정뽑기])을 가리키면 쓰지 않는다."""
    prio, sid, sval, pv = c
    if not sval:
        return sid, ""
    if sval in pv:
        i = pv.index(sval)
        if i < len(vals) and vals[i] not in ("", "null"):
            return sid, vals[i]
    return None

def find_shortcut(t, vals, eid):
    pat = pattern(vals)
    cands = prec_sc.get(t, [])
    ev_ref = [x for x in vals if x.startswith("[이벤트") and x != eid]
    # A' 값 안의 이벤트 ID로 쓰는 숏컷
    for x in vals:
        if x.startswith("[이벤트") and x != eid:
            hit = [(n, sid) for (sv, sid), n in sc_by_event.items() if sv == x]
            if hit:
                return "A'", max(hit)[1], x, f"{x}를 ShortcutValue로 쓰는 기존 숏컷"
    # A 같은 값 형태
    same = [(c[0], usable(c, vals)) for c in cands if pattern(c[3]) == pat and not ev_ref]
    same = [x for x in same if x[1]]
    if same:
        prio = min(p for p, _ in same)
        (sid, sval), n = collections.Counter(u for p, u in same if p == prio).most_common(1)[0]
        return "A", sid, sval, f"같은 REQ·값 형태 기존 {n}행 ({'EventData' if prio == 0 else 'zArchive'})"
    # 이벤트를 가리키는 REQ인데 그 이벤트용 숏컷이 없으면 일반 이벤트 화면 숏컷(+이벤트 ID)
    if ev_ref:
        n = sum(cnt for (sv, sid), cnt in sc_by_event.items() if sid == "[숏컷_이벤트화면]")
        return "E", "[숏컷_이벤트화면]", ev_ref[0], f"{ev_ref[0]} 전용 숏컷 없음 → 일반 이벤트 화면 숏컷 (기존 {n}행이 이벤트 ID를 값으로 사용)"
    # B 값 형태 달라도 ShortcutValue가 빈 숏컷
    empt = [c for c in cands if not c[2]]
    if empt:
        prio = min(c[0] for c in empt)
        cnt = collections.Counter(c[1] for c in empt if c[0] == prio)
        sid, n = cnt.most_common(1)[0]
        return "B", sid, "", f"같은 REQ 기존 {n}행, 값 형태 다름 (ShortcutValue 없음)"
    # C RequirementData 기본
    rq = REQ.get(t, {})
    sid = rq.get("ShortcutId")
    if sid:
        needs_val = ("Requirement_" in sid or "포커싱" in sid)
        if not (needs_val and "null" in vals):
            return "C", sid, "", "RequirementData 기본 숏컷 (이벤트 전례 없음)"
    # D 유사 REQ
    if t in SIMILAR:
        sub = SIMILAR[t]
        c2 = [c for c in prec_sc.get(sub, []) if not c[2]]
        if c2:
            prio = min(c[0] for c in c2)
            sid, n = collections.Counter(c[1] for c in c2 if c[0] == prio).most_common(1)[0]
            return "D", sid, "", f"유사 REQ {sub} 기존 {n}행"
    return None

changes, review = [], []
for sh, r, eid, t, v, ds in rows(cur):
    if not EV.search(eid):
        continue
    mid = r.get("EventMissionId", "")
    if "\n" in t:
        continue
    vals = split_vals(v)
    rq = REQ.get(t, {})
    # ---- 1) 문구 인자화 ----
    if ds and not (SKIP_D and SKIP_D.search(mid)):
        ptypes = [x.strip() for x in (rq.get("GameDataParameterType") or "").split(",")]
        cidx = rq.get("RequiredCountIndex")
        order = []
        if cidx not in (None, ""):
            order.append(int(cidx))
        order += [i for i, p in enumerate(ptypes) if p == "RawValue" and i not in order]
        new = ds
        notes = []
        for i in order:
            if i >= len(vals) or not re.fullmatch(r"-?\d+", vals[i]) or f"{{{i}}}" in new:
                continue
            num = re.escape(vals[i])
            hits = [m for m in re.finditer(rf"(?<![\d{{]){num}(?![\d}}])", new)
                    if re.match(UNIT_AFTER, new[m.end():]) or re.search(WORD_BEFORE + "$", new[:m.start()])]
            any_hits = list(re.finditer(rf"(?<![\d{{]){num}(?![\d}}])", new))
            if len(hits) == 1:
                m = hits[0]
                new = new[:m.start()] + f"{{{i}}}" + new[m.end():]
                if prec_idx[t] and i == (int(cidx) if cidx not in (None, "") else -1) and i not in prec_idx[t]:
                    notes.append(f"전례 문구는 {sorted(prec_idx[t])} 사용")
            elif any_hits:
                review.append({"sheet": sh, "mid": mid, "col": "desc", "req": t, "values": v, "desc": ds,
                               "why": f"값 {vals[i]}(인자 {i})가 문구에 있으나 단위가 요구치로 보이지 않거나 여러 번 나옴 → 그대로 둠"})
        if new != ds:
            changes.append({"sheet": sh, "mid": mid, "col": SPEC[sh][3], "old": ds, "new": new, "req": t,
                            "values": v, "kind": "desc", "note": f"RequiredCountIndex={cidx}" + ("; " + "; ".join(notes) if notes else "")})
    # ---- 2) 숏컷 ----
    if r.get("ShortcutId") or t in NO_SC_TYPES or (SKIP_S and SKIP_S.search(mid)):
        continue
    if eid in vals:  # 자기 이벤트 화면 안 미션 (예: 코인 누적, 보드게임 완주 보상, 미션 n개 완료)
        continue
    got = find_shortcut(t, vals, eid)
    if got:
        tier, sid, sval, why = got
        changes.append({"sheet": sh, "mid": mid, "col": "ShortcutId", "old": "", "new": sid, "req": t, "values": v,
                        "kind": "sc", "tier": tier, "note": why})
        if sval:
            changes.append({"sheet": sh, "mid": mid, "col": "ShortcutValue", "old": r.get("ShortcutValue", ""), "new": sval,
                            "req": t, "values": v, "kind": "sc", "tier": tier, "note": why})
    else:
        review.append({"sheet": sh, "mid": mid, "col": "ShortcutId", "req": t, "values": v, "desc": ds,
                       "why": "같은/유사 REQ 전례와 RequirementData 기본 숏컷이 없음 → 비워 둠"})

json.dump({"changes": changes, "review": review}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for c in changes:
    print(f'{c["kind"]:4} {c.get("tier",""):2} {c["mid"]} {c["col"]}: {c["old"]!r} -> {c["new"]!r}  ({c["note"]})')
print("--- review")
for x in review:
    print(x["mid"], x["col"], x["req"], x["values"], "|", x["why"])
print(len(changes), "changes,", len(review), "review")
