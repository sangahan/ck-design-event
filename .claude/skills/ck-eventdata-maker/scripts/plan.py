"""Build the Neon dummy-data plan from existing rows (read-only on repo).
Writes plan.json (append + modify ops) and prints a report.
"""
import sys, pickle, re, json
from collections import defaultdict, OrderedDict, Counter
sys.stdout.reconfigure(encoding="utf-8")
EV = "C:/Users/USER/AppData/Local/Temp/claude/s/111770776595/scratchpad/ev/"
D = pickle.load(open(EV + "index.pkl", "rb"))
defs, refs, rows, schema = D["defs"], D["refs"], D["rows"], D["schema"]
TOK = re.compile(r"\[[^\[\]\n]+\]")
ALIAS = re.compile(r"##[^#\n]+##")
norm = lambda s: re.sub(r"\s+", "", s)

OWNER_COLS = ["Id", "EventId", "EventDataId", "ShopId", "GroupId", "ContentsId", "ItemDataId",
              "ItemIds", "ItemId", "SplitBinaryName", "RewardMailId"]

# ---------------- substitution sets ----------------
SUB6 = dict(
    token=[("5주년", "6주년"), ("5thAnniversary", "6thAnniversary"), ("apt1_", "neon1_"),
           ("기간제_apt", "기간제_neon"), ("2025", "2026"), ("캔디애플맛쿠키", "타임쉐도우쿠키"), ("캔디애플", "타임쉐도우")],
    text=[("5주년", "6주년"), ("청사과 코인", "6주년 기념 주화"), ("청사과코인", "6주년 기념 주화"),
          ("캔디애플맛 쿠키", "타임쉐도우 쿠키"), ("캔디애플", "타임쉐도우"), ("2025", "2026"), ("5년 동안", "6년 동안")],
    res=[("apt_5th_", "neon_6th_"), ("apt_daily_attendance", "neon_daily_attendance"), ("apt_collect_item_01", "neon_collect_item_01")],
    alias={"##apt1_start_after_30m##": "##neon1_start_after_30m##", "##apt1_start##": "##neon1_start##",
           "##blue2_end##": "##otl1_end##", "##apt2_end##": "##otl1_end##"},
)
def pass_subs(key, name):
    return dict(
        token=[("이벤트패스_무한생존", f"이벤트패스_{key}"), ("이벤트패스_슈가파우더", f"이벤트패스_{key}"),
               ("무한생존미니패스포인트", f"{key}패스포인트"), ("슈가파우더패스포인트", f"{key}패스포인트"),
               ("메일_무한생존미니패스", f"메일_{key}패스"), ("duck1_", "neon1_")],
        text=[("무한미니패스", name), ("무한생존 미니패스", name)],
        res=[("duck_survivors_event_pass_level_icon_point", "neon_mini_pass_level_icon_point"),
             ("duck_survivors_event_pass", "beginner_mini_pass" if key == "신규" else "return_mini_pass")],
        alias={"##duck1_start_after_30m##": "##neon1_start_after_30m##", "##duck2_end##": "##otl1_end##"},
    )
SUB_NEW, SUB_RET = pass_subs("신규", "새싹 패스"), pass_subs("복귀", "웰컴백 패스")
SUB_GIFT = dict(token=[("이벤트_섬꾸미기_부쉐엘", "이벤트_6주년_선물상자쌓기"), ("love1_섬꾸미기_부쉐엘", "neon1_6주년_선물상자쌓기")],
                text=[("아일랜드 스탬프 랠리", "6주년 선물상자 쌓기")], res=[("love_island_stamp", "neon_6th_anniversary_cake")],
                alias={"##love1_start_after_30m##": "##neon1_start_after_30m##", "##love2_end##": "##otl1_end##"})
SUB_HOUSE = dict(token=[("이벤트_호감도참여유도_010", "이벤트_하우징_01"), ("meow1_호감도참여유도_010", "neon1_하우징_01")],
                 text=[], res=[("meow_cookie_talk_boosting_event", "neon_housing_guide")],
                 alias={"##meow1_start_after_30m##": "##neon1_start_after_30m##"})

LOOT_TOK = [("이벤트_가챠_전리품_06", "이벤트_빛의탐험_세인트솔트"), ("전리품용활동포인트06", "전리품용활동포인트07"), ("home1_", "neon1_"),
            ("보상_전리품이벤트06_하급전리품", "보상_빛의탐험_세인트솔트_일반전리품"), ("보상_전리품이벤트06_중급전리품", "보상_빛의탐험_세인트솔트_고급전리품")]
_LOOT_COMMON = dict(text=[("지하명왕 쿠키의\\n전리품 대작전", "빛의 탐험"), ("지하명왕 쿠키의 전리품 대작전", "빛의 탐험"),
                          ("정화 포인트를 사용하여 밀려오는 적들을 정화하고 전리품을 획득해보세요!", "탐험 포인트로 어둠 속 길을 밝히고 전리품을 획득해보세요!"),
                          ("정화포인트를 사용하여 밀려오는 적들을 정화하고 전리품을 획득해보세요!", "탐험 포인트로 어둠 속 길을 밝히고 전리품을 획득해보세요!"),
                          ("정화 포인트", "탐험 포인트"), ("정화포인트", "탐험 포인트")],
                    res=[], alias={"##home1_start_after_30m##": "##neon1_start_after_30m##", "##home2_end##": "##neon2_end##"})
SUB_LOOT = dict(token=LOOT_TOK + [("보상_전리품이벤트06_상급전리품", "보상_빛의탐험_세인트솔트_희귀전리품")], **_LOOT_COMMON)
SUB_LOOT_LEG = dict(token=LOOT_TOK + [("보상_전리품이벤트06_상급전리품", "보상_빛의탐험_세인트솔트_전설전리품")], **_LOOT_COMMON)

EE = ("EventData", "EventInfo"); ES = ("EventData", "EventSchedule"); CE = ("EventData", "CustomEvent")
PI = ("EventData", "EventPassInfo"); PM = ("EventData", "EventPassMission")
MEOW_PASS_MISSIONS = ["01", "02"] + [f"{i:02d}" for i in range(20, 35)]

# (source token, allowed sheets or None, subs, row filter or None)
SOURCES = [
    # ---- shared items / rewards (A) ----
    ("[5주년_이벤트코인]", {("ItemData", "Item")}, SUB6, None),
    ("[수집아이템_캔디애플스킨_5주년]", {("ItemData", "Item")}, SUB6, None),
    ("[5주년_주사위]", {("ItemData", "Item")}, SUB6, None),
    ("[5주년_주사위_무료]", {("ItemData", "Item"), ("ItemData", "ChargeableItemAttributes")}, SUB6, None),
    ("[5주년_룰렛돌리기토큰]", {("ItemData", "Item"), ("ItemData", "ChargeableItemAttributes")}, SUB6, None),
    ("[쿠키커터_확률업_5주년]", {("ItemData", "Item"), ("ItemData", "ItemExpire")}, SUB6, None),
    ("[확정포인트_확률업_5주년]", {("ItemData", "Item")}, SUB6, None),
    ("[납품권_이벤트_5주년_기간제_apt]", {("ItemData", "Item"), ("ItemData", "ItemExpire"), ("TradingData", "TrainEventDeliveryTicket")}, SUB6, None),
    ("[보상핫타임_5주년_쿠키하우스생산속도가속]", {("HotTimeData", "RewardHotTime")}, SUB6, None),
    ("[핫타임_5주년_5주년코인획득량증가]", {("HotTimeData", "OperationHotTime")}, SUB6, None),
    ("[5주년_행운주사위_완주보상]", {("RewardData", "RandomReward")}, SUB6, None),
    # ---- 6th anniversary events ----
    ("[이벤트_출석_5주년1차]", None, SUB6, None),                                   # a
    ("[이벤트_5주년_페스티벌_홀]", {EE, ES, ("EventData", "EventDialog"), ("EventData", "AnniversaryHallNpcInfo")}, SUB6,
     lambda f, s, r: "열기구" not in r.get("TargetEventName", "")),                 # b (no balloon)
    ("[컨텐츠_5주년_페스티벌_홀]", {("ContentsUnlockData", "ContentsUnlock")}, SUB6, None),
    ("[이벤트_5주년_코인모으기]", None, SUB6, None),                                 # c
    ("[이벤트_5주년_주사위]", None, SUB6, None),                                     # d
    ("[이벤트_5주년_룰렛]", None, SUB6, None),                                       # e
    ("[이벤트상점_5주년_페스티벌]", {("ItemShopData", "ItemShopManagement"), ("ItemShopData", "ItemShopSlot")}, SUB6,
     lambda f, s, r: not r.get("ShopSlotItemPoolId", "").endswith("SlotReward_13]")),  # f (balloon slot 13 dropped)
    ("[분할_ShopSlotItem_이벤트상점_5주년_페스티벌]", {("ItemShopData", "ShopSlotItem")}, SUB6,
     lambda f, s, r: "열기구" not in r.get("RewardId", "")),
    ("[이벤트뽑기_5주년_프리미엄_확률업]", None, SUB6, None),                        # g
    ("[이벤트_5주년_타이틀조각모음]", None, SUB6, None),                             # h
    ("[이벤트_5주년_비스킷_대장간]", None, SUB6, None),                              # j
    ("[이벤트_5주년_추억회상]", None, SUB6, None),                                   # k
    # ---- (i) gift box stacking: stamp structure ----
    ("[이벤트_섬꾸미기_부쉐엘]", {EE, ES, CE}, SUB_GIFT, None),
    # ---- (n) housing guide: cookie-talk guide structure (all-clear + 5 missions) ----
    ("[이벤트_호감도참여유도_010]", {EE, ES, CE}, SUB_HOUSE,
     lambda f, s, r: s != "CustomEvent" or r.get("Order") in ("1", "2", "3", "4", "5", "6")),
    # ---- (o) light exploration: RoadGacha type absent -> latest gauge-gacha loot event (지하명왕 전리품_06) ----
    ("[이벤트_가챠_전리품_06]", {EE, ES, CE, ("EventData", "EventTaskInfo"), ("EventGachaData", "EventGachaInfo"),
                               ("EventGachaData", "GaugeGachaEvent")}, SUB_LOOT, None),
    ("[전리품용활동포인트06]", {("ItemData", "Item")}, SUB_LOOT, None),
    ("[보상_전리품이벤트06_하급전리품]", {("RewardData", "RandomReward")}, SUB_LOOT, None),
    ("[보상_전리품이벤트06_중급전리품]", {("RewardData", "RandomReward")}, SUB_LOOT, None),
    ("[보상_전리품이벤트06_상급전리품]", {("RewardData", "RandomReward")}, SUB_LOOT, None),
    ("[보상_전리품이벤트06_상급전리품]", {("RewardData", "RandomReward")}, SUB_LOOT_LEG, None),
]
for key, sub in (("신규", SUB_NEW), ("복귀", SUB_RET)):   # (l)(m) passes
    SOURCES += [
        ("[이벤트_이벤트패스_무한생존]", {EE, ES, PI, PM}, sub, None),
        ("[무한생존미니패스포인트]", {("ItemData", "Item")}, sub, None),
        ("[메일_무한생존미니패스_기본보상]", {("MailData", "RewardMail")}, sub, None),
        ("[메일_무한생존미니패스_패스보상]", {("MailData", "RewardMail")}, sub, None),
        ("[메일_무한생존미니패스_보너스코인]", {("MailData", "RewardMail")}, sub, None),
        ("[이벤트_이벤트패스_슈가파우더]", {CE}, sub,
         lambda f, s, r: r.get("EventMissionId", "").rsplit("_", 1)[-1].rstrip("]") in MEOW_PASS_MISSIONS),
    ]

# tokens replaced everywhere in new rows (B placeholders / not applicable)
REPLACE_TOKENS = {
    "[뽑기재화_숙명쿠키뽑기_기간제_apt]": "[뽑기재화_운명쿠키뽑기_기간제_meow]",
    "[뽑기재화_숙명쿠키뽑기_기간제_duck]": "[뽑기재화_운명쿠키뽑기_기간제_meow]",
    "[뽑기재화_운명쿠키뽑기_기간제_love]": "[뽑기재화_운명쿠키뽑기_기간제_meow]",
    "[무한생존_시즌01_코인]": "[크리스탈]",
}
DROP_LIST_TOKENS = {"[5주년_열기구_즉시완료아이템]"}   # balloon dropped: remove from lists

# ---------------- definitions ----------------
old_defined = set(defs)
for (f, s, r), row in rows.items():
    for c in OWNER_COLS + ["GroupID"]:
        v = row.get(c)
        if isinstance(v, str) and TOK.fullmatch(norm(v)):
            old_defined.add(norm(v))

def apply_subs(t, subs):
    for a, b in subs:
        t = t.replace(a, b)
    return t

# ---------------- collect source rows ----------------
plan, used_src = [], set()
for src, allow, sub, filt in SOURCES:
    hits, seen = [], set()
    for f, s, c, r in refs.get(src, []):
        if c not in OWNER_COLS or (f, s, r) in seen or f.startswith("zArchive"):
            continue
        if allow is not None and (f, s) not in allow:
            continue
        row = rows[(f, s, r)]
        if norm(row.get(c, "")) != src or (filt and not filt(f, s, row)):
            continue
        seen.add((f, s, r))
        hits.append((f, s, r, c))
    hits.sort(key=lambda h: (h[0], h[1], h[2]))
    for f, s, r, c in hits:
        plan.append(dict(src=src, sub=sub, file=f, sheet=s, rec=r, owner=c, src_row=rows[(f, s, r)]))
        used_src.add((f, s, r))

src_keys = {(p["file"], p["sheet"], p["rec"]) for p in plan}
new_defined = set()
for p in plan:
    sch = schema[(p["file"], p["sheet"])]
    for c, v in p["src_row"].items():
        if c in OWNER_COLS or "KEY" in sch.get(c, "").upper() or c in ("EventMissionId", "DialogId", "PieceID", "ShopSlotId"):
            for tok in TOK.findall(v):
                new_defined.add(apply_subs(norm(tok), p["sub"]["token"]))

placeholders, unknown_alias, res_changed = defaultdict(set), defaultdict(set), defaultdict(set)

def convert(v, ctype, where, sub):
    def tok_repl(m):
        old = norm(m.group(0))
        if old in REPLACE_TOKENS:
            placeholders[f"{old} -> {REPLACE_TOKENS[old]}"].add(where)
            return REPLACE_TOKENS[old]
        new = apply_subs(old, sub["token"])
        if new == old:
            return m.group(0)
        if new in new_defined or new in old_defined:
            return new
        outside = [x for x in refs.get(old, []) if (x[0], x[1], x[3]) not in src_keys]
        if old not in old_defined and not outside:
            return new                      # identity-only id (mission id, pool id ...)
        placeholders[old].add(where)        # referenced entity with no 6th version: keep old
        return m.group(0)
    out = TOK.sub(tok_repl, v)
    def al(m):
        a = m.group(0)
        if a in sub["alias"]:
            return sub["alias"][a]
        if re.search(r"##(apt|blue|duck|love|meow)\d", a):
            unknown_alias[a].add(where)
        return a
    out = ALIAS.sub(al, out)
    if "TString" in ctype:
        parts = re.split(r"(\[[^\[\]\n]+\])", out)
        for i in range(0, len(parts), 2):
            parts[i] = apply_subs(parts[i], sub["text"])
        out = "".join(parts)
    elif not TOK.search(out) and not ALIAS.search(out):
        o2 = apply_subs(out, sub["res"])
        if o2 != out:
            res_changed[o2].add(where)
        out = o2
    return out

for p in plan:
    sch = schema[(p["file"], p["sheet"])]
    nr = {}
    for c, v in p["src_row"].items():
        if c == "ImageTitleString":          # 2025 title names: keep as-is (2026 titles needed)
            nr[c] = v
            continue
        nr[c] = convert(v, sch.get(c, ""), f'{p["file"]}.{p["sheet"]}.{c}', p["sub"])
        if c == "VersionName" and v in ("apt1", "apt2", "blue1", "blue2", "duck1", "love1", "meow1"):
            nr[c] = "neon1"
    for c, v in list(nr.items()):         # drop balloon item from list columns
        if any(t in v for t in DROP_LIST_TOKENS):
            parts = [x.strip() for x in v.split(",") if norm(x) not in DROP_LIST_TOKENS]
            nr[c] = ", ".join(parts)
    p["new_row"] = nr

# ---------------- per-event overrides ----------------
def rows_of(sheet, **kv):
    return [p for p in plan if p["sheet"] == sheet and all(norm(p["new_row"].get(k, "")) == v for k, v in kv.items())]

def ov(sheet, updates, **kv):
    hit = rows_of(sheet, **kv)
    assert hit, (sheet, kv)
    for p in hit:
        p["new_row"].update(updates)

# (a) attendance: 2027 weekends (Fri 00 ~ Mon 00)
for i, (d1, d2, name) in enumerate([("2027011500", "2027011800", "1월 15일~1월 17일"), ("2027012200", "2027012500", "1월 22일~1월 24일"),
                                    ("2027012900", "2027020100", "1월 29일~1월 31일"), ("2027020500", "2027020800", "2월 5일~2월 7일")], 1):
    ov("CustomEvent", {"EventMissionClearRequirementValues": f"{d1}, {d2}", "Name": name}, EventMissionId=f"[이벤트_출석_6주년1차_{i:02d}]")
# (b) hall: no balloon -> CustomEvent (4th anniversary hall precedent)
ov("EventInfo", {"EventType": "CustomEvent"}, Id="[이벤트_6주년_페스티벌_홀]")
ov("EventDialog", {"CookieID": "[청사과요정쿠키NPC]", "RandomEventDialog": "6주년 선물상자 쌓기,\\n오늘도 잊지 않으셨죠~?"},
   DialogId="[이벤트_6주년_페스티벌_홀_대사_08]")
# items: texts
ov("Item", {"Name": "6주년 기념 주화", "Description": "6주년 페스티벌에 참여하는 쿠키들에게 나눠주는 6주년 기념 주화. 곰젤리 마을에서 열리는 6주년 페스티벌에서 사용할 수 있다. 이 주화로 다양한 이벤트와 보상을 잔뜩 누려보자!"},
   Id="[6주년_이벤트코인]")
ov("Item", {"Name": "타임쉐도우 쿠키의 6주년 수집품", "NameForMultiline": "타임쉐도우 쿠키의 6주년 수집품", "ShopNameForMultiline": "타임쉐도우 쿠키의 6주년 수집품",
            "Description": "타임쉐도우 쿠키가 6주년 페스티벌을 위해 특별히 준비한 수집품. 4개를 모으면 타임쉐도우 쿠키의 페스티벌 스킨을 살 수 있을 것 같다!"},
   Id="[수집아이템_타임쉐도우스킨_6주년]")
ov("Item", {"Description": "지금까지 끈기 있게 달려왔네요. 6년 동안 다 같이 모험할 수 있어서 기뻤어요~ 데굴데굴 주사위를 굴리고 게임보드 위를 신나게 달려봐요. 또 함께 새로운 모험을 떠나는 거예요!"},
   Id="[6주년_주사위]")
# (f) shop: start Monday before neon1, renumber slots after dropped slot 13, new ShopSlotItem ids
ov("ItemShopManagement", {"StartDate": "2027-01-11 00:00:00"}, ShopId="[이벤트상점_6주년_페스티벌]")
for p in rows_of("ItemShopSlot", ShopId="[이벤트상점_6주년_페스티벌]"):
    n = int(p["new_row"]["SlotNumber"])
    if n > 13:
        p["new_row"]["SlotNumber"] = str(n - 1)
mx = max(int(m.group(1)) for t in refs for m in [re.fullmatch(r"\[ShopSlotItem_(\d+)\]", t)] if m)
for i, p in enumerate(rows_of("ShopSlotItem", SplitBinaryName="[분할_ShopSlotItem_이벤트상점_6주년_페스티벌]"), 1):
    p["new_row"]["ShopSlotItemId"] = f"[ShopSlotItem_{mx + i}]"
# (i) gift box: 10 stamp missions + floor rewards every 2 stamps (5 floors)
for p in plan:
    if p["src"] == "[이벤트_섬꾸미기_부쉐엘]" and p["sheet"] == "EventInfo":
        p["new_row"].update({"EventCategoryId": "[n주년 이벤트]", "EventCategoryName": "쿠키런: 킹덤 6주년!",
                             "Name": "6주년 선물상자 쌓기", "NameForMultiline": "6주년 선물상자 쌓기",
                             "EventSummary": "미션을 완료하고 스탬프를 모아 6주년 선물상자를 쌓아보세요!",
                             "EventDescription": "미션을 완료하고 스탬프를 모아 6주년 선물상자를 쌓아보세요!"})
gift = [p for p in plan if p["src"] == "[이벤트_섬꾸미기_부쉐엘]" and p["sheet"] == "CustomEvent"]
floor_rows = [p for p in gift if p["new_row"]["EventMissionClearRequirementTypes"] == "ClearCount_EventMission"
              and "6주년_선물상자쌓기]" in p["new_row"]["EventMissionClearRequirementValues"]]
# spec: floors (every 2 stamps) only raise the daily coin; the only pamphlet reward is the all-clear deco (10 stamps / 5 floors)
floor_rows[0]["new_row"].update({"EventMissionId": "[이벤트_6주년_선물상자쌓기_11]", "Order": "11",
                                 "EventMissionClearRequirementValues": "[이벤트_6주년_선물상자쌓기], 10",
                                 "IsKeyReward": "1", "RewardIds": "[데코_2주년케이크들개탑]", "RewardQuantities": "1"})
for p in floor_rows[1:]:
    plan.remove(p)
for p in plan:
    if p["src"] == "[이벤트_섬꾸미기_부쉐엘]" and p["sheet"] == "EventInfo":
        p["new_row"].update({"EventBGM": "event:/music/common/bgm_eventhall_5th_anniversary_festival",
                             "NavigationShortcutIds": "[숏컷_n주년페스티벌_이벤트홀화면]", "NavigationShortcutValues": "[이벤트_6주년_페스티벌_홀]"})
# (i)+(b) daily coin bubble: 3rd/4th anniversary hall precedent (hall CustomEvent, Attendance daily mission, coin 100)
#   user decision 2026-12-07: fixed daily attendance reward, one row only (no floor bonus)
tmpl_key = next(k for k, r in rows.items() if k[0] == "EventData" and k[1] == "CustomEvent" and norm(r.get("EventMissionId", "")) == "[이벤트_5주년_코인모으기_01]")
HALL = "[이벤트_6주년_페스티벌_홀]"
NL, BS = chr(10), chr(92)
for k in range(1):
    nr = {"Id": HALL, "SplitBinaryName": HALL, "IsSequence": "0", "EventMissionId": f"[이벤트_6주년_페스티벌_홀_{k + 1:02d}]", "Order": str(k + 1),
          "EventMissionClearRequirementTypes": "Attendance" if k == 0 else "Attendance, ClearCount_EventMission",
          "EventMissionClearRequirementValues": "1" if k == 0 else NL.join(["1", f"[이벤트_6주년_선물상자쌓기], {2 * k}"]),
          "ClearRequirementIsFromNows": "1" if k == 0 else NL.join(["1", "0"]),
          "isRepeatable": "0", "isDailyMission": "1", "DoNotAutoClearDailyMission": "1", "DoNotCountForClearRequirement": "0",
          "MissionDescription": "6주년 페스티벌" + BS + "n즐기러 가기" if k == 0 else f"선물상자 {k}층 달성 보너스",
          "IsKeyReward": "0", "PrefabIndex": "0", "RewardIds": "[6주년_이벤트코인]", "RewardQuantities": "100", "StoreGachaHistory": "0",
          "ShortcutId": "[숏컷_n주년페스티벌_이벤트홀화면]", "ShortcutValue": HALL}
    plan.append(dict(src="[이벤트_5주년_코인모으기]", sub=None, file="EventData", sheet="CustomEvent", rec=tmpl_key[2], owner="Id",
                     src_row=rows[tmpl_key], new_row=nr, label0="(b) 6주년 페스티벌 홀 · 일일 출석 주화"))
# (j) BeascuitAttribute: new SixthAnniversary row (4th->5th precedent added a row; 5th row stays untouched)
bk = next(k for k, r in rows.items() if k[0] == "BeascuitData" and k[1] == "BeascuitAttribute" and r.get("AcquirementType") == "FifthAnniversary")
nb = dict(rows[bk]); nb.update({"AcquirementType": "SixthAnniversary", "AnotherResetCostItemIds": "[6주년_이벤트코인]", "AnotherSpecialResetCostItemIds": "[6주년_이벤트코인]",
                                "AnotherResetStartDate": "##neon1_start_after_30m##", "AnotherResetEndDate": "##otl1_end##",
                                "AnotherResetShortcutValue": "[이벤트_6주년_비스킷_대장간]"})
plan.append(dict(src="[이벤트_5주년_비스킷_대장간]", sub=None, file="BeascuitData", sheet="BeascuitAttribute", rec=bk[2], owner="AcquirementType",
                 src_row=rows[bk], new_row=nb, label0="(j) 6주년 비스킷 대장간"))
# (n) housing guide
for p in plan:
    if p["src"] == "[이벤트_호감도참여유도_010]":
        nr = p["new_row"]
        if p["sheet"] == "EventInfo":
            nr.update({"Name": "쿠키 하우스 이용 가이드", "NameForMultiline": "쿠키 하우스\\n이용 가이드",
                       "EventSummary": "미션을 완료해 쿠키 하우스를 익히고, 특별한 보상도 받아가세요!",
                       "EventDescription": "미션을 완료해 쿠키 하우스를 익히고, 특별한 보상도 받아가세요!"})
        if p["sheet"] == "CustomEvent" and nr.get("Order") == "1":
            nr["EventMissionClearRequirementValues"] = "[이벤트_하우징_01], 5"
# (l)(m) passes
for key, name, passive, trig in (("신규", "새싹 패스", "[보상핫타임_초보자_현상수배획득량증가]", {"HideConditionType": "NewUser", "HideConditionValue": "null"}),
                                 ("복귀", "웰컴백 패스", "[보상핫타임_복귀퀘_생산품재료가속]",
                                  {"EventTriggerRequirementTypes": "Logout_Day_Count_UserState", "EventTriggerRequirementValues": "45",
                                   "HideConditionType": "ReturnUser", "HideConditionValue": "null"})):
    ev = f"[이벤트_이벤트패스_{key}]"
    ov("EventInfo", dict({"Name": name, "NameForMultiline": name}, **trig), Id=ev)
    ms = [p for p in plan if p["sheet"] == "CustomEvent" and norm(p["new_row"].get("Id", "")) == ev]
    for i, p in enumerate(ms, 1):
        p["new_row"].update({"EventMissionId": f"[이벤트_이벤트패스_{key}_{i:02d}]", "Order": str(i)})
    pm = [p for p in plan if p["sheet"] == "EventPassMission" and norm(p["new_row"].get("Id", "")) == ev
          and p["new_row"]["MissionRewardType"] == "PassReward" and p["new_row"]["Index"] == "1"]
    for p in pm:
        p["new_row"].update({"RewardIds": passive, "RewardQuantities": "1"})
    ov("Item", {"Name": f"{name} 미션 포인트", "NameForMultiline": f"{name} 미션 포인트", "ShopNameForMultiline": f"{name} 미션 포인트",
                "Description": f"{name}의 다양한 미션을 완수하면 얻을 수 있는 포인트. 잔뜩 모아서 단계별 보상을 얻어보자!"}, Id=f"[{key}패스포인트]")

# ---------------- event texts from the text review sheet (texts.py) ----------------
sys.path.insert(0, EV)
from texts import TEXTS, UNAPPLIED
TEXT_LOG = []
TEXT_PH = re.compile(r"000|수식어|설명설명|청사과")
for label, where, srccol, f, s, match, sets, note in TEXTS:
    hit = [p for p in plan if p["file"] == f and p["sheet"] == s and all(norm(p["new_row"].get(k, "")) == norm(v) for k, v in match.items())]
    assert len(hit) == 1, (where, f, s, match, len(hit))
    p = hit[0]
    for c, v in sets.items():
        old = p["new_row"].get(c, "")
        if old != v:
            p["new_row"][c] = v
        TEXT_LOG.append(dict(label=label, where=where, src=srccol, file=f, sheet=s, key=next(iter(match.values())), col=c, old=old, new=v,
                             changed=old != v, note=note or ""))
        if TEXT_PH.search(v):
            p.setdefault("text_pink", {})[c] = f"문구 미확정 → {note or '스토리 확정 문구로 교체'}"

# ---------------- modify existing rows (annual shared rows) ----------------
MODIFY = [
    dict(file="AdvertisementData", sheet="Advertisement", match={"Id": "[광고_3주년_룰렛돌리기토큰]"},
         set={"RewardIds": "[6주년_룰렛돌리기토큰]"}),
    dict(file="ReservedIdData", sheet="ReservedIdForClient", match={"Type": "EventDeliveryTicket"},
         set={"ID": "[납품권_이벤트_6주년_기간제_neon]"}),
    dict(file="ContentsUnlockData", sheet="ContentsUnlock", match={"ContentsId": "[컨텐츠_이벤트_비스킷대장간]"},
         set={"VersionName": "neon1", "UnlockRequirementValues": "[이벤트_6주년_비스킷_대장간], 5",
              "VersionStartDate": "##neon1_start_after_30m##", "VersionEndDate": "##otl1_end##"}),
]
for m in MODIFY:
    hit = [row for (f, s, r), row in rows.items() if f == m["file"] and s == m["sheet"]
           and all(norm(row.get(k, "")) == norm(v) for k, v in m["match"].items())]
    assert len(hit) == 1, m
    m["old"] = {k: hit[0].get(k, "") for k in m["set"]}

# ---------------- checks ----------------
problems = []
newkeys = defaultdict(list)
for p in plan:
    sch = schema[(p["file"], p["sheet"])]
    for c, t in sch.items():
        if t.upper().split(";")[1:] and ("KEY" in t.upper().split(";")[1:] or "UNIQUE" in t.upper().split(";")[1:]):
            v = norm(p["new_row"].get(c, ""))
            if v:
                newkeys[(p["file"], p["sheet"], c)].append(v)
for (f, s, c), vals in newkeys.items():
    existing = {norm(r.get(c, "")) for (ff, ss, _), r in rows.items() if ff == f and ss == s}
    for v, n in Counter(vals).items():
        if n > 1:
            problems.append(f"dup new key {f}.{s}.{c} {v} x{n}")
        if v in existing:
            problems.append(f"key exists {f}.{s}.{c} {v}")
for p in plan:
    for c, v in p["new_row"].items():
        if re.search(r"5주년|apt1|blue2|캔디애플|duck1|love1|meow1", v) and c not in ("ImageTitleString",):
            problems.append(f"leftover {p['file']}.{p['sheet']}.{c}: {v[:80]}")

json.dump({"append": [{k: p[k] for k in ("src", "file", "sheet", "rec", "owner", "src_row", "new_row")} for p in plan],
           "modify": MODIFY}, open(EV + "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("rows:", len(plan))
for k, n in sorted(Counter((p["file"], p["sheet"]) for p in plan).items()):
    print("  ", k, n)
print("\n## placeholders")
for t, w in sorted(placeholders.items()):
    print(" ", t, "|", ", ".join(sorted(w))[:140])
print("\n## unknown alias", dict(unknown_alias))
print("\n## problems")
for x in sorted(set(problems)):
    print(" ", x)
print("\n## resource keys changed:", len(res_changed))
for k in sorted(res_changed):
    if not re.search(r"_(\d+)$", k) or k.endswith("_01"):
        print("  ", k)

# ---------------- placeholder (pink) cells + event labels for the briefing ----------------
EVENT_LABEL = {
    "[이벤트_출석_5주년1차]": "(a) 6주년 출석", "[이벤트_5주년_페스티벌_홀]": "(b) 6주년 페스티벌 홀", "[컨텐츠_5주년_페스티벌_홀]": "(b) 6주년 페스티벌 홀",
    "[이벤트_5주년_코인모으기]": "(c) 6주년 코인 모으기", "[이벤트_5주년_주사위]": "(d) 6주년 보드게임(주사위)", "[5주년_행운주사위_완주보상]": "(d) 6주년 보드게임(주사위)",
    "[이벤트_5주년_룰렛]": "(e) 6주년 룰렛", "[이벤트상점_5주년_페스티벌]": "(f) 6주년 특별 상점", "[분할_ShopSlotItem_이벤트상점_5주년_페스티벌]": "(f) 6주년 특별 상점",
    "[이벤트뽑기_5주년_프리미엄_확률업]": "(g) 6주년 전용 뽑기", "[이벤트_5주년_타이틀조각모음]": "(h) 6주년 타이틀 퍼즐",
    "[이벤트_섬꾸미기_부쉐엘]": "(i) 6주년 선물상자 쌓기", "[이벤트_5주년_비스킷_대장간]": "(j) 6주년 비스킷 대장간", "[이벤트_5주년_추억회상]": "(k) 6주년 추억 회상",
    "[이벤트_호감도참여유도_010]": "(n) 하우징 가이드",
    "[이벤트_가챠_전리품_06]": "(o) 빛의 탐험", "[전리품용활동포인트06]": "(o) 빛의 탐험",
    "[보상_전리품이벤트06_하급전리품]": "(o) 빛의 탐험", "[보상_전리품이벤트06_중급전리품]": "(o) 빛의 탐험", "[보상_전리품이벤트06_상급전리품]": "(o) 빛의 탐험",
}
ITEM_SRC = {"[5주년_이벤트코인]", "[수집아이템_캔디애플스킨_5주년]", "[5주년_주사위]", "[5주년_주사위_무료]", "[5주년_룰렛돌리기토큰]", "[쿠키커터_확률업_5주년]",
            "[확정포인트_확률업_5주년]", "[납품권_이벤트_5주년_기간제_apt]", "[보상핫타임_5주년_쿠키하우스생산속도가속]", "[핫타임_5주년_5주년코인획득량증가]"}
PH = {  # temp token -> what it must become
    "[스킨_캔디애플맛쿠키_01]": "타임쉐도우 쿠키 페스티벌 스킨", "[프로필_이벤트081]": "6주년 프로필", "[프로필_커스텀쿠키스티커_016]": "6주년 마이쿠키 포토 스티커",
    "[칭호_이벤트_5주년상점]": "6주년 상점 칭호", "[칭호_이벤트_5주년누적코인]": "6주년 누적 코인 칭호", "[칭호_이벤트_5주년주사위]": "6주년 주사위 완주 칭호",
    "[아바타_머리스타일_A빌드_5주년_보상_001]": "6주년 아바타 머리스타일", "[아바타_모자_A빌드_5주년_보상_001]": "6주년 아바타 모자",
    "[아바타_신발_A빌드_5주년_보상_001]": "6주년 아바타 신발", "[아바타_한벌옷_A빌드_5주년_보상_001]": "6주년 아바타 한벌옷",
    "[아바타_등장식_A빌드_5주년_보상_001]": "6주년 아바타 등장식", "[아바타_얼굴장식_A빌드_5주년_보상_001]": "6주년 아바타 얼굴장식",
    "[아바타_손가방_A빌드_5주년_보상_001]": "6주년 아바타 손가방", "[선택상자_비스킷_5주년_레전더리_8종]": "6주년 전설 비스킷 선택상자",
    "[뽑기재화_운명쿠키뽑기_기간제_meow]": "[뽑기재화_운명쿠키뽑기_기간제_neon] (meow는 meow2_end 만료)",
    "[샵_무한생존미니패스_duck]": "새싹/웰컴백 패스 상품 ID (패키지 담당)",
    "[보상핫타임_초보자_현상수배획득량증가]": "새싹 패스 패시브 (패키지 담당)", "[보상핫타임_복귀퀘_생산품재료가속]": "웰컴백 패스 패시브 (패키지 담당)",
    "[데코_2주년케이크들개탑]": "6주년 선물상자 탑 데코 (3단 선물박스 탑 + 6주년 토퍼)",
    "[프로필_이벤트098]": "패스 무료 20단계 보상 (패키지 담당)", "[프로필_이벤트099]": "패스 유료 20단계 보상 (패키지 담당)",
}
PH_RE = [(re.compile(r"\[컷씬_타이틀퍼즐_5주년_\d+\]"), "2026 타이틀 컷씬 그룹"), (re.compile(r"\[이벤트보상_컷씬_[^\]]+\]"), "2026 타이틀 컷씬 해금 아이템")]
for p in plan:
    nr, pink = p["new_row"], {}
    for c, v in nr.items():
        for t in TOK.findall(v):
            t = norm(t)
            if t in PH:
                pink[c] = f"{t} → {PH[t]}"
            for rx, why in PH_RE:
                if rx.fullmatch(t):
                    pink[c] = f"{t} → {why}"
    s = p["sheet"]
    if s == "PieceCollectionEvent" and nr.get("ImageTitleString"):
        pink["ImageTitleString"] = "2025 타이틀명 그대로 → 2026 타이틀 날짜·이름"
    if s == "Item" and nr.get("ResourceKey") == "icon_anniversary_coin_5th":
        pink["ResourceKey"] = "5주년 주화 아이콘 → 6주년 주화 아이콘(icon_anniversary_coin_6th 요청 중)"
    if s == "BeascuitAttribute":
        pink["AcquirementType"] = "SixthAnniversary (Enum 미등록) → 담당자가 BeascuitAcquirementType에 SixthAnniversary 추가 후 유효"
    if s == "EventPassMission":
        pink["RewardIds"] = pink.get("RewardIds", "무한생존 미니패스 보상 구성 임시 → 패스 보상 확정안 (패키지 담당)")
    if s == "CustomEvent" and p["src"] in ("[이벤트_섬꾸미기_부쉐엘]", "[이벤트_호감도참여유도_010]"):
        mt = nr.get("EventMissionClearRequirementTypes", "")
        if not mt.startswith("ClearCount_EventMission"):
            why = "섬 스탬프 미션 임시 → 6주년 스탬프 미션 10종" if "섬꾸미기" in p["src"] else "쿠키톡 미션 임시 → 하우징 RequirementType (개발 필요)"
            for c in ("EventMissionClearRequirementTypes", "EventMissionClearRequirementValues", "MissionDescription"):
                if c in nr:
                    pink[c] = why
    pink.update(p.get("text_pink", {}))
    p["pink"] = pink
    if p.get("label0"):
        p["label"] = p["label0"]
    elif p["src"] in EVENT_LABEL:
        p["label"] = EVENT_LABEL[p["src"]]
    elif "이벤트패스" in nr.get("Id", "") + nr.get("EventId", "") or "패스포인트" in nr.get("Id", "") or "메일_" in nr.get("RewardMailId", ""):
        key = "신규" if "신규" in json.dumps(nr, ensure_ascii=False) else "복귀"
        p["label"] = "(l) 새싹 패스" if key == "신규" else "(m) 웰컴백 패스"
    elif p["src"] in ITEM_SRC:
        p["label"] = "공용 아이템·핫타임 (6주년)"
    else:
        p["label"] = "기타"
json.dump({"append": [{k: p[k] for k in ("src", "file", "sheet", "rec", "owner", "src_row", "new_row", "pink", "label")} for p in plan],
           "modify": MODIFY, "texts": TEXT_LOG, "texts_unapplied": UNAPPLIED}, open(EV + "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("pink cells:", sum(len(p["pink"]) for p in plan), Counter(p["label"] for p in plan))
