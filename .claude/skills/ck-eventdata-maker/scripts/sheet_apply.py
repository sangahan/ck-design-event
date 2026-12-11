"""Apply the N-build reward sheet ((a)~(n) tabs, 2026-12-08) on top of plan.json.
Rule: never invent reward IDs or RequirementTypes. A sheet ID/REQ that does not exist in
the repo (and is not defined by this draft's cloned rows) is replaced by an existing value,
marked pink, and reported.
"""
import sys, json, re, pickle, copy
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
EV = "C:/Users/USER/AppData/Local/Temp/claude/s/111770776595/scratchpad/ev/"
D = pickle.load(open(EV + "index.pkl", "rb"))
P = json.load(open(EV + "plan.json", encoding="utf-8"))
A = P["append"]
TOK = re.compile(r"\[[^\[\]\n]+\]")
norm = lambda s: re.sub(r"\s+", "", s or "")

# ---------- existence ----------
DEFINED = set(D["defs"])
for p in A:   # ids defined by this draft's own rows
    for c in ("Id", "EventId", "ShopId", "GroupId", "EventMissionId", "ItemDataId"):
        v = norm(p["new_row"].get(c, ""))
        if TOK.fullmatch(v):
            DEFINED.add(v)
import tomllib
ENUM = tomllib.loads(open("C:/Users/USER/ck-patch-data-4/text/EnumData.toml", encoding="utf-8").read())
REQS = {r["EnumName"] for r in ENUM["EnumList"]["rows"] if r.get("EnumType") == "RequirementType"}

# sheet ID that does not exist -> (existing placeholder, what it must become)
PH = {
    "[뽑기재화_세인트솔트쿠키]": ("[뽑기재화_어둠의상징]", "세인트솔트 쿠키 뽑기재화 (미등록)"),
    "[뽑기재화_운명쿠키뽑기_기간제_neon]": ("[뽑기재화_운명쿠키뽑기_기간제_meow]", "운명 쿠키뽑기 기간제 neon (미등록, meow는 meow2_end 만료)"),
    "[칭호_이벤트_6주년누적코인]": ("[칭호_이벤트_5주년누적코인]", "6주년 누적 코인 칭호 (미등록)"),
    "[칭호_이벤트_6주년주사위]": ("[칭호_이벤트_5주년주사위]", "6주년 주사위 완주 칭호 (미등록)"),
    "[데코_6주년선물상자탑]": ("[데코_2주년케이크들개탑]", "6주년 선물상자 탑 데코 (시트: ID 미정)"),
    "[선별뽑기재화_00000]": ("[선별뽑기재화_시간지기]", "6주년 선별뽑기 재화 (시트 임시 ID, 신규 아이템)"),
    "[세인트솔트쿠키영혼석]": ("[어둠마녀쿠키영혼석]", "세인트솔트 쿠키 영혼석 (미등록)"),
    "[선택상자_특별토핑_세인트솔트_10종]": ("[선택상자_특별토핑_명계_10종]", "세인트솔트 특별 토핑 선택상자 10종 (미등록)"),
}
# existing ids the sheet itself marks as temporary (keep, pink)
SHEET_TEMP = {
    "[스킨_캔디애플맛쿠키_01]": "타임쉐도우 쿠키 페스티벌 스킨", "[프로필_이벤트081]": "6주년 프로필",
    "[프로필_커스텀쿠키스티커_016]": "6주년 마이쿠키 포토 스티커", "[칭호_이벤트_5주년상점]": "6주년 상점 칭호",
    "[선택상자_비스킷_5주년_레전더리_8종]": "6주년 전설 비스킷 선택상자",
    "[아바타_등장식_A빌드_5주년_보상_001]": "6주년 아바타 등장식", "[아바타_머리스타일_A빌드_5주년_보상_001]": "6주년 아바타 머리스타일",
    "[아바타_모자_A빌드_5주년_보상_001]": "6주년 아바타 모자", "[아바타_손가방_A빌드_5주년_보상_001]": "6주년 아바타 손가방",
    "[아바타_신발_A빌드_5주년_보상_001]": "6주년 아바타 신발", "[아바타_얼굴장식_A빌드_5주년_보상_001]": "6주년 아바타 얼굴장식",
    "[아바타_한벌옷_A빌드_5주년_보상_001]": "6주년 아바타 한벌옷",
    "[칭호_이벤트_전리품_05]": "빛의 탐험 누적 칭호", "[프로필_이벤트098]": "패스 무료 20단계 프로필 (패스 전용 신규)", "[프로필_이벤트099]": "패스 유료 20단계 프로필 (패스 전용 신규)",
}
LOG, MISSING, REQ_MISSING = [], Counter(), Counter()

def T(tok, where):
    """sheet token -> (value to write, pink reason or None)"""
    tok = norm(tok)
    if tok in PH:
        ex, why = PH[tok]
        MISSING[f"{tok} → 임시 {ex}"] += 1
        return ex, f"{ex} → {why}"
    if tok in SHEET_TEMP:
        return tok, f"{tok} → {SHEET_TEMP[tok]}"
    if tok not in DEFINED:
        raise SystemExit(f"UNDEFINED token from sheet: {tok} @ {where}")
    return tok, None

def R(req, where):
    if req not in REQS:
        raise SystemExit(f"UNKNOWN RequirementType {req} @ {where}")
    return req

def label_of(p):
    return p["label"]

def setv(p, col, val, why_pink=None, note=""):
    old = p["new_row"].get(col, "")
    if old != val:
        LOG.append(dict(label=label_of(p), file=p["file"], sheet=p["sheet"], key=key_of(p), col=col, old=old, new=val, note=note))
        p["new_row"][col] = val
    if why_pink:
        p["pink"][col] = why_pink
    elif col in p["pink"] and old != val:
        del p["pink"][col]

def key_of(p):
    r = p["new_row"]
    for c in ("EventMissionId", "ShopSlotItemId", "ShopSlotId", "GridSquareId", "PieceID", "ItemDataId", "AcquirementType"):
        if r.get(c):
            return r[c]
    if p["sheet"] == "RandomReward":
        return f'{r.get("Id")}#{r.get("RateOrder")}'
    return r.get("Id") or r.get("EventId") or r.get("GroupId") or ""

def rewards(p, pairs, idcol="RewardIds", qcol="RewardQuantities", note=""):
    ids, qs, pinks = [], [], []
    for t, q in pairs:
        v, why = T(t, f'{p["sheet"]}.{key_of(p)}')
        ids.append(v); qs.append(str(q).replace(",", ""))
        if why:
            pinks.append(why)
    setv(p, idcol, ", ".join(ids), " / ".join(pinks) or None, note)
    setv(p, qcol, ", ".join(qs), None, note)

def find(sheet, **kv):
    hit = [p for p in A if p["sheet"] == sheet and all(norm(p["new_row"].get(k, "")) == norm(v) for k, v in kv.items())]
    assert len(hit) == 1, (sheet, kv, len(hit))
    return hit[0]

def drop(p, why):
    A.remove(p)
    LOG.append(dict(label=label_of(p), file=p["file"], sheet=p["sheet"], key=key_of(p), col="(행 삭제)", old="", new="", note=why))

def clone(p, updates, why):
    q = copy.deepcopy(p)
    q["new_row"].update(updates)
    q["pink"] = {}
    A.insert(A.index(p) + 1, q)
    LOG.append(dict(label=label_of(p), file=p["file"], sheet=p["sheet"], key=key_of(q), col="(행 추가)", old="", new="", note=why))
    return q

def mission(p, req, val, fromnow, desc=None, daily=None):
    setv(p, "EventMissionClearRequirementTypes", R(req, key_of(p)))
    setv(p, "EventMissionClearRequirementValues", val)
    setv(p, "ClearRequirementIsFromNows", str(fromnow))
    for c in ("EventMissionClearRequirementTypes", "EventMissionClearRequirementValues"):
        p["pink"].pop(c, None)
    if desc is not None:
        setv(p, "MissionDescription", desc)
        p["pink"].pop("MissionDescription", None)
    if daily is not None:
        setv(p, "isDailyMission", str(daily))

# ======================= (a) 6주년 출석 =======================
DAILY_A = [("[쿠키커터_특별]", 5), ("[쿠키커터_확률업_6주년]", 5), ("[경험의별사탕0006]", 30), ("[보물뽑기권]", 10),
           ("[납품권_이벤트_6주년_기간제_neon]", 5), ("[시간스테미너]", 30), ("[뽑기재화_운명쿠키뽑기_기간제_neon]", 5),
           ("[크리스탈]", 300), ("[시간스테미너]", 30), ("[토핑조각]", 50), ("[선택상자_설탕결정_10개_4종]", 5),
           ("[쿠키커터_마법]", 5), ("[비스킷_추가능력_특수재설정아이템]", 30), ("[뽑기재화_운명쿠키뽑기_기간제_neon]", 5),
           ("[무지개큐브]", 300), ("[납품권_이벤트_6주년_기간제_neon]", 10), ("[경험의별사탕0006]", 50),
           ("[영혼의조각_Legendary]", 5), ("[선택상자_특별토핑_설탕_10종]", 2), ("[비스킷_추가능력_특수재설정아이템]", 50),
           ("[쿠키커터_확률업_6주년]", 3)]
for d, pair in enumerate(DAILY_A, 1):
    rewards(find("CustomEvent", EventMissionId=f"[이벤트_출석_6주년1차_{d + 4:02d}]"), [pair])
WEEKEND_A = [("[뽑기재화_세인트솔트쿠키]", 500), ("[선택상자_2026_에픽쿠키]", 1), ("[뽑기재화_운명쿠키뽑기_기간제_neon]", 5),
             ("[선택상자_에인션트레전더리영혼석_5개_16종_지하명왕]", 1)]
for i, pair in enumerate(WEEKEND_A, 1):
    rewards(find("CustomEvent", EventMissionId=f"[이벤트_출석_6주년1차_{i:02d}]"), [pair])
# 1일차 핫타임 보상이 시트에서 빠짐 -> 6주년 쿠키하우스 가속 핫타임 행도 제외
drop(find("RewardHotTime", Id="[보상핫타임_6주년_쿠키하우스생산속도가속]"), "(a) 시트 1일차 보상이 [쿠키커터_특별]로 바뀌어 참조 없음")
for lab in ("[이벤트_출석_6주년1차]", "[이벤트_6주년_추억회상]"):   # (a)(k) 29일: 1/13 ~ 2/10
    p = find("EventSchedule", EventId=lab)
    setv(p, "EndDate", "##neon2_end##", note="시트 이벤트 기간 29일 (2027-02-10 06:00)")
    setv(p, "DisplayEndDate", "##neon2_end##", note="시트 이벤트 기간 29일")

# ======================= (c) 코인 모으기 =======================
C_RATE = {1: 40, 2: 100, 3: 40, 4: 100, 5: 20, 6: 70, 7: 180, 8: 180}
for o, q in C_RATE.items():
    setv(find("EventTaskInfo", EventMissionId=f"[이벤트_6주년_코인모으기_{o}]"), "RewardQuantity", str(q))
p3 = find("EventTaskInfo", EventMissionId="[이벤트_6주년_코인모으기_3]")
for c, v in dict(RequirementTypes=R("ArcadePvp_Attend", "c3"), RequirementValues="1", RequirementDescription="아케이드 아레나 참여 1회당",
                 ShortcutId="[숏컷_아케이드아레나화면]").items():
    setv(p3, c, v, note="시트 3번 아케이드 아레나 (킹덤 아레나는 2/3~2/10 시즌 오픈 전)")
p9 = find("EventTaskInfo", EventMissionId="[이벤트_6주년_코인모으기_9]")
for c, v in dict(RequirementTypes=R("Use_AllianceTicket", "c9"), RequirementValues="1", RequirementDescription="수호의 성전 입장 1회당",
                 RewardQuantity="180", ShortcutId="[숏컷_수호의성전화면]").items():
    setv(p9, c, v, note="시트 수호의 성전 180 (레이드: 식별불가 대체, 4주년 선례)")
p10 = find("EventTaskInfo", EventMissionId="[이벤트_6주년_코인모으기_10]")
for c, v in dict(RequirementTypes=R("Use_Item", "c10"), RequirementValues="[시간스테미너], 8", RequirementDescription="운명의 스태미너 젤리 사용 8개당",
                 RewardQuantity="100", ShortcutId="[숏컷_월드맵화면]").items():
    setv(p10, c, v, note="시트 운명의 스태미너 젤리 8개당 100 (보스러시는 N2 시작이라 제외, 쿠토체스·빛의 탐험은 신규 REQ 필요로 미반영)")
rewards(find("CustomEvent", EventMissionId="[이벤트_6주년_코인모으기_05]"),
        [("[아바타_등장식_A빌드_5주년_보상_001]", 1), ("[칭호_이벤트_6주년누적코인]", 1)])

# ======================= (d) 보드게임 =======================
rewards(find("CustomEvent", EventMissionId="[이벤트_6주년_주사위_01]"), [("[몰드도우맛쿠키영혼석]", 3), ("[수집아이템_타임쉐도우스킨_6주년]", 1)])
rewards(find("CustomEvent", EventMissionId="[이벤트_6주년_주사위_03]"), [("[칭호_이벤트_6주년주사위]", 1), ("[아바타_얼굴장식_A빌드_5주년_보상_001]", 1)])
BOARD_J = {8: ("[뽑기재화_세인트솔트쿠키]", 100), 12: ("[뽑기재화_세인트솔트쿠키]", 100)}
for o, (t, q) in BOARD_J.items():
    p = find("LaddersAndSlidesEvent", GridSquareId=f"[이벤트_행운주사위6주년_보드판그룹_완주대박판_1_칸_{o}]")
    rewards(p, [(t, q)], "GridSquareRewardId", "GridSquareRewardQuantity")
setv(find("LaddersAndSlidesEvent", GridSquareId="[이벤트_행운주사위6주년_보드판그룹_완주대박판_1_칸_13]"), "UseSpecialRewardFX", "0",
     note="시트 대박판 13칸 ChanceContent (Special 표기 없음)")

# ======================= (f) 특별 상점 =======================
SLOTS = {  # data pool number -> (reward, qty, price, stock, unlock or None, account-limited)
    7: ("[뽑기재화_세인트솔트쿠키]", 100, 1000, 3, None, 0),
    9: ("[아바타_머리스타일_A빌드_5주년_보상_001]", 1, 2500, 1, None, 1), 10: ("[아바타_한벌옷_A빌드_5주년_보상_001]", 1, 2500, 1, None, 1),
    11: ("[아바타_신발_A빌드_5주년_보상_001]", 1, 2000, 1, None, 1), 12: ("[아바타_모자_A빌드_5주년_보상_001]", 1, 2000, 1, None, 1),
    16: ("[비스킷_추가능력_특수재설정아이템]", 10, 300, 5, None, 0),
}
for n, (t, q, price, stock, _, _) in SLOTS.items():
    p = find("ShopSlotItem", ShopSlotItemPoolId=f"[ItemShop_6thAnniversary_SlotReward_{n}]")
    rewards(p, [(t, q)], "RewardId", "ItemQuantity", note="시트 특별 상점")
    setv(p, "SellingPrice", str(price)); setv(p, "TotalStock", str(stock))
p25 = find("ShopSlotItem", ShopSlotItemPoolId="[ItemShop_6thAnniversary_SlotReward_25]")
setv(p25, "PurchaseRequirementValues", p25["new_row"]["PurchaseRequirementValues"].replace("100000", "70000"), note="시트 4주차 언락 100,000 → 70,000")
for p in A:
    if p["sheet"] == "ShopSlotItem" and "70000" not in p["new_row"].get("PurchaseRequirementValues", "") and p["new_row"].get("PurchaseRequirementValues", "").endswith("100000"):
        setv(p, "PurchaseRequirementValues", p["new_row"]["PurchaseRequirementValues"].replace("100000", "70000"), note="시트 4주차 언락 70,000")
# 수집 아이템 500코인 슬롯 신규 (시트 2번째 상품) : SlotNumber 2, 이후 슬롯 +1
for p in A:
    if p["sheet"] == "ItemShopSlot" and int(p["new_row"]["SlotNumber"]) >= 2:
        setv(p, "SlotNumber", str(int(p["new_row"]["SlotNumber"]) + 1), note="수집 아이템 슬롯을 2번에 넣어 뒤로 밀림")
mx_slot = max(int(re.search(r"_(\d+)\]", p["new_row"]["ShopSlotId"]).group(1)) for p in A if p["sheet"] == "ItemShopSlot")
mx_item = max([int(re.search(r"_(\d+)\]", t).group(1)) for t in DEFINED if re.fullmatch(r"\[ShopSlotItem_\d+\]", t)]
             + [int(re.search(r"_(\d+)\]", p["new_row"]["ShopSlotItemId"]).group(1)) for p in A if p["sheet"] == "ShopSlotItem"])
s3 = find("ItemShopSlot", ShopSlotItemPoolId="[ItemShop_6thAnniversary_SlotReward_3]")
pool = f"[ItemShop_6thAnniversary_SlotReward_{mx_slot + 1}]"
clone(s3, dict(SlotNumber="2", ShopSlotId=f"[상품_이벤트상점_6주년_페스티벌_{mx_slot + 1:04d}]", ShopSlotItemPoolId=pool),
      "시트 2번 상품 [수집아이템_타임쉐도우스킨_6주년] 500코인 (가데이터 미반영분)")
i3 = find("ShopSlotItem", ShopSlotItemPoolId="[ItemShop_6thAnniversary_SlotReward_3]")
q = clone(i3, dict(ShopSlotItemId=f"[ShopSlotItem_{mx_item + 1}]", ShopSlotItemPoolId=pool, RewardId="[수집아이템_타임쉐도우스킨_6주년]",
                   ItemQuantity="1", SellingPrice="500", TotalStock="1"), "시트 2번 상품 수집 아이템 500코인, 계정 한정 1개")
# 선별뽑기 재화 10개 10,000코인 (4주차 70,000 언락, 계정 한정) : 4주차 비스킷 선택상자 바로 뒤
s26 = find("ItemShopSlot", ShopSlotItemPoolId="[ItemShop_6thAnniversary_SlotReward_26]")
sn = int(s26["new_row"]["SlotNumber"]) + 1
for p in A:
    if p["sheet"] == "ItemShopSlot" and int(p["new_row"]["SlotNumber"]) >= sn:
        setv(p, "SlotNumber", str(int(p["new_row"]["SlotNumber"]) + 1), note="선별뽑기 재화 슬롯을 4주차 비스킷 뒤에 넣어 뒤로 밀림")
pool2 = f"[ItemShop_6thAnniversary_SlotReward_{mx_slot + 2}]"
clone(s26, dict(SlotNumber=str(sn), ShopSlotId=f"[상품_이벤트상점_6주년_페스티벌_{mx_slot + 2:04d}]", ShopSlotItemPoolId=pool2),
      "시트 4주차 [선별뽑기재화_00000] 10개 10,000코인 (가데이터 미반영분)")
i26 = find("ShopSlotItem", ShopSlotItemPoolId="[ItemShop_6thAnniversary_SlotReward_26]")
q = clone(i26, dict(ShopSlotItemId=f"[ShopSlotItem_{mx_item + 2}]", ShopSlotItemPoolId=pool2, SellingPrice="10000", TotalStock="1"),
          "시트 4주차 선별뽑기 재화 10개 10,000코인, 계정 한정 1회")
rewards(q, [("[선별뽑기재화_00000]", 10)], "RewardId", "ItemQuantity", note="시트 4주차 선별뽑기 재화")

# ======================= (h) 타이틀 퍼즐 =======================
H_GROUP = [  # title, group reward pairs
    ("2026.01.14", "빛과 어둠의 경계에서", [("[선택상자_특별토핑_마녀_10종]", 5), ("[수집아이템_타임쉐도우스킨_6주년]", 1)]),
    ("2026.02.11", "격돌하는 운명의 전장", [("[크리스탈]", 300), ("[선택상자_특별토핑_최초_10종]", 5)]),
    ("2026.03.11", "지평선 너머로", [("[무지개큐브]", 200), ("[선택상자_특별토핑_백조_10종]", 5)]),
    ("2026.05.07", "진리와 거짓의 아르카나", [("[크리스탈]", 300), ("[선택상자_특별토핑_시계_10종]", 5)]),
    ("2026.06.04", "비밀조직 SCOOP", [("[무지개큐브]", 200), ("[선택상자_특별토핑_실험_10종]", 5)]),
    ("2026.07.02", "용언의 노래", [("[크리스탈]", 300), ("[선택상자_특별토핑_파인_10종]", 5)]),
    ("2026.07.29", "망각의 타르트로스", [("[무지개큐브]", 200), ("[선택상자_특별토핑_명계_10종]", 5)]),
    ("2026.08.26", "Time Breakers : 위험한 해결사들", [("[크리스탈]", 300), ("[선택상자_특별토핑_시영_10종]", 5)]),
    ("2026.09.23", "필멸의 불꽃, 영겁의 역사", [("[무지개큐브]", 200), ("[선택상자_특별토핑_라자_10종]", 5)]),
    ("2026.10.21", "잠들지 않는 용의 요람", [("[크리스탈]", 300), ("[선택상자_특별토핑_리치_10종]", 5)]),
    ("2026.11.18", "종언의 천사", [("[무지개큐브]", 200), ("[선택상자_특별토핑_천사_10종]", 5)]),
    ("2026.12.16", "새벽을 기다리는 성", [("[크리스탈]", 300), ("[선택상자_특별토핑_설탕_10종]", 5)]),
]
TYPES = ["마법형", "회복형", "돌격형", "침투형", "폭발형", "방어형", "지원형", "사격형", "회복형", "침투형", "폭발형", "마법형"]
SUGAR = ["힘", "마력", "신속", "순수20", "힘", "신속", "마력", "순수20", "신속", "힘", "마력", "순수20"]
BUILD = ["01", "02", "03", "01", "02", "03", "02", "03", "02", "02", "02", "02"]
for g in range(12):
    odd = g % 2 == 0
    sg = SUGAR[g]
    pieces = [(f"[파우더_{TYPES[g]}]", 20), (f"[빛나는파우더_{TYPES[g]}]", 15), (f"[신비한파우더_{TYPES[g]}]", 10),
              ("[빅스테미너]", 24) if odd else ("[스테미너]", 20), ("[경험의별사탕0006]", 10), ("[경험의별사탕0007]", 5), ("[왕국경험치]", 30000),
              ("[영혼의조각_Epic]", 3) if odd else ("[찬란한빛조각]", 200), ("[토핑조각]", 20), ("[가속권_1분]", 10), ("[가속권_10분]", 2),
              (f"[설탕결정_{sg.rstrip('20')}]", 20 if sg.endswith("20") else 10), ("[빨리감기태엽장치]", 3), (f"[희귀재료_건설{BUILD[g]}]", 3), ("[코인]", 20000)]
    for i, pair in enumerate(pieces, 1):
        p = find("PieceCollectionEvent", PieceID=f"[이벤트_6주년_타이틀조각모음_그룹_{g + 1}_{i}]")
        rewards(p, [pair])
        if i == 1:
            date, title, _ = H_GROUP[g]
            setv(p, "ImageTitleString", f"<size=28><color=#505050>{date}</color></size>\\n{title}", note="시트 2026 타이틀")
    rewards(find("CustomEvent", EventMissionId=f"[이벤트_6주년_타이틀조각모음_{g + 1:02d}]"), H_GROUP[g][2])
for p in [p for p in A if p["sheet"] == "PieceCollectionEvent" and p["new_row"].get("GroupIndex") == "13"]:
    drop(p, "(h) 시트는 2026 타이틀 12개 (13번째 그룹 제외)")
drop(find("CustomEvent", EventMissionId="[이벤트_6주년_타이틀조각모음_13]"), "(h) 13번째 그룹 보상 행 제외")
p = find("CustomEvent", EventMissionId="[이벤트_6주년_타이틀조각모음_14]")
setv(p, "EventMissionClearRequirementValues", "[이벤트_6주년_타이틀조각모음], 12", note="퍼즐 12개 완성")
rewards(p, [("[쿠키커터_확률업_6주년]", 10), ("[아바타_손가방_A빌드_5주년_보상_001]", 1)])
setv(p, "EventMissionId", "[이벤트_6주년_타이틀조각모음_13]", note="13번 그룹 제외로 수식 번호가 _13 (엑셀 수식값과 일치)")
setv(p, "Order", "13", note="수식 Order 13")

# ======================= (i) 선물상자 쌓기 =======================
GIFT = "[이벤트_6주년_선물상자쌓기]"
I_MISSIONS = [  # req, value, fromnow, desc, reward, shortcut, shortcut value
    ("BulletinBoardEvent_Summon_Count", "[이벤트_6주년_룰렛], 10", 1, "6주년 룰렛 {1}회 돌리기", ("[6주년_이벤트코인]", 500), "[숏컷_n주년페스티벌_룰렛화면]", "[이벤트_6주년_룰렛]"),
    ("ladderAndSlideEvent_Total_CycleFinishCount_UserState", "[이벤트_6주년_주사위], 3", 0, "6주년 보드게임 {1}바퀴 완주하기", ("[쿠키커터_마법]", 5), "[숏컷_n주년페스티벌_주사위화면]", "[이벤트_6주년_주사위]"),
    ("PieceCollectCount", "[이벤트_6주년_타이틀조각모음], null, 5", 1, "타이틀 퍼즐 조각 {2}개 모으기", ("[쿠키커터_특별]", 5), "[숏컷_n주년페스티벌_전시회화면]", "[이벤트_6주년_타이틀조각모음]"),
    ("Gacha_Group_Summon_Count", "[이벤트뽑기_6주년_프리미엄_확률업], 10", 1, "6주년 전용 뽑기 {1}회 하기", ("[무지개큐브]", 300), "[숏컷_n주년페스티벌_전용뽑기화면]", "[이벤트뽑기_6주년_프리미엄_확률업]"),
    ("Item_Used_Count_In_ItemShop_UserState", "[이벤트상점_6주년_페스티벌], [6주년_이벤트코인], 5000", 0, "특별 상점에서 6주년 기념 주화 {2}개 사용하기", ("[크리스탈]", 300), "[숏컷_n주년페스티벌_특별상점화면]", "[이벤트상점_6주년_페스티벌]"),
    ("Beascuit_Reset", "10", 1, "비스킷 재설정 {0}회 하기", ("[비스킷_추가능력_특수재설정아이템]", 20), "[숏컷_n주년페스티벌_비스킷대장간화면]", "[이벤트_6주년_비스킷_대장간]"),
]
for i, (req, val, fn, desc, pair, sc, sv) in enumerate(I_MISSIONS, 1):
    p = find("CustomEvent", EventMissionId=f"[이벤트_6주년_선물상자쌓기_{i:02d}]")
    mission(p, req, val, fn, desc)
    rewards(p, [pair])
    setv(p, "ShortcutId", sc); setv(p, "ShortcutValue", sv)
    setv(p, "Name", "")
I_FLOORS = [(2, [("[6주년_이벤트코인]", 2000), ("[빅스테미너]", 24)], "선물상자 1층 쌓기"),
            (4, [("[쿠키커터_확률업_6주년]", 5), ("[무지개큐브]", 500)], "선물상자 2층 쌓기"),
            (6, [("[데코_6주년선물상자탑]", 1), ("[쿠키커터_확률업_6주년]", 10)], "선물상자 3층 완성하기")]
for k, (need, pairs, desc) in enumerate(I_FLOORS):
    p = find("CustomEvent", EventMissionId=f"[이벤트_6주년_선물상자쌓기_{7 + k:02d}]")
    mission(p, "ClearCount_EventMission", f"{GIFT}, {need}", 1, desc)
    rewards(p, pairs)
    setv(p, "DoNotCountForClearRequirement", "1", note="층 보상 행은 스탬프 수에서 제외 (시트)")
    setv(p, "IsKeyReward", "1" if need == 6 else "0")
    setv(p, "ShortcutId", ""); setv(p, "ShortcutValue", "")
drop(find("CustomEvent", EventMissionId="[이벤트_6주년_선물상자쌓기_10]"), "(i) 시트 스탬프 미션 6개 + 층 보상 3개 구성")
drop(find("CustomEvent", EventMissionId="[이벤트_6주년_선물상자쌓기_11]"), "(i) 3층 완성 보상(09)으로 통합")

# ======================= (n) 하우징 가이드 =======================
N_REW = [("[크리스탈]", 300), ("[희귀재료_건설01]", 3), ("[가속권_10분]", 5), ("[찬란한빛조각]", 100), ("[희귀재료_건설02]", 3)]
N_DESC = ["하우징 데코 뽑기 1회 하기", "쿠키 방 1칸 확장하기", "룸메이트 쿠키 2종 배정하기", "창문 3개 배치하기", "쉐어 하우스 초대 1회 하기"]
for i, pair in enumerate(N_REW):
    p = find("CustomEvent", EventMissionId=f"[이벤트_하우징_01_{i + 2:02d}]")
    rewards(p, [pair])
    setv(p, "MissionDescription", N_DESC[i], "기존 쿠키톡 미션 REQ 임시 → 하우징 RequirementType (신규 필요, 시트 빨간색)")
rewards(find("CustomEvent", EventMissionId="[이벤트_하우징_01_01]"), [("[쿠키커터_특별]", 10)],
        note="시트 보상2 (하우징 데코, ID 미정)는 하우징 데코 아이템이 데이터에 없어 비움")

# ======================= (l)(m) 패스 =======================
PASS = {
 "신규": dict(missions=[
    (1, "Land_Clear", "null, 3", 1, "월드 탐험 스테이지 3회 클리어하기", 100), (1, "Trading_Clear", "3", 1, "소원나무 소원 3개 들어주기", 100),
    (1, "Craft_ItemCount", "null, 10", 1, "생산품 10개 생산하기", 100),
    (0, "Land_Clear", "null, 20", 1, "월드 탐험 스테이지 20회 클리어하기", 300), (0, "Land_Clear", "null, 50", 1, "월드 탐험 스테이지 50회 클리어하기", 400),
    (0, "Land_Clear", "null, 100", 1, "월드 탐험 스테이지 100회 클리어하기", 600), (0, "Cookie_Level", "20, null, 3", 0, "쿠키 3명 20레벨 달성하기", 300),
    (0, "Cookie_Level", "30, null, 5", 0, "쿠키 5명 30레벨 달성하기", 400), (0, "Cookie_Level", "40, null, 5", 0, "쿠키 5명 40레벨 달성하기", 500),
    (0, "Cookie_Skill_Level", "20, null, 3", 0, "쿠키 3명 스킬 20레벨 달성하기", 300), (0, "Topping_Levelup_Try", "10", 1, "토핑 강화 10회 시도하기", 300),
    (0, "Topping_Levelup_Try", "30", 1, "토핑 강화 30회 시도하기", 400), (0, "EventCookie_Summon_Count", "10", 1, "쿠키 뽑기 10회 하기", 400),
    (0, "Trading_Clear", "10", 1, "소원나무 소원 10개 들어주기", 300), (0, "Trading_Clear", "30", 1, "소원나무 소원 30개 들어주기", 500),
    (0, "Expedition_Airballoon_Start", "5", 1, "곰젤리 열기구 5회 보내기", 400), (0, "Structure_Level_Complete", "[쿠키성], 5", 0, "쿠키성 5레벨 달성하기", 600),
    (0, "DailyDungeon_Clear", "null, 10", 1, "오늘의 현상수배 10회 클리어하기", 500), (0, "PVP_Attend", "10", 1, "킹덤 아레나 10회 참여하기", 700),
    (0, "Structure_Level_Complete", "[쿠키성], 8", 0, "쿠키성 8레벨 달성하기", 1400), (0, "Kingdom_Level", "30", 0, "왕국 레벨 30 달성하기", 1500)],
  free=[("[코인]", 50000), ("[쿠키커터_특별]", 5), ("[보물뽑기권]", 5), ("[스테미너]", 50), ("[경험의별사탕0004]", 100), ("[쿠키커터_마법]", 5),
        ("[경험의별사탕0005]", 100), ("[가속권_1분]", 10), ("[빨리감기태엽장치]", 5), ("[경험의별사탕0006]", 30), ("[선택상자_파우더_50개_8종]", 1),
        ("[토핑조각]", 100), ("[가속권_10분]", 10), ("[쿠키커터_특별]", 5), ("[쿠키커터_마법]", 10), ("[선택상자_희귀재료_건설_3종]", 10),
        ("[경험의별사탕0006]", 50), ("[선물생산건물_슬롯추가]", 5), ("[탐사익스프레스티켓]", 1), ("[프로필_이벤트098]", 1)],
  paid=[("[강제레벨업_50레벨]", 2), ("[선택상자_에픽영혼석_109종_폼폼도우]", 1), ("[보물뽑기권]", 20), ("[빅스테미너]", 100), ("[선택상자_2026_에픽쿠키]", 1),
        ("[크리스탈]", 2000), ("[찬란한빛조각]", 500), ("[비스킷_추가능력_재설정아이템]", 500), ("[빨리감기태엽장치]", 50), ("[강제레벨업_60레벨]", 1),
        ("[무지개큐브]", 2000), ("[선택상자_특별토핑_골드_10종]", 10), ("[영혼의조각_Legendary]", 10), ("[뽑기재화_테마쿠키뽑기]", 10),
        ("[선택상자_에픽영혼석_109종_폼폼도우]", 5), ("[마이쿠키뽑기재화]", 2000), ("[선택상자_슈퍼에픽영혼석_11종_베놈도우_1개]", 5),
        ("[선택상자_특별토핑_1개_29종]", 10), ("[비스킷_추가능력_특수재설정아이템]", 200), ("[프로필_이벤트099]", 1)]),
 "복귀": dict(missions=[
    (1, "Reward_Fountain_Count", "1", 1, "풍요의 분수에서 보상 1번 받기", 100), (1, "Land_Clear", "null, 3", 1, "월드 탐험 스테이지 3회 클리어하기", 100),
    (1, "Craft_ItemCount", "null, 10", 1, "생산품 10개 생산하기", 100),
    (0, "Land_Clear", "null, 10", 1, "월드 탐험 스테이지 10회 클리어하기", 200), (0, "Trading_Clear", "10", 1, "소원나무 소원 10개 들어주기", 200),
    (0, "Expedition_Airballoon_Start", "5", 1, "곰젤리 열기구 5회 보내기", 300), (0, "Topping_Levelup_Try", "20", 1, "토핑 강화 20회 시도하기", 300),
    (0, "Train_Start", "3", 1, "곰젤리 열차 3회 출발시키기", 300), (0, "Land_Clear", "null, 30", 1, "월드 탐험 스테이지 30회 클리어하기", 300),
    (0, "DailyDungeon_Clear", "null, 10", 1, "오늘의 현상수배 10회 클리어하기", 500), (0, "EventCookie_Summon_Count", "30", 1, "쿠키 뽑기 30회 하기", 700),
    (0, "PVP_Attend", "10", 1, "킹덤 아레나 10회 참여하기", 500),
    (0, "Land_Clear_DifficultMode", "[에피소드_월드탐험], LandDifficulty.Adventure_Dark, 10", 1, "월드 탐험 어둠모드 스테이지 10회 클리어하기", 500),
    (0, "Mining_Complete", "10", 1, "광산에서 채굴 10회 완료하기", 500), (0, "MineExplore_Complete_ExploreType", "null, 3", 1, "광산에서 탐사 3회 완료하기", 500),
    (0, "Retainer_Duty_Start", "3", 1, "신하 임무 3회 발동하기", 400), (0, "CastleDecree_Complete_Time", "null, 360000", 1, "왕국정책 100시간 시행 완료하기", 600),
    (0, "MazeDungeon_Difficulty_PlayCount", "null, null, 5", 1, "명계의 시련 5회 플레이하기", 600), (0, "ArcadePvp_Attend", "10", 1, "아케이드 아레나 10회 참여하기", 500),
    (0, "Trading_Clear", "50", 1, "소원나무 소원 50개 들어주기", 1400), (0, "Land_Clear", "null, 100", 1, "월드 탐험 스테이지 100회 클리어하기", 1500)],
  free=[("[코인]", 50000), ("[쿠키커터_특별]", 5), ("[보물뽑기권]", 5), ("[스테미너]", 50), ("[경험의별사탕0006]", 30), ("[쿠키커터_마법]", 5),
        ("[경험의별사탕0005]", 100), ("[가속권_1분]", 10), ("[빨리감기태엽장치]", 5), ("[경험의별사탕0007]", 20), ("[선택상자_파우더_50개_8종]", 1),
        ("[토핑조각]", 100), ("[가속권_10분]", 10), ("[쿠키커터_특별]", 5), ("[쿠키커터_마법]", 10), ("[선택상자_희귀재료_건설_3종]", 10),
        ("[경험의별사탕0006]", 50), ("[선물생산건물_슬롯추가]", 5), ("[탐사익스프레스티켓]", 1), ("[프로필_이벤트098]", 1)],
  paid=None),
}
PASS["복귀"]["paid"] = [("[쿠키커터_특별]", 20)] + PASS["신규"]["paid"][1:9] + [("[강제레벨업_70레벨]", 1)] + PASS["신규"]["paid"][10:]
POINTS = [0, 300, 600, 900, 1200, 1500, 1800, 2100, 2400, 2700, 3000, 3300, 3600, 3900, 4200, 4500, 4800, 5200, 5600, 6000]
for key, spec in PASS.items():
    ev, pt = f"[이벤트_이벤트패스_{key}]", f"[{key}패스포인트]"
    ms = [p for p in A if p["sheet"] == "CustomEvent" and norm(p["new_row"].get("Id")) == ev]
    while len(ms) < len(spec["missions"]):
        n = len(ms) + 1
        ms.append(clone(ms[-1], dict(EventMissionId=f"[이벤트_이벤트패스_{key}_{n:02d}]", Order=str(n)), "시트 미션 21개 (기존 17개에서 추가)"))
    for p, (daily, req, val, fn, desc, point) in zip(ms, spec["missions"]):
        mission(p, req, val, fn, desc, daily)
        rewards(p, [(pt, point)])
        for c in ("ShortcutId", "ShortcutValue", "Name", "EventMissionTriggerRequirementTypes", "EventMissionTriggerRequirementValues", "RequirementImageResourceKey"):
            if p["new_row"].get(c):
                setv(p, c, "", note="이전 패스 미션의 숏컷·트리거 제거 (시트 미션으로 교체)")
    pm = [p for p in A if p["sheet"] == "EventPassMission" and norm(p["new_row"].get("Id")) == ev]
    for p in pm:
        idx = int(p["new_row"]["Index"]) - 1
        typ = p["new_row"]["MissionRewardType"]
        rewards(p, [(spec["free"] if typ == "FreeReward" else spec["paid"])[idx]])
        if typ != "FreeReward":
            p["pink"]["RequirementValues"] = "패스 상품 [샵_무한생존미니패스_duck] 임시 → 새싹/웰컴백 패스 상품 ID (패키지 담당)"
        rv = p["new_row"]["RequirementValues"].split("\n")
        rv[0] = f"{pt}, {POINTS[idx]}"
        setv(p, "RequirementValues", "\n".join(rv), p["pink"].get("RequirementValues"))
        p["pink"].pop("RewardIds", None) if not any(t in SHEET_TEMP for t in TOK.findall(p["new_row"]["RewardIds"])) else None

# ======================= (o) 빛의 탐험 =======================
#   RoadGacha(보드) 타입·시트가 패치 데이터에 없음 -> 최신 전리품 이벤트(지하명왕 전리품_06, GaugeGacha) 구조로 대체.
#   보드·칸·오브젝트·빛 범위(RoadGachaEventInfo/TileRate/Object/LightLevel)는 미반영 (브리핑 보고)
LOOT = "[이벤트_빛의탐험_세인트솔트]"
PT = "[전리품용활동포인트07]"
ROAD = "RoadGachaEvent 신규 타입·시트 미존재 → 기존 GaugeGachaEvent(전리품_06) 구조 임시. 보드/칸/오브젝트/빛 범위 데이터 필요"
pe = find("EventInfo", Id=LOOT)
setv(pe, "EventType", "GaugeGachaEvent", ROAD)
setv(pe, "EventCategoryId", "[업데이트 이벤트]")
setv(find("EventSchedule", EventId=LOOT), "EventScheduleId", "[neon1_빛의탐험_세인트솔트]", note="스케줄 ID 이벤트명 기준")
O_TASK = [  # req, value, point, desc, icon
    ("Multiple_EpisodeGroups_Land_Clear", "[에피소드_월드탐험], [에피소드_월드탐험_비스트이스트], [에피소드_월드탐험_운명의시간선], null, null, 1", 100, "월드탐험 아무곳이나 클리어 1회당"),
    ("DailyDungeon_Clear", "null, 1", 300, "오늘의 현상수배 클리어 1회당"),
    ("MineExplore_Complete_ExploreType", "null, 1", 1000, "광산 탐사 완료 1회당"),
    ("ArcadePvp_Attend", "1", 200, "아케이드 아레나 참여 1회당"),
    ("Expedition_Airballoon_Start", "1", 800, "곰젤리 열기구 보내기 1회당"),
]
ot = [p for p in A if p["sheet"] == "EventTaskInfo" and norm(p["new_row"].get("EventId")) == LOOT]
while len(ot) < len(O_TASK):
    n = len(ot) + 1
    ot.append(clone(ot[-1], dict(EventMissionId=f"[이벤트_빛의탐험_세인트솔트_{n}]", Order=str(n)), "시트 탐험 포인트 미션 5개 (기존 3개에서 추가)"))
for i, (p, (req, val, pt, desc)) in enumerate(zip(ot, O_TASK), 1):
    setv(p, "RequirementTypes", R(req, f"o{i}")); setv(p, "RequirementValues", val)
    setv(p, "RewardQuantity", str(pt)); setv(p, "RequirementDescription", desc)
    setv(p, "RewardLimitQuantity", "4000", note="시트 하루 상한 4,000")
    if i > 1:
        p["pink"]["RequirementImageResourceKey"] = "지하명왕 전리품 아이콘 임시 → 빛의 탐험 미션 아이콘"
O_CUM = [(10, [("[쿠키커터_마법]", 5), ("[비스킷_추가능력_재설정아이템]", 30)]),
         (50, [("[선택상자_특별토핑_세인트솔트_10종]", 5), ("[비스킷_추가능력_특수재설정아이템]", 20)]),
         (100, [("[뽑기재화_세인트솔트쿠키]", 1000), ("[뽑기재화_운명쿠키뽑기_기간제_neon]", 10), ("[칭호_이벤트_전리품_05]", 1)])]
for k, (need, pairs) in enumerate(O_CUM, 1):
    p = find("CustomEvent", EventMissionId=f"[이벤트_빛의탐험_세인트솔트_{k:02d}]")
    mission(p, "GaugeGachaReward_Count", f"{LOOT}, {need}", 1)
    p["pink"]["EventMissionClearRequirementTypes"] = "GaugeGachaReward_Count 임시 → 빛의 탐험 누적 전리품 REQ (RoadGacha 신규)"
    rewards(p, pairs)
BOX = {g: f"[보상_빛의탐험_세인트솔트_{g}전리품]" for g in ("일반", "고급", "희귀", "전설")}
O_BOX = {
 "일반": [("[뽑기재화_세인트솔트쿠키]", 100, 5), ("[크리스탈]", 100, 5), ("[무지개큐브]", 100, 5), ("[쿠키커터_특별]", 5, 2), ("[쿠키커터_마법]", 5, 2),
          ("[오색진주]", 200, 15), ("[찬란한빛조각]", 60, 15), ("[빨리감기태엽장치]", 5, 15), ("[토핑조각]", 20, 15), ("[보물뽑기권]", 3, 15),
          ("[가속권_1분]", 5, 15), ("[가속권_10분]", 5, 15), ("[코인]", 30000, 15), ("[설탕결정_마력]", 10, 15), ("[설탕결정_신속]", 10, 15),
          ("[비스킷_레벨업_레어]", 10, 15), ("[비스킷_레벨업_커먼]", 10, 15), ("[경험의별사탕0007]", 10, 15), ("[경험의별사탕0006]", 10, 15),
          ("[비스킷_추가능력_재설정아이템]", 10, 15)],
 "고급": [("[선택상자_에픽영혼석_112종_리트머스]", 1, 2), ("[뽑기재화_세인트솔트쿠키]", 200, 7), ("[크리스탈]", 200, 7), ("[무지개큐브]", 200, 7),
          ("[뽑기재화_운명쿠키뽑기_기간제_neon]", 2, 7), ("[토핑조각]", 50, 30), ("[찬란한빛조각]", 100, 30), ("[가속권_30분]", 5, 30),
          ("[영혼의조각_Epic]", 5, 30), ("[보물뽑기권]", 8, 30), ("[비스킷_추가능력_재설정아이템]", 20, 30), ("[비스킷_추가능력_특수재설정아이템]", 10, 20)],
 "희귀": [("[세인트솔트쿠키영혼석]", 3, 1), ("[세인트솔트쿠키영혼석]", 1, 2), ("[선택상자_슈퍼에픽영혼석_12종_포비돈요오드_1개]", 1, 5),
          ("[뽑기재화_세인트솔트쿠키]", 200, 5), ("[크리스탈]", 200, 5), ("[무지개큐브]", 200, 5), ("[뽑기재화_운명쿠키뽑기_기간제_neon]", 2, 6),
          ("[쿠키커터_특별]", 8, 10), ("[쿠키커터_마법]", 8, 10), ("[보물뽑기권]", 15, 25), ("[경험의별사탕0007]", 15, 25)],
 "전설": [("[세인트솔트쿠키영혼석]", 5, 1), ("[세인트솔트쿠키영혼석]", 2, 2), ("[선택상자_슈퍼에픽영혼석_12종_포비돈요오드_1개]", 3, 5),
          ("[뽑기재화_세인트솔트쿠키]", 500, 5), ("[크리스탈]", 500, 5), ("[무지개큐브]", 500, 5), ("[뽑기재화_운명쿠키뽑기_기간제_neon]", 5, 6),
          ("[쿠키커터_특별]", 10, 15), ("[쿠키커터_마법]", 10, 15), ("[보물뽑기권]", 30, 25), ("[경험의별사탕0007]", 50, 25)],
}
BOX_NAME = {"일반": "평범한 전리품 보물상자", "고급": "영롱한 전리품 보물상자", "희귀": "풍요로운 전리품 보물상자", "전설": "전설의 전리품 보물상자"}
for g, items in O_BOX.items():
    rr = sorted([p for p in A if p["sheet"] == "RandomReward" and norm(p["new_row"].get("Id")) == BOX[g]], key=lambda p: int(p["new_row"]["RateOrder"]))
    while len(rr) > len(items):
        drop(rr.pop(), f"(o) 시트 {g} 상자 구성 {len(items)}종")
    while len(rr) < len(items):
        rr.append(clone(rr[-1], dict(RateOrder=str(len(rr) + 1), Name=""), f"(o) 시트 {g} 상자 구성 {len(items)}종"))
    for n, (p, (t, q, w)) in enumerate(zip(rr, items), 1):
        v, why = T(t, f"RandomReward.{BOX[g]}#{n}")
        setv(p, "RateOrder", str(n)); setv(p, "GoodsId", v, why)
        setv(p, "MinimumQuantity", str(q)); setv(p, "MaximumQuantity", str(q)); setv(p, "GoodsWeight", str(w))
    setv(rr[0], "Name", BOX_NAME[g], note="전설 상자 이름은 가문구" if g == "전설" else "")
gi = find("EventGachaInfo", EventDataId=LOOT)
setv(gi, "RandomRewardIds", ", ".join(BOX[g] for g in ("전설", "희귀", "고급", "일반")), note="시트 상자 4등급")
setv(gi, "RateInfoIds", "[확률표문구_이벤트_전리품_최상급], [확률표문구_이벤트_전리품_상급], [확률표문구_이벤트_전리품_중급], [확률표문구_이벤트_전리품_하급]")
# 게이지 몬스터: 하급→일반(Bronze) · 중급 1~3→고급(Silver) · 중급 4~5→희귀(Gold) · 상급→전설(Special). 비용은 시트 Monster_02 기준
for p in [p for p in A if p["sheet"] == "GaugeGachaEvent" and norm(p["new_row"].get("Id")) == LOOT]:
    gid = p["new_row"]["GaugeGachaId"]
    n = int(re.search(r"몬스터_(\d+)_", gid).group(1))
    g, chest, cost = (("일반", "Bronze", 320) if "하급몬스터" in gid else ("전설", "GaugeGacha_Special", 960) if "상급몬스터" in gid
                      else ("고급", "Silver", 480) if n <= 3 else ("희귀", "Gold", 640))
    setv(p, "RewardIds", BOX[g]); setv(p, "RewardChestType", chest); setv(p, "GaugeRequirementCount", str(cost))
    p["pink"]["GaugeGachaId"] = "게이지 몬스터 임시 → RoadGachaObject(칸 오브젝트, 시트 A-4) 신규 구조로 대체"

# ======================= (j) 비스킷 대장간 속성 =======================
# 2026-12-11 develop(309b8c232)에 SixthAnniversary BeascuitAttribute 행이 등록됨 -> 복제 행은 빼고, 기존 행의 비용·숏컷만 이번 가데이터 6주년 코인/대장간으로 수정
ba = find("BeascuitAttribute", AcquirementType="SixthAnniversary")
drop(ba, "develop에 SixthAnniversary 행이 이미 등록됨 (중복 키) → 기존 행 수정으로 전환")
BA_SET = {"AnotherResetCostItemIds": "[6주년_이벤트코인]", "AnotherSpecialResetCostItemIds": "[6주년_이벤트코인]",
          "AnotherResetShortcutValue": "[이벤트_6주년_비스킷_대장간]"}
cur = [r for (f, s_, _), r in D["rows"].items() if f == "BeascuitData" and s_ == "BeascuitAttribute" and r.get("AcquirementType") == "SixthAnniversary"]
assert len(cur) == 1
P["modify"] = [m for m in P["modify"] if m["sheet"] != "BeascuitAttribute"]
P["modify"].append(dict(file="BeascuitData", sheet="BeascuitAttribute", match={"AcquirementType": "SixthAnniversary"}, set=BA_SET,
                        old={k: cur[0].get(k, "") for k in BA_SET}))
for k, v in BA_SET.items():
    LOG.append(dict(label="(j) 6주년 비스킷 대장간", file="BeascuitData", sheet="BeascuitAttribute", key="SixthAnniversary", col=k,
                    old=cur[0].get(k, ""), new=v, note="기존 행 수정 (5주년 코인·대장간 → 6주년)"))

# ---------- summary ----------
json.dump(P, open(EV + "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(dict(log=LOG, missing=dict(MISSING)), open(EV + "sheet_log.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("rows", len(A), "changes", len(LOG))
print(Counter(x["label"] for x in LOG))
print("missing ->", dict(MISSING))
print("pink cells", sum(len(p["pink"]) for p in A))
