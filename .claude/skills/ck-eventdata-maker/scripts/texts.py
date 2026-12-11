"""Event text source: [이벤트] 킹덤 이벤트문구 검토 및 관리 시트
https://docs.google.com/spreadsheets/d/1UXglVu9NZqQed0x5_G74BjfM4Sw5uSQQATlkNRFoGH8
Rule (user, 2026-12-07): use '스토리 파트 검토 문구' when filled, otherwise '기획 초안 문구'.
Milestone tabs: 'Neon빌드 (6주년)', 'Neon빌드 (루틴)'. Read 2026-12-07: story column empty everywhere -> draft used.
Each entry: (label, tab!row, source column, file, sheet, match, {col: value}, note)
Line breaks: a real newline in the sheet or a literal \\n becomes the literal two-char "\\n" used by the data;
Name gets the line joined with a space, NameForMultiline keeps the break.
"""
BS = chr(92)
NLX = BS + "n"          # literal \n as stored in the data cells
D, S = "기획 초안", "스토리 검토"
T6, TR = "Neon빌드 (6주년)", "Neon빌드 (루틴)"

def title(t):
    t = t.replace(NLX, "\n")
    return {"Name": " ".join(x.strip() for x in t.split("\n")), "NameForMultiline": NLX.join(x.strip() for x in t.split("\n"))}

def desc(d1, d2=None):
    return {"EventSummary": d1, "EventDescription": d2 or d1}

def item(name, description=None):
    out = {"Name": name, "NameForMultiline": name, "ShopNameForMultiline": name}
    if description:
        out["Description"] = description
    return out

COIN_TBD = "6주년 주화 이름 미정(시트: 000 코인) → 스토리 확정 이름으로 교체"
TEXTS = [
    # ---- event title & description (EventInfo) ----
    ("(b) 6주년 페스티벌 홀", f"{T6}!G11", D, "EventData", "CustomEvent", {"EventMissionId": "[이벤트_6주년_페스티벌_홀_01]"},
     {"MissionDescription": "6주년 페스티벌" + NLX + "즐기러 가기"}, None),
    ("(c) 6주년 코인 모으기", f"{T6}!G13:G14", D, "EventData", "EventInfo", {"Id": "[이벤트_6주년_코인모으기]"},
     dict(title("6주년 페스티벌\n000 코인 모으기 이벤트"), **desc("다양한 미션과 이벤트를 수행하고, 000 코인을 모아 풍성한 보상으로 교환하세요!")), COIN_TBD),
    ("(d) 6주년 보드게임(주사위)", f"{T6}!G16:G17", D, "EventData", "EventInfo", {"Id": "[이벤트_6주년_주사위]"},
     dict(title("타임쉐도우 쿠키의 행운 주사위"), **desc("매일매일 주사위를 굴리고, 푸짐한 보상도 받아가세요~")), None),
    ("(e) 6주년 룰렛", f"{T6}!G19:G20", D, "EventData", "EventInfo", {"Id": "[이벤트_6주년_룰렛]"},
     dict(title("빙글빙글 페스티벌 룰렛!"), **desc("페스티벌 룰렛을 돌리고 다양한 선물을 받아가세요!")), None),
    ("(g) 6주년 전용 뽑기", f"{T6}!G22", D, "GachaShopData", "GachaShopGroup", {"GroupName": "6주년 페스티벌 프리미엄 뽑기"},
     {"GachaTabName": "6주년 페스티벌 프리미엄 뽑기", "GroupName": "6주년 페스티벌 프리미엄 뽑기"}, None),
    ("(h) 6주년 타이틀 퍼즐", f"{T6}!G25", D, "EventData", "EventInfo", {"Id": "[이벤트_6주년_타이틀조각모음]"}, title("6주년 전시회 이벤트"), None),
    ("(j) 6주년 비스킷 대장간", f"{T6}!G28", D, "EventData", "EventInfo", {"Id": "[이벤트_6주년_비스킷_대장간]"}, title("6주년 페스티벌 비스킷 대장간"), None),
    ("(k) 6주년 추억 회상", f"{T6}!G31", D, "EventData", "EventInfo", {"Id": "[이벤트_6주년_추억회상]"},
     title("쿠키런: 킹덤과 함께한 2026!"), "시트 '쿠키런 : 킹덤'(콜론 앞 공백)은 5주년 데이터 표기 '쿠키런: 킹덤'으로 맞춤"),
    ("(i) 6주년 선물상자 쌓기", f"{T6}!G34:G36", D, "EventData", "EventInfo", {"Id": "[이벤트_6주년_선물상자쌓기]"},
     dict(title("모두와 함께 선물상자를 모아보자!"), **desc("6주년 기념 선물상자 쌓기", "매일 출석 보상도 받고, 스탬프를 모아 선물 상자도 받아보세요!")),
     "desc1이 이벤트명처럼 보여 EventSummary에 넣으면 어색함 → 스토리 검토 때 title/desc1 위치 확인"),
    ("(l) 새싹 패스", f"{TR}!G7", D, "EventData", "EventInfo", {"Id": "[이벤트_이벤트패스_신규]"}, title("새로운 모험의 시작!\n새싹 패스"), None),
    ("(m) 웰컴백 패스", f"{TR}!G10", D, "EventData", "EventInfo", {"Id": "[이벤트_이벤트패스_복귀]"}, title("다시 만나 반가워요!\n웰컴백 패스"), None),
    ("(n) 하우징 가이드", f"{TR}!G13:G14", D, "EventData", "EventInfo", {"Id": "[이벤트_하우징_01]"},
     dict(title("쿠키들과 함께 북적북적!\n쿠키 하우스 꾸미기 이벤트"), **desc("쿠키들이 생활하는 집을 직접 꾸미고 관리해 보세요!")), None),
    # ---- items (ItemData.Item) : '작성 완료된 아이템 이름/디스크립션 가져오기' columns ----
    ("공용 아이템·핫타임 (6주년)", f"{T6}!H44:I44", D, "ItemData", "Item", {"Id": "[6주년_이벤트코인]"},
     item("6주년 페스티벌 000 코인", "6주년 페스티벌에 참여하는 쿠키들에게 나눠주는 청사과 코인. 곰젤리 마을에서 열리는 6주년 페스티벌에서 사용할 수 있다. 수식어수식어 이 코인으로 다양한 이벤트와 보상을 잔뜩 누려보자!"),
     "주화 이름(000)·수식어 미정, 설명에 5주년 '청사과 코인' 남음 → 스토리 확정 문구로 교체"),
    ("공용 아이템·핫타임 (6주년)", f"{T6}!H45:I45", D, "ItemData", "Item", {"Id": "[쿠키커터_확률업_6주년]"},
     item("6주년 페스티벌 커터카드", "쿠키런: 킹덤 6주년을 맞아 위치, 비스트, 각성에인션트, 에인션트, 드래곤, 레전더리, 슈퍼에픽 등급 쿠키를 불러낼 확률을 높여주는 신비한 카드. 6년 동안 쌓아온 우정과 인연, 운명이 카드 안에 오롯이 담긴 걸까? 오색찬란한 카드가 묘하게 반짝인다."), None),
    ("공용 아이템·핫타임 (6주년)", f"{T6}!H46:I46", D, "ItemData", "Item", {"Id": "[6주년_주사위]"},
     item("데굴데굴 행운 주사위", "지금까지 끈기 있게 달려왔네요. 6년 동안 다 같이 모험할 수 있어서 기뻤어요~ 데굴데굴 주사위를 굴리고 게임보드 위를 신나게 달려봐요. 또 함께 새로운 모험을 떠나는 거예요! ...아직도 내가 청사과 요정 쿠키로 보여? 꺄하하!"),
     "마지막 문장 '청사과 요정 쿠키'는 5주년 스킨 표현 → 6주년(타임쉐도우) 표현으로 교체 확인"),
    ("공용 아이템·핫타임 (6주년)", f"{T6}!H47:I47", D, "ItemData", "Item", {"Id": "[수집아이템_타임쉐도우스킨_6주년]"},
     item("타임쉐도우 쿠키의 00000", "타임쉐도우 쿠키가 6주년 페스티벌을 위해 특별히 준비한 000. 설명설명영역. 4개를 모으면 0000로 변장한 타임쉐도우맛 쿠키의 스킨을 살 수 있을 것 같다!"),
     "수집품 이름·설명 자리표시(000, 설명설명영역) → 스토리 확정 문구로 교체"),
    # ---- hall NPC lines ----
    ("(b) 6주년 페스티벌 홀", f"{T6}!G80", D, "EventData", "AnniversaryHallNpcInfo", {"CharacterId": "[3주년이벤트홀_다람쥐상인NPC]"}, {"CharacterTouchDialog": "성대한 축제가 열렸찌~"}, None),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G81", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_01]"}, {"RandomEventDialog": "특별 상점에서" + NLX + "잔뜩 사버렸찌..."}, None),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G82", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_02]"}, {"RandomEventDialog": "000 코인으로" + NLX + "6주년 비스킷도 살 수 있찌!"}, COIN_TBD),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G83", D, "EventData", "AnniversaryHallNpcInfo", {"CharacterId": "[마에스트로설탕노움]"}, {"CharacterTouchDialog": "즐거운 파티로군~!"}, None),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G84", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_03]"}, {"RandomEventDialog": "페스티벌 뽑기에서" + NLX + "새로운 친구들을 많이 만나길 바라네!"}, None),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G85", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_04]"}, {"RandomEventDialog": "6주년 비스킷은" + NLX + "축제 기간동안만 재설정이 가능하다지?"}, None),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G86", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_05]"}, {"RandomEventDialog": "유령 마을은 오랜만이네요"},
     "화자가 석류마을 쿠키 → 블루베리맛 쿠키로 바뀜. CookieID는 [무녀맛쿠키2] 그대로 → 화자 NPC 교체 필요([블루베리맛쿠키]는 전시회 NPC로 이미 사용 중)"),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G87", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_06]"}, {"RandomEventDialog": "전시회의 퍼즐을 맞추면" + NLX + "풍성한 선물을 준다고 해요."}, None),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G88", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_07]"}, {"RandomEventDialog": "000 코인으로 6주년 비스킷을" + NLX + "재설정하러 가야겠어요"}, COIN_TBD),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G89", D, "EventData", "AnniversaryHallNpcInfo", {"CharacterId": "[마스코트청사과맛쿠키NPC]"}, {"CharacterTouchDialog": "6주년 페스티벌에" + NLX + "어서와-"},
     "화자 스킨ver 타임쉐도우 쿠키. CharacterId는 5주년 [마스코트청사과맛쿠키NPC] 그대로 → 타임쉐도우 NPC 리소스로 교체 필요"),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G90", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_08]"}, {"RandomEventDialog": "오늘도 잊지말고" + NLX + "선물상자에서 보상을 받아봐"},
     "화자 스킨ver 타임쉐도우 쿠키. CookieID는 [청사과요정쿠키NPC] 그대로 → 교체 필요"),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G91", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_09]"}, {"RandomEventDialog": "축제! 즐겨주겠어!"},
     "화자가 두리안 스태프 → 분홍 곰젤리로 바뀜. CookieID는 [두리안스태프NPC] 그대로 → 분홍 곰젤리 NPC ID 필요"),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G92", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_10]"}, {"RandomEventDialog": "목표는 대박판이다!\n주사위를 잔뜩 던지라구!"}, None),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G93", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_11]"}, {"RandomEventDialog": "행복한 축제에서" + NLX + "소중한 친구를 기다리고 있어!"}, None),
    ("(b) 6주년 페스티벌 홀", f"{T6}!G94", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_페스티벌_홀_대사_12]"}, {"RandomEventDialog": "룰렛을 돌리고" + NLX + "선물을 받았어!"}, None),
    # ---- biscuit forge NPC ----
    ("(j) 6주년 비스킷 대장간", f"{T6}!G105", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_비스킷_대장간_대사_01]"}, {"RandomEventDialog": "미션을 진행하고, 비스킷을 완성해 봐!"}, None),
    ("(j) 6주년 비스킷 대장간", f"{T6}!G106", D, "EventData", "EventDialog", {"DialogId": "[이벤트_6주년_비스킷_대장간_대사_02]"}, {"RandomEventDialog": "강력한 비스킷이 만들어졌어!"}, None),
]
# texts with no target row in this draft (kept for the briefing)
UNAPPLIED = [
    (f"{T6}!G7", "title", "6주년 기념 감사 이벤트", "데이터 위치 없음: 해당 이벤트를 특정할 수 없음(배너 문구로 추정). 출석 이벤트라면 EventInfo [이벤트_출석_6주년1차] Name에 반영"),
    (f"{T6}!G10", "title", "다함께 즐겨요!\\n쿠키런: 킹덤 6주년 페스티벌!", "데이터 위치 없음: 5주년도 데이터 Name과 다름(배너/이미지 문구)"),
    (f"{T6}!G23", "desc1", "6주년 페스티벌 커터카드을 사용하여 \\n페스티벌 뽑기를 즐겨보세요!", "데이터 위치 없음(뽑기 화면 이미지 문구로 추정). '카드을' 조사 오류 → '카드를'"),
    (f"{T6}!H48:I48", "아이템", "전설 6주년 스페셜 비스킷 선택상자", "대상 아이템 없음: 지금은 5주년 선택상자를 임시 ID로 사용. 6주년 선택상자 생성 시 반영"),
    (f"{T6}!G56", "칭호", "{6주년 기념 주화 이름} 파티", "대상 칭호 없음: [칭호_이벤트_5주년누적코인] 임시 사용. 칭호 생성 시 반영"),
    (f"{T6}!G57", "칭호", "타임쉐도우 쿠키와 축제를", "대상 칭호 없음: [칭호_이벤트_5주년상점] 임시 사용"),
    (f"{T6}!G58", "칭호", "주사위의 지배자", "대상 칭호 없음: [칭호_이벤트_5주년주사위] 임시 사용"),
    (f"{T6}!G65", "프로필", "6주년을 축하해! 타임쉐도우 쿠키 프로필", "대상 프로필 없음: [프로필_이벤트081] 임시 사용"),
    (f"{T6}!G107", "대장간 대사", "비스킷을 더욱 강하게 만들어보자!", "데이터 행 없음: 대장간 대사는 2행(_01, _02)만 있음(5주년과 같음). 3번째 상태 대사가 필요하면 개발 확인"),
    (f"{TR}!G16~G49", "루틴", "빛의 탐험·쿠토체스·스킨/아이싱 뽑기·챔피언스 리그 등", "이번 가데이터 범위 밖(빛의 탐험 제외, 루틴 이벤트 미작업)"),
]
