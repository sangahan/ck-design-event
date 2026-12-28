---
name: ck-eventdata-maker
description: 쿠키런 킹덤 복제형 이벤트(작년/지난 빌드 이벤트를 행 복제해 만드는 이벤트)의 가데이터(초안 데이터)를 ck-patch-data-5 protobuf 워크북에 만드는 팀 공용 스킬. 원본은 건드리지 않고 protobuf/<날짜_시각>_이벤트파일/ 폴더에 <원본명>_clude.xlsx 사본을 만들어 행을 추가하고, 작업 행·시트탭은 노란색, 임시 ID는 분홍+굵게 표시하며, 같은 폴더에 <날짜_시각>_작업브리핑.xlsx(추가 행 위치, 임시 ID, 주의사항)를 만든다. 사용자가 ck-eventdata-maker(이전 이름 ck-eventdata-draft)를 부르거나, 이벤트 가데이터/초안 데이터/이벤트 데이터 초안 생성, 지난 이벤트 복제해서 이번 빌드 데이터 만들기, 주년 이벤트 데이터 교체, 밸런스/보상 시트 값으로 가데이터 갱신·덮어쓰기를 언급하면 반드시 이 스킬을 사용한다. 밸런스 시트가 있으면 복제 계획 위에 시트의 미션·보상·밸런스 값을 덮어쓰고, 없으면 복제값으로 만든다.
---

# 이벤트 가데이터 초안 생성 (_clude 사본 방식)

사용자는 Claude가 한 작업을 확인하고 원본에 직접 적용할 책임이 있다. 그래서 **원본 워크북은 절대 수정하지 않고**, 확인하기 쉬운 사본과 브리핑을 만든다.

## 작업 규칙 (사용자 확정, 2026-12-07)

1. **원본 직접 수정 금지.** 작업한 엑셀은 `<원본파일명>_clude.xlsx`로 따로 만든다(예: `EventData_clude.xlsx`). 모두 `ck-patch-data-5/protobuf/<YYYYMMDD_HHMM>_이벤트파일/` 폴더에 모은다(예: `20261207_1201_이벤트파일`). 시각은 작업 시작 시점의 현재 시각이다.
2. **작업 표시 = 노란색.** 데이터를 넣은 시트는 시트탭을 노란색으로, 추가한 행은 행 전체를 노란색으로 칠한다. 기존 행을 고쳤으면 고친 셀을 노란색으로 칠한다.
3. **임시 ID = 분홍 + 굵게.** 실보상·리소스가 준비되지 않아 기존 ID를 임시로 넣은 셀은 분홍색으로 칠하고 글자를 굵게 한다. 없는 ID를 지어내서 넣지 않는다. 기존 ID를 임시로 넣고 반드시 보고한다.
4. **작업 브리핑.** 같은 폴더에 `<YYYYMMDD_HHMM>_작업브리핑.xlsx`를 만든다.
   - 시트 `작업내역`: 이벤트명, 파일, 시트, 추가한 엑셀 행 번호 범위, 행 수, ID, 기존 행 수정 내역.
   - 시트 `임시ID_주의사항`: 임시 ID 요약(임시값 → 교체할 실보상), 주의사항(확정 사항, 미구현·보류, 확인 권장, 신규 리소스 키, ID 충돌 재확인 대상), 임시 ID 셀 전체 위치.
5. **ID가 "있다"는 것은 `origin/develop`에 머지돼 있다는 뜻이다** (2026-12-23 추가). 작업 전에 `git fetch` 후 `origin/develop`의 `text/*.toml` 정의(`Id`/`GoodsId` 등)로 확인한다(`git grep ... origin/develop -- text/`). feature 브랜치에만 있는 ID(예: 2026-12 `[파우더_공용]` 계열, `feature/neon-dailydungeon-and-levelup`에만 있음)는 넣지 않는다. 원본에 넣으면 동기화 오류가 난다. 기존 값을 그대로 두고 브리핑 "보류"에 "브랜치 머지 후 교체"로 적는다. validate는 참조 ID가 있는지 검사하지 않으므로, 쓰고 나서 바뀐 줄의 ID가 모두 `origin/develop`에 정의돼 있는지 따로 확인한다.
6. **보상 칸 수는 기획서 형태를 따른다** (2026-12-23 추가). 미션에 보상을 넣거나 바꾸기 전에 이벤트 Figma 기획서에서 그 미션 UI에 보상을 몇 종까지 표시하는지 확인한다(예: 출석 이벤트는 일차마다 1종). 데이터 칸이 쉼표로 여러 개를 받더라도 기획서가 1종이면 **추가하지 말고 교체**한다. 기획서에서 확인하지 못하면 같은 이벤트·선례 행의 보상 종 수를 따르고, 늘려야 하면 사용자에게 확인한다. 보상을 바꾸면 밸런스 시트에도 같은 값을 맞춘다(사용자가 시트 갱신을 요청한 경우).

7. **미션 문구의 요구치는 `{n}` 인자로 쓴다** (2026-12-28 추가). `MissionDescription`(CustomEvent·CustomGroupEvent), `RequirementDescription`(EventTaskInfo)에 요구 카운트를 숫자로 박지 않는다(예: `킹덤 아레나 10회 참여하기` → `킹덤 아레나 {0}회 참여하기`). `n`은 Requirement 값 리스트(`EventMissionClearRequirementValues` / `RequirementValues`)를 0부터 센 번호다. 미션 카운트를 바꿔도 번역키를 다시 만들 필요가 없어 밸런스 수정이 쉬워진다.
   - 번호 기준: `RequirementData` Requirement 시트의 `RequiredCountIndex`(요구 카운트 위치)와 `GameDataParameterType`의 `RawValue` 위치. 같은 Requirement를 쓰는 기존 이벤트 문구의 `{k}`와 맞는지 확인한다(예: `PVP_Attend` {0}, `Land_Clear` {1}, `DailyDungeon_Clear` {1}, `Multiple_EpisodeGroups_Land_Clear` {5}, `Cookie_Level` 명수 {2}·레벨 {0}).
   - 요구치로 읽히는 숫자만 바꾼다: 숫자 뒤에 회·개·번·명·바퀴·레벨·대·칸 등이 붙거나 앞에 `레벨`이 있는 경우. `1일차`, `3층`, `100시간`(값은 초 단위 360000)처럼 값과 표기가 다르면 그대로 두고 브리핑 '확인 권장'에 적는다.
   - 임시 REQ로 채운 행(신규 REQ 대기, 예: (n) 하우징 가이드)은 문구와 REQ가 맞지 않으니 손대지 않는다.
8. **비어 있는 ShortcutId/ShortcutValue는 기존 행을 참고해 채운다** (2026-12-28 추가). 유저가 미션에서 바로가기로 이동해야 달성이 쉽다. 같은 Requirement·비슷한 값의 기존 행에서 찾고, 지어내지 않는다. 우선순위:
   1. 같은 REQ + 같은 값 형태의 기존 행 (현행 EventData 먼저, 없으면 zArchiveEventData). 전례의 ShortcutValue가 그 행 요구값 안의 값이면 이번 행의 같은 자리 값으로 바꿔 넣고, 요구값과 무관한 특정 대상(예: 지난 한정뽑기 `[퍼플한정뽑기]`)이면 쓰지 않는다.
   2. 값이 이벤트 ID인 REQ: 그 이벤트를 ShortcutValue로 쓰는 기존 숏컷(예: `[숏컷_n주년페스티벌_룰렛화면]` + `[이벤트_6주년_룰렛]`). 전용 숏컷이 없으면 `[숏컷_이벤트화면]` + 이벤트 ID.
   3. 같은 REQ의 다른 값 형태 행 중 ShortcutValue가 빈 숏컷.
   4. `RequirementData`의 기본 `ShortcutId`. 단 값이 `null`(아무 대상)인데 대상이 필요한 숏컷(`[숏컷_Requirement_*]`, `*포커싱`)은 쓰지 않는다.
   5. 유사 REQ 전례(예: `Land_Clear null, n` → `Multiple_EpisodeGroups_Land_Clear`의 `[숏컷_월드맵화면]`).
   - 못 찾으면 비워 두고 브리핑 '미기입'에 적는다. 3~5로 넣은 값은 '확인 권장'으로 따로 적는다.
   - 숏컷을 넣지 않는 행: 자기 이벤트 화면 안에서 진행하는 미션(요구값에 자기 이벤트 ID가 있음: 코인 누적, 보드게임 완주, 미션 n개 완료 등), 출석(`Attendance*`).
   - 넣은 숏컷 ID가 `origin/develop`의 ShortcutData에 정의돼 있는지 확인한다.
   - 스크립트: `scripts/mission_text_shortcut.py`(제안 생성) → `scripts/apply_cells.py`(기존 행 셀 수정). 새 행을 복제할 때도 `plan.py`·`sheet_apply.py` 다음에 같은 규칙으로 검사한다.

브리핑 주의사항에 반드시 넣을 것 (2026-12-07 추가):
- **재사용한 이전 시즌 리소스 키**(BGM, 아이콘, 프리팹, 버튼 리소스 등 분홍이 아닌 값)를 목록으로 남긴다. `briefing.py`의 "3. 재사용한 이전 시즌 리소스 키"가 자동으로 모은다.
- **신규 Enum이 필요한 항목.** 주년/시즌마다 값이 하나씩 추가되는 Enum(예: `BeascuitAcquirementType` FourthAnniversary→FifthAnniversary→SixthAnniversary, `PassiveItemTag`)을 선례로 확인한다. 필요한 값은 **새 행으로 추가**하고, 이전 시즌 행을 덮어쓰지 않는다. Enum이 아직 없으면 해당 셀을 분홍으로 두고, "담당자 Enum 추가 후 유효"라고 적고, validate 실패 1건을 예상 오류로 기록한다.
- 담당자가 만들 RequirementType·Enum, 개발 확인이 필요한 구조(예: 일일 미션 여러 행 합산)는 "개발 확인 필요"로 구분해 적는다.

부수 규칙:
- `_clude.xlsx`는 이름이 `Data.xlsx`로 끝나지 않아서 패처가 읽지 않는다. 작업 폴더는 `.git/info/exclude`에 `protobuf/*_이벤트파일/`를 넣어 git에 나타나지 않게 한다. 커밋하지 않는다.
- `text/`는 만들지 않는다. 원본 `protobuf/`와 `text/`는 작업 전후 모두 clean이어야 한다(`git status`로 확인).

## 이벤트 문구 (2026-12-07 추가)

문구는 구글 시트 **[이벤트] 킹덤 이벤트문구 검토 및 관리 시트**를 따른다.
https://docs.google.com/spreadsheets/d/1UXglVu9NZqQed0x5_G74BjfM4Sw5uSQQATlkNRFoGH8
- 마일스톤마다 탭이 따로 있다(예: `Neon빌드 (6주년)`, `Neon빌드 (루틴)`). 이번 빌드 탭을 모두 읽는다. 시트를 읽기 전에 `anthropic-skills:google-workspace` 스킬을 로드하고, 읽기만 한다.
- **기준:** "스토리 파트 검토 문구"가 채워져 있으면 그것을 쓴다. 비어 있으면(`-`, 공백) "기획 초안 문구"를 쓴다. 아이템은 "작성 완료된 아이템 이름/디스크립션 가져오기" 칸을 쓴다. 스토리 칸이 나중에 채워지면 다시 반영한다.
- **데이터 위치** (5주년 탭과 데이터를 대조해 확인):

  | 시트 구역 | 데이터 |
  |---|---|
  | 이벤트 title | EventInfo `Name`(줄바꿈은 공백), `NameForMultiline`(줄바꿈은 `\n`). 뽑기는 GachaShopGroup `GachaTabName`/`GroupName` |
  | 이벤트 desc1 / desc2 | EventInfo `EventSummary` / `EventDescription`(desc2가 `-`이면 둘 다 desc1). 홀 desc1은 홀 CustomEvent 일일 미션 `MissionDescription` |
  | 이벤트 아이템 | ItemData Item `Name`, `NameForMultiline`, `ShopNameForMultiline`, `Description` |
  | 칭호 / 프로필 | 해당 칭호·프로필 아이템의 `Name` 계열 |
  | NPC 대사 | 기본 대사 = AnniversaryHallNpcInfo `CharacterTouchDialog`, 컨텐츠 대사 = EventDialog `RandomEventDialog`(기존 줄바꿈 위치 유지) |
  | 대장간 대사 | EventDialog `RandomEventDialog` |
- 문구 목록은 `scripts/texts.py`(시트 위치, 기준 칸, 대상 행, 값, 메모)에 적고, `plan.py`가 적용한다. 자리표시(`000`, `수식어`, 이전 시즌 표현)가 남은 칸은 분홍으로 표시한다.
- 데이터 위치가 없는 문구(배너·이미지 문구), 대상 아이템이 아직 없는 문구(임시 ID로 대신한 칭호·프로필·선택상자)는 넣지 않고 `UNAPPLIED`에 사유와 함께 남긴다.
- 화자가 바뀐 NPC 대사는 대사만 바꾸고, NPC ID를 교체해야 한다고 메모한다.
- 브리핑에 `문구 반영` 시트를 만든다: 반영한 문구(이전 값 → 반영 값, 노랑 = 변경, 분홍 = 자리표시)와 반영하지 못한 문구.

## 밸런스(보상) 시트 반영 (시트가 있을 때, 2026-12-08 추가)

초안을 만들 때 밸런스 시트가 **있을 때도, 없을 때도** 있다. 먼저 사용자에게 받은 링크나 대화에서 시트가 있는지 확인한다.
- **없으면:** 복제 계획(`plan.py`)의 값 그대로 만든다. 지금까지의 파이프라인과 같다.
- **있으면:** 복제 계획 위에 시트의 미션·보상·밸런스 값을 덮어쓴다(`sheet_apply.py`). 이미 만든 가데이터를 시트 값으로 갱신해 달라는 요청도 이 방법으로, **새 타임스탬프 폴더**에 다시 만든다(이전 폴더는 지우지 않고, 브리핑에 "대체됨"이라고 적는다).

시트 읽기
- 시트를 읽기 전에 `anthropic-skills:google-workspace` 스킬을 로드한다. 읽기만 한다.
- 큰 시트는 Drive export가 실패한다("File too large"). `get_spreadsheet`로 탭 목록을 받고, 이벤트 탭마다 `get_values`로 읽는다(예: `'N빌드_(a)_6주년 출석 이벤트'!A1:AJ300`).
- 시트 형식(예: 2027 N빌드 보상 시트 `1mLnvHZAqgZ0Dy1vTLsK-XTJ1V4iSbVjkBdArO6yO-u0`): 이벤트별 탭 `(a)~(o)`, 탭마다 미션 표(ReqType, ReqValue, 보상1·수량1, 보상2·수량2), 상점 품목표(ID, 언락 조건, 초기화 조건, 개수, 가격, 재고량), 판·확률표 등이 있다. `#임시 ID 목록` 탭은 시트 작성자가 아직 없는 ID와 임시로 쓴 기존 ID를 적어 둔 곳이다. `N빌드_보상 총합`, `(b) 개요`의 합계 표는 참고용이라 데이터에 넣지 않는다.

덮어쓰기 규칙 (사용자 확정)
1. **임시 ID나 REQ를 지어내지 않는다.** 시트에 적힌 ID가 데이터(`text/` 인덱스)에도, 이번 초안이 복제로 만든 6주년 행에도 없으면, 비슷한 기존 ID를 넣고 분홍으로 표시하고 `"기존값 → 만들어야 할 것"`을 적는다(`sheet_apply.py`의 `PH`). 시트 `#임시 ID 목록`에서 "기존 ID 임시 사용"이라고 한 것은 그대로 쓰되 분홍으로 둔다(`SHEET_TEMP`).
2. **REQ는 `EnumData` EnumList의 `EnumType = RequirementType`에 있는 값만 쓴다.** 시트에 "신규 RequirementType 필요"라고 돼 있거나 Enum에 없는 REQ는 넣지 않는다. 복제 행의 기존 조건을 분홍으로 두거나 그 행을 빼고, 브리핑의 "반영하지 않은 것"에 적는다. `sheet_apply.py`의 `T()`/`R()`은 없는 값을 만나면 멈춘다(지어낸 값이 섞이지 않게).
3. **시트와 데이터의 행 수가 다르면 구조를 시트에 맞춘다.** 미션·상품·퍼즐 그룹이 늘면 같은 이벤트의 비슷한 행을 복제해 추가하고(`clone`), 줄면 행을 뺀다(`drop`). 새 행의 키 번호는 **기존 데이터와 이번 계획 안의 번호 모두**의 최대값 다음으로 매긴다(2026-12-08 ShopSlotItem 번호가 계획 안의 번호와 겹쳐 validate가 실패한 적 있음).
4. **시트와 데이터 표현이 다를 때:** 시트의 "칸 +2/-2" 같은 이동 칸에 적힌 아이템처럼 데이터 구조에 없는 값은 넣지 않는다. 시트 값이 복제값과 같으면 바꾸지 않는다.
5. **숏컷·트리거:** 미션을 다른 미션으로 바꾸면 이전 미션의 ShortcutId·트리거를 지운다. 새 미션에는 같은 REQ·화면을 쓰는 기존 행의 숏컷을 찾아 넣는다(예: 6주년 하위 이벤트는 `[숏컷_n주년페스티벌_*]` + ShortcutValue = 해당 이벤트 ID).
6. **기간:** 시트 탭의 이벤트 기간이 복제값과 다르면 EventSchedule을 시트에 맞춘다(별칭 `##..._end##` 사용).
7. **수식으로 매기는 ID·순번**(예: 타이틀 퍼즐 최종 미션 EventMissionId·Order)은 행을 빼면 번호가 당겨진다. 수식을 덮어쓰지 말고 계획값을 수식 결과에 맞춘다(참조하는 곳이 없는지 확인).
8. 모든 변경은 `sheet_log.json`에 남기고, 브리핑에 `시트 반영` 시트(이전 값 = 복제값 → 반영 값, 행 추가/삭제, 분홍 = 시트 ID가 없어 기존 ID로 넣은 셀)를 만든다. 주의사항에는 "시트 ID 중 미등록 → 기존 ID 임시"와 "시트에서 반영하지 않은 것"(신규 타입 이벤트, 신규 REQ, 확률표 등)을 반드시 적는다.
9. **원본에 같은 키가 이미 등록돼 있으면 복제하지 않는다** (2026-12-11 추가). 초안 사이에 담당자가 실제 행을 넣는 일이 있다(예: develop에 SixthAnniversary BeascuitAttribute 행이 등록돼 validate가 중복 키로 실패). `plan.py` 출력의 `key exists`를 확인하고, 그 행은 `drop`한 뒤 필요한 칸만 `P["modify"]`로 바꾼다(노랑). 담당자가 넣은 리소스 키·기간 등은 유지하고, 바꾼 칸을 브리핑에 적는다.
10. **신규 타입 이벤트는 가장 가까운 기존 이벤트를 복제해 만들 수 있는 부분만 넣는다** (2026-12-11 추가). 예: (o) 빛의 탐험(RoadGachaEvent, 데이터 시트 없음)은 최신 전리품 이벤트 `[이벤트_가챠_전리품_06]`(GaugeGachaEvent)을 복제해 EventInfo·Schedule·포인트 아이템·포인트 미션(EventTaskInfo)·누적 보상·상자 RandomReward·EventGachaInfo를 시트 값으로 채웠다. 신규 구조를 대신하는 행(게이지 몬스터, 임시 REQ, EventType)은 분홍으로 두고, 신규 시트에 들어갈 값(보드·칸 확률·오브젝트·빛 범위)은 브리핑 "반영하지 않은 것"에 적는다. 같은 원본을 두 번 복제할 때(상급 상자 → 희귀·전설)는 `SOURCES`에 치환 세트만 다르게 두 줄 넣는다.
11. 시트 탭 구성은 바뀔 수 있다(예: `(b)(f)` 탭이 `(b)`, `(f)`로 나뉨). 매번 `get_spreadsheet`로 탭 이름을 먼저 확인한다.

절차 (파이프라인 2단계 뒤에 끼운다)
- 원본 데이터가 바뀌었을 수 있으니 `index.py`로 인덱스를 다시 만들고 `plan.py`를 다시 돌린다.
- `sheet_apply.py`에 이번 시트 값을 이벤트별 표로 옮겨 적는다(스크립트의 (a)~(o) 블록이 2026-12 Neon 6주년·빛의 탐험 예시). 먼저 이벤트별로 현재 계획 행(복제값)과 시트 값을 나란히 보고 차이만 적는다.
- `python sheet_apply.py` → plan.json 갱신 + sheet_log.json. 출력의 `missing`(기존 ID로 대신 넣은 시트 ID)을 보고 사용자에게 빠짐없이 알린다.
- 이후 3~8단계(사본, 쓰기, 재계산, 검증, 브리핑, 보고)는 같다. 보고에는 이벤트별로 시트에 맞춰 바꾼 것, 기존 ID로 대신 넣은 시트 ID 표, 반영하지 않은 것을 넣는다.

## 사전 준비
- `ck-patch-data-5/AGENTS.md`, `protobuf/_DESIGN/patcher_excel_data_format_guide.md`, `scripts/data-maintenance.md`를 읽는다.
- 이벤트 타입별 작업 방법: `ck-design-event/guides/` 문서.
- Windows + Excel + pywin32 필요. Excel COM 주의사항은 아래 "Excel COM 함정"을 따른다.

## 파이프라인

`scripts/`에 2026-12 Neon 6주년 작업에 쓴 스크립트가 있다. 스크립트 상단의 `EV`(작업 폴더)와 `plan.py`의 SOURCES, 치환 규칙, 오버라이드는 이번 작업에 맞게 고쳐서 쓴다.

1. **인덱스** `index.py`: `text/*.toml`에서 정의·참조·행·스키마 인덱스를 만든다.
2. **계획** `plan.py` → `plan.json`  (밸런스 시트가 있으면 이어서 **2-1. 시트 반영** `sheet_apply.py`, 위 "밸런스(보상) 시트 반영" 참고)
   - 복제할 원본 행(SOURCES)과 ID 치환 규칙(예: 5주년→6주년, apt1_→neon1_, 2025→2026)을 정한다.
   - 새 토큰이 정의돼 있지 않고 다른 곳에서 참조되는 보상/리소스면 **기존 토큰을 유지하고 분홍(pink)으로 표시**한다. 사유 문구는 `"임시값 → 교체할 실보상"` 형식으로 쓴다(브리핑이 이 형식으로 나눈다).
   - 키 중복, 남은 구 토큰을 검사한다.
   - **2-2. 문구 인자화·숏컷 검사** (작업 규칙 7·8): 계획에 들어간 미션 행의 문구 숫자와 빈 숏컷을 `mission_text_shortcut.py`로 검사해 계획값에 반영한다. 이미 develop에 등록된 행을 고칠 때는 제안 json을 `apply_cells.py`로 사본에 적용한다.
3. **사본 만들기**: 폴더를 만들고 대상 원본 xlsx를 `<Name>_clude.xlsx`로 복사한다.
4. **쓰기** `python writer2.py OUTDIR Name...`: 원본 행을 시트 끝에 복사해 바뀐 셀만 덮어쓰고, 색을 칠하고, `writes_log.json`에 행 번호를 기록한다.
5. **재계산** `python recalc.py OUTDIR Name...`: 계산 모드를 자동으로 되돌리고 CalculateFull 후 저장한다(쓰기와 같은 Excel 세션에서 하면 EventData에서 Excel이 죽는다).
6. **검증**
   - `_clude` 파일을 TOML로 덤프해 계획과 비교한다(`verify2.py`). ItemOrder처럼 수식이 매기는 값의 차이는 정상이다.
   - 임시 복사 저장소의 protobuf에 `_clude`를 원래 이름으로 넣고 `./scripts/excel2ools.sh validate -i <임시repo> --id-map /c/Users/USER/ck-id-map --build <빌드>`가 valid인지 확인한다.
   - 색: 시트탭 FFFFFF00, 추가 행 FFFFFF00, 임시 ID 셀 FFFFC0CB + 굵게.
7. **브리핑** `python briefing.py OUTDIR STAMP`: `NOTES`(주의사항)는 작업마다 새로 쓴다. `sheet_log.json`이 있으면 `시트 반영` 시트가 생긴다.
8. **보고**: 폴더 경로, 파일 목록, 이벤트별 추가 행, 임시 ID 목록(빠짐없이), 검증 결과, 브리핑 위치를 사용자에게 알린다.

## Excel COM 함정
- **수식 셀은 값으로 덮어쓰지 않는다 (2026-12-07 사용자 지적).** 표 열에 수식이 있으면(`SplitBinaryName = [@Id]`, `#제목`·`#시작일` VLOOKUP, 확률 열 등) 원본 행을 복사할 때 따라온 수식을 그대로 둔다. 계산 결과가 계획값과 달라 보여도 값을 쓰지 않는다. `writer2.py`는 원본 셀에 `HasFormula`가 있으면 건너뛰고 `formula_keep`에 기대값을 기록한다. `recalc.py`는 재계산한 뒤 덤프에 나가는 열의 결과를 기대값과 비교하고, 불일치는 `formula_mismatch`로 보고한다. 불일치가 있으면 수식을 지우지 말고 원인(참조 대상 행 누락 등)을 고친다. 기존 행 수정(modify) 대상이 수식 셀이면 멈춘다.
- 많은 시트가 `[#This Row]` 수식이 있는 표(ListObject)다. 표가 추가 블록 바로 윗행에서 끝날 때만 표를 추가 행까지 늘린다. 표 밖 내용이 있는 시트(GachaShopData.GachaSelectedPickup)를 흡수하지 않게 한다.
- 3행 헤더에 뒤 공백이 있을 수 있다(EventInfo `UsedItemIdForTopUI `). strip해서 찾는다.
- 날짜처럼 보이는 문자열은 셀 서식을 `@`로 바꾼 뒤 넣는다. 추가 행 숫자가 날짜 서식을 물려받으면(1 → 1900-01-01) 원본 행의 `NumberFormatLocal`로 되돌린다. 한국어 Excel 일반 서식은 `G/표준`.
- 쓰는 동안 수동 계산(-4135), 저장 후 별도 세션에서 자동(-4105) + CalculateFull.
- 색: 노랑 `65535`, 분홍 `255 + 192*256 + 203*65536`, 시트탭 `ws.Tab.Color`.
