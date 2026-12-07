# 신규 이벤트 구조 데이터 생성 규칙

기존 이벤트를 복제할 수 없는 **신규 타입 이벤트**(예: 빛의 탐험 `RoadGachaEvent`)의 데이터 구조를 설계할 때 따르는 규칙. 빛의 탐험 정리 과정에서 확정한 기준이다.

## 1. 작업 흐름
1. **기획서 요소 목록화**: 기획서의 규칙·수치·UI 문구를 항목별로 뽑는다. 항목마다 "데이터 컬럼 / 서버·클라 로직 / 리소스" 중 어디서 처리할지 정한다.
2. **레퍼런스 이벤트 선정**: 가장 비슷한 기존 이벤트를 찾고(빛의 탐험 → 전리품 대작전 `[이벤트_가챠_전리품_06]`) 그 ID·컬럼·시트 구성을 기준으로 삼는다.
   - `.\scripts\query-data.cmd lookup '[레퍼런스_ID]'` 로 관련 행이 어느 시트에 퍼져 있는지 확인
3. **기존 시트 재사용 판단**: EventInfo, EventSchedule, EventTaskInfo, EventGachaInfo, ItemData, RewardData, ContentsGuideData처럼 행만 추가하면 되는 시트는 그대로 쓴다. 기존 시트로 표현할 수 없는 규칙만 신규 시트로 만든다.
4. **제안 시트 작성**: Google Sheet에 2장 형식으로 작성한다. 처음 초안은 `시트1_사본`처럼 백업 탭으로 남긴다.
5. **회의 후 xlsx 반영**: 확정된 구조만 `protobuf/*Data.xlsx`에 옮기고 dump를 재생성한다. 반영 전 ck-patch-data-4의 `protobuf/_DESIGN/patcher_excel_data_format_guide.md`를 확인한다.

## 2. 제안 시트 문서 형식
- **개요** 표 (`구분 | 내용`): 이벤트 타입, 관리 파일, **ID 규칙**
- **1. 데이터 시트 구조**: 블록 제목 `n-m [신규|기존] {파일}.{시트} : {용도}`, 바로 아래 설명 1줄(동작 규칙), 그 아래 4행 헤더
  - 1행 한글 설명 / 2행 Flag / 3행 Type / 4행 컬럼명 (패처 형식 그대로), 이어서 데이터 행
  - `[기존]` 시트는 이번 이벤트에서 값이 있는 컬럼만 적는다
- **2. Requirement 리스트**: `구분 | EnumName | RequirementUseType | Description1 | GameDataParameterType | 용도`
- **3. Enum 리스트**: `EnumType | EnumName | EnumValue | 설명 | 구분`
- 미정 값은 임시 텍스트를 넣지 말고 **빈 칸**으로 둔다. 임시 수치는 블록 설명에 "임시값"이라고 적는다.

## 3. 시트·컬럼 설계 규칙
| 규칙 | 내용 / 예 |
|---|---|
| 이벤트 설정은 이벤트별 Info 시트 | 전역 `EventSetting` 대신 `{타입}EventInfo` 1행 (`EventId` = `All;Key;FKey.EventInfo`). 시즌마다 다른 값을 쓸 수 있다 |
| 하위 시트 키 | `EventId` = `GroupKey`, 행 자체 ID가 필요하면 `{시트}Id` = `Key` (예: `RoadGachaObjectId`) |
| 기존 컬럼명 재사용 | `Weight`, `RewardIds`(`ZipWith.RewardCounts`)/`RewardCounts`, `RewardChestType`, `CharacterIdForDisplay`, `Scale`, `RequirementTypes/Values` 등 레퍼런스 시트 이름을 그대로 쓴다 |
| 확률 컬럼 | 플래그 `Server`. 용도가 다른 확률은 컬럼을 나누고(`Weight` / `MysteryWeight`) **Weight 계열끼리 붙여 배치**한다. 0 = 해당 추첨에서 제외 |
| (Enum, 수치) 쌍 | 한 컬럼 `List<NullableIntList>`에 `RoadGachaTileGrade.Legendary, 4`처럼 입력. Int 계열 컬럼의 Enum은 반드시 `{EnumType}.{EnumName}` 형식이어야 정수로 변환된다 |
| 단계형 해금 | 단계를 **행**으로 정의하고 `UnlockRequirementTypes/Values`로 조건을 둔다 (빛 범위 Lv.1~3, 해금 조건은 `_UserState` Requirement) |
| 집계 대상 구분 | 일부 보상만 집계·해금에 쓰이면 `Bool` 컬럼으로 표시 (`IsLootReward`: 장애물 재화 제외) |
| 연출값과 로직값 분리 | 연출용(`HeartCount`)과 실제 소모값(`RequirementPointCount`)을 별도 컬럼으로 둔다 |
| 데이터화 범위 | 시즌마다 바뀔 수 있는 값만 컬럼으로 둔다. 고정 규칙·상태 저장·레드닷 같은 로직은 시트에 넣지 않고 "서버·클라 로직"으로 기록한다 |
| 이벤트 공통 상한 | 미션별 상한(`EventTaskInfo.RewardLimitQuantity`)으로 안 되는 합산 상한은 Info 시트 컬럼(`DailyPointLimit`)으로 두고 서버 신규 로직으로 요청한다 |

## 4. ID 규칙
레퍼런스 `[이벤트_가챠_전리품_06]`의 규칙을 따른다.

| 대상 | 규칙 | 빛의 탐험 예 | 레퍼런스 예 |
|---|---|---|---|
| 이벤트 | `[이벤트_{이벤트명}_{시즌식별자}]` | `[이벤트_빛의탐험_세인트솔트]` | `[이벤트_가챠_전리품_06]` |
| 하위 행 | 이벤트 ID + 접미사 | `…_Common_Monster_01`, 미션 `…_1` | `…_06_상급몬스터_01_상급보상`, `…_06_1` |
| 스케줄 | `[{빌드}{n}_{이벤트 ID 본체}]` | `[neon1_빛의탐험_세인트솔트]` | `[home1_가챠_전리품_06]` |
| 시즌 보상 | `[보상_{이벤트명}_{시즌식별자}_{등급}전리품]` | `[보상_빛의탐험_세인트솔트_일반전리품]` | `[보상_전리품이벤트06_상급전리품]` |
| 시즌 공용 | 시즌 식별자 없이 | `[확률표문구_이벤트_빛의탐험_일반]`, `[컨텐츠가이드_빛의탐험]` | `[확률표문구_이벤트_전리품_상급]`, `[컨텐츠가이드_전리품]` |
| 이벤트 재화 | 기존 계열 번호 이어서 | `[전리품용활동포인트07]` | `[전리품용활동포인트06]` |

- 이벤트명 표기는 **화면 이름과 하나로 통일**한다 (빛의 탐험 → ID도 `빛의탐험`).
- 표기를 일괄 치환할 때 **다른 콘텐츠 이름은 제외**한다: `광산 탐사`, `월드 탐험`, `[에피소드_월드탐험]` 등.

## 5. Requirement 규칙
- 신규 이벤트 집계 Requirement는 **FromNow + UserState 쌍**으로 만든다.
  - FromNow: 패스·다른 이벤트 미션용 (`RoadGachaReward_Count`)
  - UserState: 이벤트 내부 해금 조건용 (`RoadGachaReward_Count_UserState`)
- 이름은 레퍼런스 Requirement에 맞춘다 (`GaugeGachaReward_Count` → `RoadGachaReward_Count`).
- 기존 Requirement로 되는 미션(`Use_Item`, `BeastRaid_Attend` 등)은 신규로 만들지 않는다. 꼭 필요한 것만 리스트에 올린다.
- 번호는 서버 정의 때 확정. 현재 마지막 값 확인: `.\scripts\query-data.cmd find --file RequirementData.xlsx` 로 시트를 찾은 뒤 조회 (2026-12 기준 965).

## 6. Enum 규칙
- 신규 Enum 이름은 `{타입 접두어}{의미}[Type]` (`RoadGachaTileGrade`, `RoadGachaObjectType`).
- 모든 신규 Enum은 `None = 0` 포함, 값은 1부터.
- `EventType`은 현재 마지막 값 다음 번호를 제안한다 (2026-12 기준 55 → `RoadGachaEvent = 56`). 확인: `.\scripts\query-data.cmd lookup 'EventType' --file EnumData.xlsx`
- 기존 Enum으로 되면 재사용한다 (`RewardChestType`의 Bronze/Silver/Gold/GaugeGacha_Special).
- 시트에서 쓰지 않게 된 Enum 값은 리스트에서도 지운다 (예: `?` 칸을 오브젝트 종류로 두지 않게 되면서 `RoadGachaObjectType.Mystery` 삭제).

## 7. 제안 시트 점검 체크리스트
- [ ] 기획서 항목마다 처리 위치(컬럼 / 로직 / 리소스)가 정해졌다
- [ ] 모든 블록에 설명·Flag·Type·Name 4행이 있고, Key/GroupKey/FKey가 맞다
- [ ] 블록 설명이 현재 컬럼 구성과 맞다 (지운 컬럼·그룹을 설명에 남기지 않는다)
- [ ] 시트에서 쓰는 Enum·Requirement가 2·3장 리스트와 일치한다 (빠지거나 남는 값 없음)
- [ ] Int 계열 컬럼의 Enum 값은 `{EnumType}.{EnumName}` 형식이다
- [ ] 하위 ID·보상·스케줄 ID가 4장 규칙을 따르고, 이벤트명 표기가 한 가지다
- [ ] 미정 값은 빈 칸, 임시 수치는 설명에 표시했다
- [ ] 서버·클라 로직으로 넘긴 항목을 개요나 이벤트별 상세에 적었다
