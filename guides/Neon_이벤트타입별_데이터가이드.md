# Neon(N1) 빌드 담당 이벤트 – 이벤트 타입별 데이터 작업 가이드

> **Neon 빌드 기록이다.** 모든 빌드 공용 규칙은 [이벤트_담당자_공용가이드.md](이벤트_담당자_공용가이드.md)를 본다. 아래 ID · 날짜 · 미정 항목은 작성 시점 기준이다.
> 목적: **[이벤트 작업 경량화]** – 쿠키런: 킹덤 이벤트 데이터 작업을 쉽고 안정적으로 진행하기 위한 기준 문서
> 대상 빌드: **NEON (8.0)**, N1 2027-01-13 / N2 2027-01-27 (다음 빌드 OTL1 2027-02-10, OTL2 2027-02-24)
> 작성 기준: `develop` 데이터 스냅샷(2026-12-04), ck-client `develop`, Figma「2027 킹덤 이벤트 기획서 (Neon~)」
> 레퍼런스: 6주년 이벤트는 **5주년(APT 빌드, 2026-01)** 데이터를 그대로 복제·치환하는 것이 기본 흐름

---

## 0. 한눈에 보기

| # | 이벤트 | 신규 ID (기획서) | EventType | 레퍼런스 (5주년/기존) | 핵심 서브 데이터 |
|---|---|---|---|---|---|
| a | 6주년 출석 | `[이벤트_출석_6주년1차]` | CustomEvent | `[이벤트_출석_5주년1차]` | CustomEvent (Attendance / Attendance_SpecifiedPeriod) |
| b | 6주년 이벤트 전용 맵 (페스티벌 홀) | `[이벤트_6주년_페스티벌_홀]` | ⚠ TimeSpentEvent(5주년) → 확인 필요 | `[이벤트_5주년_페스티벌_홀]` | AnniversaryHallNpcInfo, EventDialog, ItemData(코인), HotTime |
| c | 6주년 코인 모으기 | `[이벤트_6주년_코인모으기]` | CustomEventWithTask | `[이벤트_5주년_코인모으기]` | EventTaskInfo, EventItemCountSetting, CustomEvent |
| d | 6주년 보드게임 | `[이벤트_6주년_주사위]` | LaddersAndSlidesEvent | `[이벤트_5주년_주사위]` | EventMinigameData (LaddersAndSlidesEvent/Config) |
| e | 6주년 룰렛 | `[이벤트_6주년_룰렛]` | BulletinboardEvent | `[이벤트_5주년_룰렛]` | EventGachaData (Bulletinboard*), ItemData(ChargeableItem), Advertisement |
| f | 6주년 특별상점 | `[이벤트상점_6주년페스티벌]` | (ItemShop) | `[이벤트상점_5주년_페스티벌]` | ItemShopData (Management/Slot/SlotItem) |
| g | 6주년 전용뽑기 | `[이벤트뽑기_6주년_프리미엄_확률업]` | (GachaShop) | `[이벤트뽑기_5주년_프리미엄_확률업]` | GachaShopData, RewardData, ItemData |
| h | 6주년 타이틀 퍼즐 | `[이벤트_6주년_타이틀조각모음]` | PieceCollectionEvent | `[이벤트_5주년_타이틀조각모음]` | EventData.PieceCollectionEvent, CutsceneData |
| i | 6주년 선물상자 쌓기 | `[이벤트_6주년_선물상자쌓기]` | CustomEvent (기획서) | 신규 (스탬프: `[이벤트_섬꾸미기_부쉐엘]`, 열기구: 5주년 홀) | CustomEvent + **신규 기능 개발 필요** |
| j | 6주년 특별 비스킷 대장간 | `[이벤트_6주년_비스킷_대장간]` | CustomEvent | `[이벤트_5주년_비스킷_대장간]` | BeascuitData, ContentsUnlock, ReservedId |
| k | 6주년 추억 회상 | `[이벤트_6주년_추억회상]` | CustomEvent | `[이벤트_5주년_추억회상]` | EventInfo.AcknowledgeEventReward* |
| l | 신규 패스 (새싹 패스) | `[이벤트_이벤트패스_신규]` | EventPass (미니패스) | `[이벤트_이벤트패스_무한생존]` 등 미니패스 | EventPassInfo/Mission, ShopData, MailData |
| m | 복귀 패스 (웰컴백 패스) | `[이벤트_이벤트패스_복귀]` | EventPass (미니패스) | 미니패스 + `[이벤트_복귀유저가이드_*]` | 위와 동일 + 복귀 트리거 |
| n | 하우징 가이드 | `[이벤트_하우징_01]` | CustomEvent | `[이벤트_호감도참여유도_010]` | CustomEvent + **신규 RequirementType 필요** |
| o | 빛의 탐험 | `[이벤트_빛의탐험_세인트솔트]` | **RoadGachaEvent (신규, 56)** | `[이벤트_가챠_전리품_06]` | EventGachaData.RoadGacha* 신규 4종, EventTaskInfo, EventGachaInfo |

이벤트 기간 (기획서 기준)
- 6주년 계열 (a~k): 2027-01-13 ~ 2027-02-24 (43일, N1 업데이트 후 ~ O2 업데이트 전)
- 정규 (n, o): 2027-01-13 ~ 2027-02-10 (29일, N1 ~ O1 업데이트 전)
- 패스 (l, m): 유저별 기간 (새싹/복귀 환영 가이드 진행 기간) – 확인 필요

---

## 1. 공통 작업 (모든 이벤트)

### 1-1. EventData.EventInfo – 이벤트 1행
| 컬럼 | 작성 규칙 / 5주년 예시 |
|---|---|
| `EventCategoryId` / `EventCategoryName` / `CategoryOrder` | 6주년 홀만 `[n주년 이벤트]`, "쿠키런: 킹덤 6주년!" 카테고리. **홀 하위 이벤트(c~j)는 카테고리 비움** (홀 안에서만 진입). 출석·추억회상·패스·정규는 `[업데이트 이벤트]` |
| `Id` | `[이벤트_6주년_xxx]` 형식 (기획서 ID 그대로) |
| `EventType` | 표 0 참고 |
| `Name` / `NameForMultiline` / `EventSummary` / `EventDescription` | 기획서 문구. 줄바꿈은 `\n` |
| `TabOrder` | 홀 하위 이벤트는 홀 내 순서 (5주년: 홀1, 코인2, 주사위3, 룰렛4, 전시회5, 대장간7) |
| `EventPrefabPath` | 기획서 "이벤트 프리팹명" (예: `neon_daily_attendance_01`). 홀 하위 이벤트는 비워둔 경우가 많음 (홀 UI에서 열림) |
| `SeasonResourceKey` | 홀만 사용 (`apt_5th_main_map` → `neon_6th_main_map`) |
| `RewardableEventItemIds` / `UsedEventItemIds` / `UsedEventItemIdForDisplay` / `UsedItemIdForTopUI` | 이벤트 재화. 6주년은 **6주년 기념 주화** 기준으로 치환 |
| `RefundMailId` | 종료 후 재화 환급 메일. 대부분 `[이벤트_전용아이템환전_공용]`, 퍼즐은 `[메일_타이틀조각모음_미획득보상]` |
| `EventBGM` | 5주년: `event:/music/common/bgm_eventhall_5th_anniversary_festival` → 6주년 BGM 키로 교체 |
| `OverrideShortcutId` / `OverrideShortcutValue` | 홀 하위 이벤트는 `[숏컷_n주년페스티벌_xxx화면]` + 자기 이벤트 ID (숏컷은 **n주년 공용** → 재사용) |
| `NavigationShortcutIds/Values` | 하단 이동 버튼 (예: 코인모으기→룰렛, 주사위→특별상점) |
| `AutoRewardOnEnd`, `RedDotVersion` | 5주년은 모두 0 |

### 1-2. EventData.EventSchedule – 기간 1행
- `EventScheduleId` = `[neon1_6주년_xxx]` (빌드 prefix + 이벤트 축약)
- 날짜는 **빌드 매크로** 사용: `StartDate`/`CalenderStartDate` = `##neon1_start_after_30m##`, `EndDate`/`DisplayEndDate` = 기간 끝 빌드의 `##xxx_end##`
  - 5주년 예: 출석 `##apt2_end##`, 홀·하위 이벤트 `##blue2_end##`
  - 6주년 (02-24 O2 업데이트 전까지) → `##otl1_end##` 예상 ⚠ 매크로 정의 확인 필요
- 상시/유저별 이벤트(복귀 가이드)는 `EndDate = 2099-01-19 23:59:59` 패턴

### 1-3. 서브 데이터 공통
- **ItemData.Item**: 이벤트 재화/토큰 신규 (ID, Type=`EventItem`/`ChargeableItem`, `ResourceKey`=기획서 아이콘 키, `ResellingRewardIds`, `TrackingShortcutType`)
- **ItemData.ItemExpire**: 이벤트 종료 시 재화 만료 처리
- **MailData.RewardMail**: 환급/미수령 보상 메일
- **LanguagePackData**: UIStringList 문구 (5주년 → 6주년 텍스트 15건 존재)
- **기타 홀 패키지**: BannerData(RollingBanner/NoticeBanner), ContentsGuideData(GuideText 14건), TutorialData(18건), CutsceneData, HotTimeData, KingdomData(ProfileTitle/ProfileImage) – 5주년 행을 검색해 같이 복제
- ID는 `[한글_식별자]` 심볼릭 ID로 작성 (숫자 ID는 패처가 부여)

> 팁: `.\scripts\query-data.cmd lookup '[이벤트_5주년_xxx]'` 로 레퍼런스 행이 어디에 퍼져 있는지 한번에 확인 가능

---

## 2. 이벤트별 상세

### (a) 6주년 출석 이벤트 – `CustomEvent`
- 레퍼런스: `[이벤트_출석_5주년1차]` (prefab `apt_daily_attendance_01`)
- 기획: 지정 출석(주말 특별 보상) 4개 + 누적 출석 21일, **이번엔 1차 1종만** (vol.1 표기 제거)

| 시트 | 작업 |
|---|---|
| EventInfo | `[이벤트_출석_6주년1차]`, prefab `neon_daily_attendance_01`, 카테고리 `[업데이트 이벤트]` |
| EventSchedule | `[neon1_출석_6주년1차]`, 기간 01-13 ~ 02-24 |
| CustomEvent (25행) | 지정 출석 4행: `Attendance_SpecifiedPeriod`, 값 `시작YYYYMMDDHH, 끝YYYYMMDDHH`, `Name`=“1월 16일~1월 18일”, `IsKeyReward=1`, `PrefabIndex=1`<br>누적 출석 21행: `Attendance`, 값 `n`(일차) |

- 주의: 지정 출석 날짜는 **2027년 주말**로 재계산 (5주년 값: `2026011600, 2026011900` …). 기획서 이벤트 타입 표기 `CustomEvent_Attendance`는 데이터상 `CustomEvent` + Attendance 미션.

### (b) 6주년 이벤트 전용 맵 (페스티벌 홀)
- 레퍼런스: `[이벤트_5주년_페스티벌_홀]` – EventType **TimeSpentEvent** (5주년은 홀에 “특별 열기구”를 내장해서 TimeSpentEvent 사용, 3·4주년 홀은 `CustomEvent`)
- 기획: prefab `neon_6th_anniversary_event`, 맵 리소스 `neon_6th_main_map`, NPC는 5주년과 동일 사용(배치만 변경)

| 시트 | 작업 |
|---|---|
| EventInfo | 카테고리 `[n주년 이벤트]`, `SeasonResourceKey=neon_6th_main_map`, 재화 = 6주년 기념 주화(+선물상자 관련 아이템) |
| EventSchedule | 홀/하위 이벤트 모두 같은 기간 |
| AnniversaryHallNpcInfo (13행) | 기능 NPC: `CharacterId`, `CharacterAnimation`, `TargetEventName`, `IconResourceKey`(`apt_5th_main_map_button_icon_0n` → neon), `ShortcutId/Value`(하위 이벤트로 이동). 일반 NPC: `CharacterTouchDialog`/`CharacterTouchAnimation` |
| EventDialog (12행) | 일반 NPC 랜덤 말풍선 (`DialogId`, `CookieID`, `RandomEventDialog`) |
| TimeSpentEvent / EventGachaInfo | 5주년 열기구 보상 (`[탐사완료_5주년_열기구]`, 대성공) – 6주년에서 열기구를 유지할지에 따라 결정 |
| ItemData | `[6주년_이벤트코인]`(가칭, 아이콘 `icon_anniversary_coin_6th`), ItemExpire |
| HotTimeData.OperationHotTime | `[핫타임_5주년_5주년코인획득량증가]` (PassiveType `IncreasedRewardQuantitiesRewardedByEventTaskRatio`) 복제 여부 |
| ContentsGuide / Tutorial / Cutscene / Banner | 컨텐츠 가이드 팝업, 6주년 튜토리얼(12스텝), 오프닝 컷씬 (기획서상 퀘스트 플로우는 삭제) |

- 클라 동작: `IsAnniversaryHall(eventId)` = **AnniversaryHallNpcInfo에 행이 있으면 홀로 인식** → NPC 행 누락 시 홀 UI가 안 뜸
- 홀 진입 숏컷 `[숏컷_n주년페스티벌_이벤트홀화면]`은 ReservedShortcutIdForClient(`ShowAnniversaryHall`)로 고정 → 재사용
- ⚠ 확인: 6주년은 “열기구 → 선물상자 쌓기”로 바뀌고 일일 주화를 홀 중앙 선물상자에서 받음 → **홀 EventType을 TimeSpentEvent로 유지할지, CustomEvent로 바꿀지** 개발 논의 필요

### (c) 6주년 코인 모으기 – `CustomEventWithTask`
- 레퍼런스: `[이벤트_5주년_코인모으기]`, prefab(기획) `neon_6th_anniversary_coin_event`

| 시트 | 작업 |
|---|---|
| EventInfo | `OverrideShortcutId=[숏컷_n주년페스티벌_코인모으기화면]`, Navigation → 룰렛 |
| EventTaskInfo (10행) | “미션으로 획득하기” 일일 획득처. `RequirementTypes`(Use_Item, PVP_Attend, DailyDungeon_Clear, Trading_Clear, Train_Start, Port_TradingCount, MineExplore_Complete_ExploreType, WitchRaid_Attend …), `RewardId`=코인, `RewardLimitQuantity`(일일 상한), `ResetIntervalDays=1`, `RequirementImageResourceKey` |
| EventItemCountSetting | `CountingEventItemId` = 6주년 코인 (누적 획득량 집계용) |
| CustomEvent | 누적 획득 게이지 미션: `CollectCount_EventItem_UserState`, 값 `[이벤트ID], [코인], 수량`, 최종 보상 칭호 |

- 기획서 획득처: 스태미너 젤리/두툼 스태미너 젤리, 킹덤 아레나(→ 아케이드 아레나로 교체, 2/3~2/10 킹덤 아레나 시즌 오픈 전), 오늘의 현상수배, 수호의 성전, 소원나무, 곰젤리 열차, 후르츠칸 무역선, **쿠토체스**, 전리품 상자 이벤트 → 신규 획득처(쿠토체스)의 RequirementType 존재 여부 확인. 기획서의 보스러시는 N2 시작이라 N1에 시작하는 코인 모으기에서 뺐다 (2026-12-09, 수호의 성전 단가 150 → 180으로 보전)
- 칭호: KingdomData.ProfileTitle 신규

### (d) 6주년 보드게임 – `LaddersAndSlidesEvent`
- 레퍼런스: `[이벤트_5주년_주사위]`, prefab(기획) `neon_6th_anniversary_dice_event`

| 시트 | 작업 |
|---|---|
| EventMinigameData.LaddersAndSlidesEventConfig | `CookieDataId`(말 쿠키: 캔디애플 → **타임쉐도우**), `FreeDiceItem`, `NormalDiceItem`, `DiceRequirementCount` |
| EventMinigameData.LaddersAndSlidesEvent (40행) | `DiceGameType=Marble`, 칸 그룹 `Normal`/`LoopBonus`, 칸 타입 `ItemBonus/Ladder/Slide/ChanceContent/RepeatPoint`, 칸 보상 |
| EventGachaInfo | 완주 랜덤 보상 `[5주년_행운주사위_완주보상]` + 확률표 |
| RewardData.RandomReward | 완주/찬스 보상 |
| ItemData | 주사위/무료 주사위 아이템 (기존 리소스 재사용) |
| CustomEvent (미션 타 이벤트에서 참조) | `ladderAndSlideEvent_Total_CycleFinishCount_UserState` |

- 주의: 말 쿠키 변경 시 연출(이모션 happy/angry, 스킨 버전) 대응 여부 확인 – 기획서 “확인 필요” 항목

### (e) 6주년 룰렛 – `BulletinboardEvent`
- 레퍼런스: `[이벤트_5주년_룰렛]`, prefab(기획) `neon_6th_anniversary_roulette_event`

| 시트 | 작업 |
|---|---|
| EventGachaData.BulletinboardEvent (8행) | 슬롯 8칸: `RequirementItem`=룰렛 토큰, `RewardGroupId`, `Weight`, `RewardId/Quantity`, `RefundMailId` |
| EventGachaData.BulletinboardStepInfo | `Step=1`, `RefreshPolicy=Manual`, `IsDuplicatableStep=1` |
| ItemData.Item + ChargeableItemAttributes | 토큰 `Type=ChargeableItem`, **`ChargeTime=21600s`(6시간), `MaximumQuantity=2`**, `ChargeableItemChargeType=Duration` |
| AdvertisementData | 광고 시청 추가 토큰 (`[광고_3주년_룰렛돌리기토큰]` 재사용 중) |
| CustomEvent | 5회마다 추가 보상, 타 이벤트 미션은 `BulletinBoardEvent_Summon_Count` |

### (f) 6주년 특별상점 – ItemShop
- 레퍼런스: `[이벤트상점_5주년_페스티벌]`

| 시트 | 작업 |
|---|---|
| ItemShopData.ItemShopManagement | `ItemShopType=ItemShop_Anniversary`, `ItemShopResetType=AutoResetAtStartDate`, `ResetCoolTimeSec=604800`(주간), Start/End |
| ItemShopData.ItemShopSlot (28행) | `SplitBinaryName=[분할_ItemShopSlot_이벤트상점_6주년...]`, 슬롯번호, `ShopSlotItemPoolId`, `IsNonResetSlot` |
| ItemShopData.ShopSlotItem | 상품: `PriceItemID`=주화, `SellingPrice`, `TotalStock`, `PurchaseRequirementTypes=Item_Used_Count_In_ItemShop_UserState`(누적 소모량으로 잠금 해제), `isSpecialTag`, `BackgroundLayoutName`(AnniversaryShop_GradeA/B) |
| AnniversaryHallNpcInfo | 상점 NPC (캣닢맛 쿠키) → 숏컷 `[숏컷_n주년페스티벌_특별상점화면]` |

- ⚠ 기획서 `ItemShopType ItemShop_6thFestival` 표기 → 현재 enum은 **`ItemShop_Anniversary`(n주년 공용)** 뿐. 클라 트래킹·UI 문구가 Anniversary 기준으로 연결돼 있으므로 **재사용 권장**, 신규 enum이면 개발 필요
- 판매 품목: 타임쉐도우 페스티벌 스킨(전용 재화), 6주년 프로필/마이쿠키 스티커/칭호

### (g) 6주년 전용뽑기 – GachaShop
- 레퍼런스: `[이벤트뽑기_5주년_프리미엄_확률업]`

| 시트 | 작업 |
|---|---|
| GachaShopData.GachaShopGroup | `SummonLocation=Event_Summon`, `GachaTabName`, `GroupUIResourceKey=anniversary_gacha_ui_block`, `GroupDisplayGoodsIds`(포트레이트 순환 쿠키), `RateInfoIds`, `GachaMainCategoryType=Cookie_Event_Summon`, `ConfirmationMileageItemId` |
| GachaShopData.GachaShop (3행) | 1회/10회(`PriceItemIds=[쿠키커터_확률업_6주년]`, `BonusRewardIds=[확정포인트_확률업_6주년]`) + 천장(`GachaType=Confirmation`, 150포인트) |
| GachaShopData.GachaGroupMoviePrefab | 천장 연출 `cookie_gacha_movie_3rd` (3주년 연출 재사용) |
| ItemData | 뽑기 티켓·확정 포인트 아이템 (3주년 리소스 재사용) |
| RewardData | `[보상_n주년_프리미엄_확률업뽑기_1회]`, 천장 보상 – n주년 공용 재사용 가능 |

- 기획서 문구는 “100회 수행 시 프리미엄 뽑기” → 천장 포인트 수치(150 → 100?) 확인

### (h) 6주년 타이틀 퍼즐 – `PieceCollectionEvent`
- 레퍼런스: `[이벤트_5주년_타이틀조각모음]`, prefab(기획) `neon_6th_puzzle`

| 시트 | 작업 |
|---|---|
| EventData.PieceCollectionEvent (195행) | 액자(그룹)×조각: `GroupIndex/GroupId`, `PieceID`, `ImageTitleString`(날짜+타이틀명), `ImageResourceKey`(`neon_6th_puzzle_thumbnail_{n}`), `RequirementItem`=주화, `RequirementCount`, 조각 보상 |
| CustomEvent | 액자 완성 보상 `PieceCollectCount`, 최종 `ClearCount_EventMission` |
| CutsceneData | 액자 완성 컷씬 12~13종 (`fx_cutscene_puzzle_6th_{n}`) |

- 2026 타이틀 12종 (APT ~ M빌드: 빛과 어둠의 경계에서 / 격돌하는 운명의 전장 / 지평선 너머로 / … / 망각의 타르트로스 등)으로 텍스트·썸네일 교체

### (i) 6주년 선물상자 쌓기 – `CustomEvent` (신규 기능)
- 기획: `[이벤트_6주년_선물상자쌓기]`, prefab `neon_6th_anniversary_cake`. 스탬프 미션 10종 → 스탬프 3 / 6 / 10개에 1 / 2 / 3층 (2026-12-21 확정), 층수에 따라 **일일 기념 주화 40 / 60 / 80 / 100**, 홀 중앙 오브젝트도 같이 쌓임. 스탬프 보상은 10개 완성 데코 1종만, 1·2층은 보상 없는 외형 변경용 행 (상세: [보상규칙 4-5](이벤트타입별_미션·밸런스·보상규칙.md))
- 데이터로 표현 가능한 부분
  - 스탬프 미션: CustomEvent 행 (참고 `[이벤트_섬꾸미기_부쉐엘]` 아일랜드 스탬프 랠리 – 미션 + `ClearCount_EventMission` 단계 보상)
  - 미션 조건: 출석 1일차, 룰렛 n회(`BulletinBoardEvent_Summon_Count`), 주사위(`ladderAndSlideEvent_*`), 전시회 액자(`PieceCollectCount`), 뽑기, 상점 구매(`Item_Used_Count_In_ItemShop_UserState`), 비스킷 재설정(`Beascuit_Reset`), 선물상자 일일 보상 n회(신규?)
  - 전체 달성 보상: `ClearCount_EventMission`
- **개발 필요 (데이터만으로 불가)**: 층수 → 일일 주화 지급량 공식(10 + 층×10), 매일 00시 버블 보상, 홀 오브젝트 단계 표시. 신규 시트/컬럼 정의가 필요할 가능성이 높으므로 **데이터 구조 회의 안건**
- 기획서에 5주년 “특별 열기구” 레이아웃(탐사 보상/대성공, 열기구 스파인 `6th_anniversary_balloon_SkeletonData`)이 같이 남아 있음 → 열기구 유지 여부 확정 필요 (유지 시 (b)의 TimeSpentEvent + RewardData 재사용)

### (j) 6주년 특별 비스킷 대장간 – `CustomEvent`
- 레퍼런스: `[이벤트_5주년_비스킷_대장간]`, prefab(기획) `neon_6th_beascuit_growth`

| 시트 | 작업 |
|---|---|
| CustomEvent (6행) | 미션 5종: `Beascuit_Acquisition`, `Beascuit_Levelup_UserState`, `Beascuit_EquipOnCookie_UserState`, `Beascuit_Reset`, `Beascuit_SpecialReset` + `ClearCount_EventMission` |
| BeascuitData.Beascuit (8행) | 6주년 전설 비스킷 |
| BeascuitData.BeascuitAttribute | `AcquirementType`, `AnotherResetCostItemIds`=주화(5/특수 60), `AnotherResetStart/EndDate`, `AnotherResetContentsUnlockId`, `AnotherResetShortcutId/Value`, `AnotherResetButtonResourceKey` |
| ContentsUnlockData | `[컨텐츠_이벤트_비스킷대장간]` – `ClearCount_EventMission_UserState, [이벤트ID], 5` (미션 5개 완료 시 재설정 오픈) |
| ReservedIdData.ReservedUnlockIdForClient | `BeascuitAnotherResetFifthAnniversary` → `[컨텐츠_이벤트_비스킷대장간]` |
| EventDialog / AnniversaryHallNpcInfo | 설탕노움 NPC 대사·숏컷 |
| RewardData / ItemData | 전설 6주년 비스킷 선택상자 |

- ⚠ **개발 확인**: `BeascuitAcquirementType.FifthAnniversary`(=4), `PassiveItemTag.FifthAnniversary`, `ReservedUnlockId BeascuitAnotherResetFifthAnniversary` 가 **“5주년” 고정 이름**의 enum/예약 ID → 6주년 비스킷을 별도 구분하려면 `SixthAnniversary` enum 추가(EnumData + 서버/클라 코드) 필요. 5주년 값을 재사용할지 결정 필요

### (k) 6주년 추억 회상 – `CustomEvent`
- 레퍼런스: `[이벤트_5주년_추억회상]` (prefab `apt_5th_remind`)

| 시트 | 작업 |
|---|---|
| EventInfo | prefab `neon_6th_remind`, 이름 “쿠키런: 킹덤과 함께한 2026!”, **`AcknowledgeEventRewardIds/Quantities`**(첫 참여 보상, 5주년: 크리스탈 500 + 무지개큐브 200) |
| EventSchedule | 기간만 |

- 미션 행 없음. 웹페이지 URL은 데이터 시트에 없음 → prefab/웹 측에서 관리 (URL 교체 경로 확인 필요)
- 기획서 문구에 “2025년 기록”이 남아 있음 → 2026으로 정정 필요

### (l) 신규 패스 (새싹 패스) – `EventPass` 미니패스
- 기획: `[이벤트_이벤트패스_신규]`, prefab `beginner_mini_pass`, 신규 유저(새싹 환영 가이드 기간) 전용
- 레퍼런스: 미니패스 `[이벤트_이벤트패스_무한생존]` / `[이벤트_이벤트패스_균열]`

| 시트 | 작업 |
|---|---|
| EventInfo | `EventType=EventPass`, 패스 포인트 아이템을 Rewardable/Used에, `RefundMailId`(보너스 코인 메일) |
| EventData.EventPassInfo | `EventPassFreeRewardMailId`, `EventPassPaidRewardMailId`, `BonusRewardStartPassPoint`(미니패스 6000), `BonusRewardThumbanilResourceKey`, `EventPassPackageId` |
| EventData.CustomEvent | 패스 포인트 획득 미션 (매일 `isDailyMission=1` / 일반 / 스페셜) |
| EventData.EventPassMission | 단계 보상: `FreeReward` = `Have_Item_UserState, [포인트], n` / `PassReward` = `Have_Item_UserState, PackagePurchased_UserState` (포인트 + 패키지 구매) |
| ShopData.ShopManagement | 상품 (`ShopType=EventPass`, 스토어 ID, 가격 티어) |
| ShopData.PackageShop | 판매 기간, 즉시 보상 `RewardIds`, **패시브 `PassiveGroupIds`** |
| ShopData.ShopDisplayContents | 구매 팝업 (`shop_package_minipass_popup`) |
| PassiveData | 패시브 혜택 (레벨업 코인 30%↓, 경험치 50%↑, 생산 속도 20%↑, 열기구 30% 단축 등) |
| MailData.RewardMail | 기본/패스/보너스 보상 메일 |
| ItemData | 패스 포인트 아이템 (`beginner_mini_pass_level_icon_point`) – 만료 처리 |

- ⚠ **신규 요소 (개발 확인)**
  - 유저별 기간 (가이드 종료 시 함께 종료): 기존 패스는 EventSchedule 고정 기간. 복귀 가이드처럼 `EventTriggerRequirementTypes` + `HideConditionType`으로 가능한지, 신규 트리거가 필요한지
  - 패스 특별 보상 영역(랜드마크 썸네일 → 패시브 + 즉시 보상) UI 변경
  - 새싹 환영 가이드 숏컷 + “패스 효과 ON/OFF” 뱃지

### (m) 복귀 패스 (웰컴백 패스) – `EventPass` 미니패스
- 기획: `[이벤트_이벤트패스_복귀]`, prefab `return_mini_pass`, 복귀 유저(복귀 환영 가이드 기간) 전용
- (l)과 동일 구조 + 복귀 트리거 레퍼런스:
  - `[이벤트_복귀유저가이드_출석]`: `EventType=GuideAttendanceEvent`, `EventTriggerRequirementTypes=Logout_Day_Count_UserState`, 값 `45`(45일 미접속), `HideConditionType=ReturnUser`, Schedule End `2099-01-19`
- 기획서 메모: 복귀 패스 포인트는 **패스 만료 시 아이템 함께 삭제** (ItemExpire)
- 패시브 예시: 생산 30%↑, 열기구 30% 단축, 소원나무 보상 50%↑, 레벨업 코인 30%↓

### (n) 하우징 가이드 – `CustomEvent`
- 기획: `[이벤트_하우징_01]`, prefab `neon_housing`, 미션 5종 + 모두 달성, 쿠키톡 > 쿠키 하우스 숏컷
- 레퍼런스: `[이벤트_호감도참여유도_010]` (쿠키톡 이용 가이드)

| 시트 | 작업 |
|---|---|
| EventInfo | `NavigationShortcutIds`(쿠키 하우스 숏컷), 카테고리 `[업데이트 이벤트]` |
| CustomEvent | “모두 달성” 미션: `ClearCount_EventMission_UserState, [이벤트ID], 5`, `DoNotCountForClearRequirement=1` + 개별 미션 5종 |
| Navigator | 네비게이터 셀 (선택) |

- ⚠ **신규 RequirementType 필요**: 하우징 데코 뽑기 n회, 방 n칸 확장, 룸메이트 쿠키 n종 배정, 창문 n개 배치, 쉐어 하우스 초대 n회 → 현재 RequirementData에 하우징 관련 enum 없음 (`HousingStructurePossessionCountSoftLimit` 세팅만 존재). 하우징 기능 개발과 같이 서버·클라 요청
- 미션 달성별 쿠키 방 외형 변화는 prefab 연출 (데이터 없음)

### (o) 빛의 탐험 – `RoadGachaEvent` (신규 타입)
- 데이터 구조 제안 시트: [빛의 탐험 데이터 구조 (Google Sheet)](https://docs.google.com/spreadsheets/d/1uAT2Yjziw2SikK5iB2ZCStT2vV_pcrUmqQzTgJ8juAg/edit?gid=0#gid=0) (`시트1` = 정리본, `시트1_사본` = 최초 초안)
- 이벤트 ID `[이벤트_빛의탐험_세인트솔트]`, prefab `neon_gauge_gacha_event`, 가이드 `[컨텐츠가이드_빛의탐험]` (시즌 공용 신규)
- 레퍼런스: 전리품 대작전 `[이벤트_가챠_전리품_06]` (포인트·전리품·미션 구조를 이어받고 보드 이동·빛 범위·? 칸을 추가)

| 시트 | 구분 | 작업 |
|---|---|---|
| EventData.EventInfo | 기존 | `EventType=RoadGachaEvent`, 재화 `[전리품용활동포인트07]`, 환급 `[이벤트_전용아이템환전_공용]` |
| EventData.EventSchedule | 기존 | `[neon1_빛의탐험_세인트솔트]`, `##neon1_start_after_30m##` ~ `##neon2_end##` |
| EventGachaData.RoadGachaEventInfo | **신규** | 이벤트 1행: `PointItemId`, `DailyPointLimit`(4,000), `CookieCharacterId`, `BoardRowCount`(3), `VisibleColumnCount`(7), `CookieColumnIndex`(3), `GuaranteeGradeColumnCount`(`RoadGachaTileGrade.Legendary, 15`), `AutoExplorePriorityTypes` |
| EventGachaData.RoadGachaTileRate | **신규** | 칸 등급별 `Weight` (Common 60 / Rare 25 / Epic 12 / Legendary 1 / Mystery 10) |
| EventGachaData.RoadGachaObject | **신규** | 등급×종류(Monster/Obstacle/TreasureChest) 오브젝트 풀 (장애물은 일반 · 고급만, 고급 장애물이 더 비싸고 보상도 많음. 희귀 · 전설은 몬스터 3 + 보물 상자 1): `Weight`, `MysteryWeight`(? 칸 전용, Weight 옆), `RequirementPointCount`, `HeartCount`(연출용), `RewardChestType`, `RewardIds/RewardCounts`, `IsLootReward` |
| EventGachaData.RoadGachaLightLevel | **신규** | 빛 범위 Lv.1~3 행: `UnlockRequirementTypes/Values`(`RoadGachaReward_Count_UserState` 10/40), `RevealColumnCount`, `MoveDirectionTypes`, `RevealGradeOnDarkTile`, `TipText` |
| EventData.EventTaskInfo | 기존 | 포인트 미션 5종 (월드 탐험 100, 오늘의 현상수배 300, 광산 탐사 1,000, 아케이드 아레나 200, 열기구 800), 하루 합산 상한은 `DailyPointLimit`. Neon은 레이드가 없어 비스트레이드 대신 보스러시. 수치 기준은 `guides/RoadGachaEvent/` 문서 |
| EventGachaData.EventGachaInfo | 기존 | 등급별 `[보상_빛의탐험_세인트솔트_{등급}전리품]` + `[확률표문구_이벤트_빛의탐험_{등급}]` |
| ItemData / RewardData / ContentsGuideData | 기존 | 포인트 아이템, 등급별 RandomReward 4종, 가이드 |

- 동작 규칙: 칸 등급은 `RoadGachaTileRate`로 결정 → 같은 등급 오브젝트 중 `Weight`로 배치. **? 칸**은 등급 재추첨 없이 `RoadGachaObject` 전체 행에서 `MysteryWeight`로 1개를 뽑아 처리. 등급 보장은 **전설만** (`GuaranteeGradeColumnCount`)
- 신규 Requirement: `RoadGachaReward_Count`(FromNow, 패스·미션), `RoadGachaReward_Count_UserState`(빛 범위 해금)
- 신규 Enum: `EventType.RoadGachaEvent`, `RoadGachaTileGrade`, `RoadGachaObjectType`, `RoadGachaMoveDirectionType`, `RoadGachaAutoExplorePriorityType`
- 서버·클라 로직 (데이터 없음): 처리한 칸 재방문 무료, 뒤로 이동 불가, 열 스크롤·생성, 보드 상태 저장, 하루 포인트 합산 상한, 자동 탐험 계산, 레드닷

---

## 3. 확인 필요 / 개발 요청 리스트

| 우선 | 항목 | 관련 이벤트 |
|---|---|---|
| 높음 | 빛의 탐험 RoadGachaEvent 신규 시트 4종·Enum·Requirement 서버/클라 개발, 하루 포인트 합산 상한 로직 | o |
| 높음 | 선물상자 쌓기 일일 주화·층수 로직 (신규 시트/컬럼), 열기구 유지 여부 | i, b |
| 높음 | 하우징 미션용 RequirementType 5종 신규 | n |
| 높음 | 신규/복귀 패스 유저별 기간 처리 방식, 패시브+즉시보상 UI | l, m |
| 중 | 6주년 홀 EventType (TimeSpentEvent 유지 여부) | b |
| 중 | 비스킷 `FifthAnniversary` enum/예약 ID 재사용 vs `SixthAnniversary` 추가 | j |
| 중 | 특별상점 `ItemShop_6thFestival` 표기 → `ItemShop_Anniversary` 재사용 확정 | f |
| 낮음 | 코인 획득처 신규(쿠토체스) RequirementType 존재 확인 (보스러시는 N2 시작이라 제외) | c |
| 낮음 | 6주년 종료일 매크로 (`##otl1_end##`) 확인 | 공통 |
| 낮음 | 추억 회상 웹 URL 관리 위치, 문구(2025→2026) | k |
| 낮음 | 전용뽑기 천장 수치 (150 vs 100회) | g |

---

## 4. 경량화 관점 메모 (다음 단계 후보)

- 6주년 계열 a~h, j, k는 **5주년 행을 ID 치환해서 복제**하는 작업이 대부분 → `5주년→6주년`, `apt→neon`, `캔디애플→타임쉐도우`, 날짜 매크로 치환 규칙만 정하면 반자동화 가능
- 홀 하위 이벤트는 EventInfo / EventSchedule / AnniversaryHallNpcInfo / 숏컷이 **세트**로 움직임 → 이벤트별 체크리스트(누락 검증)로 관리하면 안정성 ↑
- n주년 공용 자산(숏컷 `[숏컷_n주년페스티벌_*]`, `ItemShop_Anniversary`, n주년 RewardData/RateInfo)은 재사용, 매년 새로 만드는 것(재화·칭호·썸네일·문구)만 입력하도록 분리

---

## 5. 신규 이벤트 구조 데이터 생성 규칙

기존 이벤트를 복제할 수 없는 신규 타입 이벤트(예: 빛의 탐험 `RoadGachaEvent`)의 구조 설계 규칙은 스킬로 옮겼다.

- 규칙: [`.claude/skills/ck-eventsheet-maker/references/structure_rules.md`](../.claude/skills/ck-eventsheet-maker/references/structure_rules.md)
- 진행 방법: [`ck-eventsheet-maker` SKILL.md](../.claude/skills/ck-eventsheet-maker/SKILL.md)
