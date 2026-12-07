---
name: ck-eventdata-draft
description: 쿠키런 킹덤 복제형 이벤트(작년/지난 빌드 이벤트를 행 복제해 만드는 이벤트)의 가데이터(초안 데이터)를 ck-patch-data-4 protobuf 워크북에 만드는 팀 공용 스킬. 원본은 건드리지 않고 protobuf/<날짜_시각>_이벤트파일/ 폴더에 <원본명>_clude.xlsx 사본을 만들어 행을 추가하고, 작업 행·시트탭은 노란색, 임시 ID는 분홍+굵게 표시하며, 같은 폴더에 <날짜_시각>_작업브리핑.xlsx(추가 행 위치, 임시 ID, 주의사항)를 만든다. 사용자가 ck-eventdata-draft를 부르거나, 이벤트 가데이터/초안 데이터/이벤트 데이터 초안 생성, 지난 이벤트 복제해서 이번 빌드 데이터 만들기, 주년 이벤트 데이터 교체를 언급하면 반드시 이 스킬을 사용한다.
---

# 이벤트 가데이터 초안 생성 (_clude 사본 방식)

사용자는 Claude가 한 작업을 확인하고 원본에 직접 적용할 책임이 있다. 그래서 **원본 워크북은 절대 수정하지 않고**, 확인하기 쉬운 사본과 브리핑을 만든다.

## 작업 규칙 (사용자 확정, 2026-12-07)

1. **원본 직접 수정 금지.** 작업한 엑셀은 `<원본파일명>_clude.xlsx`로 따로 만든다(예: `EventData_clude.xlsx`). 모두 `ck-patch-data-4/protobuf/<YYYYMMDD_HHMM>_이벤트파일/` 폴더에 모은다(예: `20261207_1201_이벤트파일`). 시각은 작업 시작 시점의 현재 시각이다.
2. **작업 표시 = 노란색.** 데이터를 넣은 시트는 시트탭을 노란색으로, 추가한 행은 행 전체를 노란색으로 칠한다. 기존 행을 고쳤으면 고친 셀을 노란색으로 칠한다.
3. **임시 ID = 분홍 + 굵게.** 실보상·리소스가 준비되지 않아 기존 ID를 임시로 넣은 셀은 분홍색으로 칠하고 글자를 굵게 한다. 없는 ID를 지어내서 넣지 않는다. 기존 ID를 임시로 넣고 반드시 보고한다.
4. **작업 브리핑.** 같은 폴더에 `<YYYYMMDD_HHMM>_작업브리핑.xlsx`를 만든다.
   - 시트 `작업내역`: 이벤트명, 파일, 시트, 추가한 엑셀 행 번호 범위, 행 수, ID, 기존 행 수정 내역.
   - 시트 `임시ID_주의사항`: 임시 ID 요약(임시값 → 교체할 실보상), 주의사항(확정 사항, 미구현·보류, 확인 권장, 신규 리소스 키, ID 충돌 재확인 대상), 임시 ID 셀 전체 위치.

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

## 사전 준비
- `ck-patch-data-4/AGENTS.md`, `protobuf/_DESIGN/patcher_excel_data_format_guide.md`, `scripts/data-maintenance.md`를 읽는다.
- 이벤트 타입별 작업 방법: `ck-design-event/guides/` 문서.
- Windows + Excel + pywin32 필요. Excel COM 주의사항은 아래 "Excel COM 함정"을 따른다.

## 파이프라인

`scripts/`에 2026-12 Neon 6주년 작업에 쓴 스크립트가 있다. 스크립트 상단의 `EV`(작업 폴더)와 `plan.py`의 SOURCES, 치환 규칙, 오버라이드는 이번 작업에 맞게 고쳐서 쓴다.

1. **인덱스** `index.py`: `text/*.toml`에서 정의·참조·행·스키마 인덱스를 만든다.
2. **계획** `plan.py` → `plan.json`
   - 복제할 원본 행(SOURCES)과 ID 치환 규칙(예: 5주년→6주년, apt1_→neon1_, 2025→2026)을 정한다.
   - 새 토큰이 정의돼 있지 않고 다른 곳에서 참조되는 보상/리소스면 **기존 토큰을 유지하고 분홍(pink)으로 표시**한다. 사유 문구는 `"임시값 → 교체할 실보상"` 형식으로 쓴다(브리핑이 이 형식으로 나눈다).
   - 키 중복, 남은 구 토큰을 검사한다.
3. **사본 만들기**: 폴더를 만들고 대상 원본 xlsx를 `<Name>_clude.xlsx`로 복사한다.
4. **쓰기** `python writer2.py OUTDIR Name...`: 원본 행을 시트 끝에 복사해 바뀐 셀만 덮어쓰고, 색을 칠하고, `writes_log.json`에 행 번호를 기록한다.
5. **재계산** `python recalc.py OUTDIR Name...`: 계산 모드를 자동으로 되돌리고 CalculateFull 후 저장한다(쓰기와 같은 Excel 세션에서 하면 EventData에서 Excel이 죽는다).
6. **검증**
   - `_clude` 파일을 TOML로 덤프해 계획과 비교한다(`verify2.py`). ItemOrder처럼 수식이 매기는 값의 차이는 정상이다.
   - 임시 복사 저장소의 protobuf에 `_clude`를 원래 이름으로 넣고 `./scripts/excel2ools.sh validate -i <임시repo> --id-map /c/Users/USER/ck-id-map --build <빌드>`가 valid인지 확인한다.
   - 색: 시트탭 FFFFFF00, 추가 행 FFFFFF00, 임시 ID 셀 FFFFC0CB + 굵게.
7. **브리핑** `python briefing.py OUTDIR STAMP`: `NOTES`(주의사항)는 작업마다 새로 쓴다.
8. **보고**: 폴더 경로, 파일 목록, 이벤트별 추가 행, 임시 ID 목록(빠짐없이), 검증 결과, 브리핑 위치를 사용자에게 알린다.

## Excel COM 함정
- **수식 셀은 값으로 덮어쓰지 않는다 (2026-12-07 사용자 지적).** 표 열에 수식이 있으면(`SplitBinaryName = [@Id]`, `#제목`·`#시작일` VLOOKUP, 확률 열 등) 원본 행을 복사할 때 따라온 수식을 그대로 둔다. 계산 결과가 계획값과 달라 보여도 값을 쓰지 않는다. `writer2.py`는 원본 셀에 `HasFormula`가 있으면 건너뛰고 `formula_keep`에 기대값을 기록한다. `recalc.py`는 재계산한 뒤 덤프에 나가는 열의 결과를 기대값과 비교하고, 불일치는 `formula_mismatch`로 보고한다. 불일치가 있으면 수식을 지우지 말고 원인(참조 대상 행 누락 등)을 고친다. 기존 행 수정(modify) 대상이 수식 셀이면 멈춘다.
- 많은 시트가 `[#This Row]` 수식이 있는 표(ListObject)다. 표가 추가 블록 바로 윗행에서 끝날 때만 표를 추가 행까지 늘린다. 표 밖 내용이 있는 시트(GachaShopData.GachaSelectedPickup)를 흡수하지 않게 한다.
- 3행 헤더에 뒤 공백이 있을 수 있다(EventInfo `UsedItemIdForTopUI `). strip해서 찾는다.
- 날짜처럼 보이는 문자열은 셀 서식을 `@`로 바꾼 뒤 넣는다. 추가 행 숫자가 날짜 서식을 물려받으면(1 → 1900-01-01) 원본 행의 `NumberFormatLocal`로 되돌린다. 한국어 Excel 일반 서식은 `G/표준`.
- 쓰는 동안 수동 계산(-4135), 저장 후 별도 세션에서 자동(-4105) + CalculateFull.
- 색: 노랑 `65535`, 분홍 `255 + 192*256 + 203*65536`, 시트탭 `ws.Tab.Color`.
