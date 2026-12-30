# Neon(N1) 빌드 담당 이벤트 – 가데이터 작업 계획 (빛의 탐험 제외)

> **Neon 빌드 기록이다.** 모든 빌드 공용 규칙은 [이벤트_담당자_공용가이드.md](이벤트_담당자_공용가이드.md)를 본다. 아래 ID · 날짜 · 미정 항목은 작성 시점 기준이다.
> 기준: `ck-patch-data-4` develop 덤프(2026-12-04), Figma「2027 킹덤 이벤트 기획서 (Neon~)」
> 범위: (a)~(n) 14종. (o) 빛의 탐험은 구조 회의 후 별도 진행
> 이벤트별 상세 설명은 [Neon_이벤트타입별_데이터가이드.md](Neon_이벤트타입별_데이터가이드.md)

---

## 0. 작업 원칙

### 0-1. 기존 규칙을 읽고 이번 차례로 교체
| 대상 | 5주년(레퍼런스) | 6주년(이번) |
|---|---|---|
| 이벤트 ID | `[이벤트_5주년_xxx]`, `[이벤트_출석_5주년1차]` | `[이벤트_6주년_xxx]`, `[이벤트_출석_6주년1차]` (기획서 ID) |
| 하위 행 ID | 이벤트 ID + `_01`… / `_그룹_n_n` / `_칸_n` | 같은 접미사 유지 |
| 스케줄 ID | `[apt1_5주년_xxx]` | `[neon1_6주년_xxx]` |
| 시작일 | `##apt1_start_after_30m##` | `##neon1_start_after_30m##` |
| 종료일 | `##blue2_end##` (APT~B2 43일) | 2027-02-24 (O1 종료) → **O빌드 매크로 미정의** (2-3 참고) |
| 시즌 재화·아이템 | `[5주년_이벤트코인]`, `[5주년_주사위]` … | `[6주년_이벤트코인]`, `[6주년_주사위]` … |
| 빌드 기간제 아이템 | `…_기간제_apt` | `…_기간제_neon` |
| 연도 | `2025` (예: `[선택상자_2025_에픽쿠키]`) | `2026` |
| 테마 쿠키 | 캔디애플맛 쿠키 (`[수집아이템_캔디애플스킨_5주년]`) | 타임쉐도우 쿠키 |
| 리소스 키 | `apt_5th_…` | `neon_6th_…` (기획서 키 우선) |
| n주년 공용 | `[숏컷_n주년페스티벌_*]`, `[보상_n주년_*]`, `ItemShop_Anniversary` | **그대로 재사용** |

### 0-2. 보상 소스 판정 기준
없는 ID를 데이터에 그대로 쓰지 않는다. 보상 하나하나를 아래 셋 중 하나로 정한다.

| 판정 | 조건 | 처리 |
|---|---|---|
| **A. 직접 추가** | 이벤트 운영용 재화·토큰·랜덤 보상처럼 이벤트 담당이 만드는 데이터이고, 아트가 "기존 리소스 사용"이거나 키만 바꾸면 되는 것 | 5주년 행을 복제해 ID·이름·만료·리소스 키를 바꿔 **관련 시트까지 함께** 추가 (ItemData.Item + ItemExpire + ChargeableItemAttributes 등) |
| **B. 임시 대체** | 신규 아트·별도 담당이 필요한 것 (프로필, 칭호 아이콘, 스킨, 마이쿠키 스티커·아바타, 전설 비스킷, 랜드마크, 빌드 기간제 뽑기재화) | **이미 있는 비슷한 ID**를 넣고 아래 2장 목록에 올린다. 실보상이 생기면 교체 |
| **C. 그대로 재사용** | 시즌과 무관한 공용 아이템·n주년 공용 데이터 | 그대로 사용 |

---

## 1. 이벤트별 작업 파일·시트

괄호 숫자 = 5주년 레퍼런스 행 수 (복제 기준)

### (a) 6주년 출석 – 레퍼런스 `[이벤트_출석_5주년1차]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo (1) | `[이벤트_출석_6주년1차]`, prefab `neon_daily_attendance_01` |
| EventData | EventSchedule (1) | `[neon1_출석_6주년1차]` |
| EventData | CustomEvent (25) | 지정 출석 4행(2027년 주말 날짜 재계산) + 누적 21행, 보상 교체 |

### (b) 6주년 이벤트 전용 맵(홀) – 레퍼런스 `[이벤트_5주년_페스티벌_홀]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo (1) / EventSchedule (1) | `SeasonResourceKey=neon_6th_main_map`, 재화 `[6주년_이벤트코인]` |
| EventData | AnniversaryHallNpcInfo (13) | NPC 배치·아이콘 키 `neon`으로, 각 하위 이벤트 ID로 숏컷 값 교체 |
| EventData | EventDialog (12) | `[이벤트_6주년_페스티벌_홀_대사_01~12]` |
| EventData | TimeSpentEvent (1) | 열기구 유지 시에만 (2-3 결정 사항) |
| EventGachaData | EventGachaInfo (1) | 열기구 보상 확률표 (유지 시) |
| RewardData | RandomReward / WaitingReward | `[보상_탐사완료_6주년_열기구(_대성공)]` (유지 시) |
| ItemData | Item / ItemExpire | 6주년 코인·열기구 아이템 |
| HotTimeData | OperationHotTime (1) | `[핫타임_6주년_6주년코인획득량증가]` |
| ContentsUnlockData | ContentsUnlock (1) | `[컨텐츠_6주년_페스티벌_홀]` |
| BannerData / ContentsGuideData / TutorialData / CutsceneData | 각 시트 | 배너·가이드·튜토리얼(12스텝) |

### (c) 6주년 코인 모으기 – 레퍼런스 `[이벤트_5주년_코인모으기]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo (1) / EventSchedule (1) | 숏컷 `[숏컷_n주년페스티벌_코인모으기화면]` 재사용, Navigation → 6주년 룰렛 |
| EventData | EventTaskInfo (10) | 획득처 미션 (쿠토체스·보스러시 RequirementType 존재 확인) |
| EventData | EventItemCountSetting (1) | 집계 아이템 `[6주년_이벤트코인]` |
| EventData | CustomEvent (5) | 누적 코인 게이지 보상 |
| KingdomData / ItemData | ProfileTitle / Item | 누적 코인 칭호 (B 임시) |

### (d) 6주년 보드게임 – 레퍼런스 `[이벤트_5주년_주사위]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo / EventSchedule / CustomEvent (3) | 완주 횟수 보상 |
| EventMinigameData | LaddersAndSlidesEventConfig (1) | 말 쿠키 `[타임쉐도우쿠키]`, 주사위 아이템 |
| EventMinigameData | LaddersAndSlidesEvent (40) | 보드판 2그룹×20칸, 칸 보상 교체 |
| EventGachaData | EventGachaInfo (1) | 완주 보상 확률표 |
| RewardData | RandomReward | `[6주년_행운주사위_완주보상]` |
| ItemData | Item / ChargeableItemAttributes / ItemExpire | `[6주년_주사위]`, `[6주년_주사위_무료]` |

### (e) 6주년 룰렛 – 레퍼런스 `[이벤트_5주년_룰렛]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo / EventSchedule / CustomEvent (1) | |
| EventGachaData | BulletinboardEvent (8) / BulletinboardStepInfo (1) | 슬롯 8칸, `[이벤트_6주년_룰렛_보상그룹_1]` |
| ItemData | Item / ChargeableItemAttributes / ItemExpire | `[6주년_룰렛돌리기토큰]` (6시간 충전, 최대 2) |
| AdvertisementData | (광고 토큰) | 기존 `[광고_3주년_룰렛돌리기토큰]` 재사용 여부 확인 |

### (f) 6주년 특별 상점 – 레퍼런스 `[이벤트상점_5주년_페스티벌]`
| 파일 | 시트 | 작업 |
|---|---|---|
| ItemShopData | ItemShopManagement (1) | `[이벤트상점_6주년페스티벌]`, `ItemShop_Anniversary` 재사용 권장 |
| ItemShopData | ItemShopSlot (28) | `[분할_ItemShopSlot_이벤트상점_6주년페스티벌]`, `[상품_이벤트상점_6주년페스티벌_0001~0028]` |
| ItemShopData | ShopSlotItem (12) | 가격 재화 `[6주년_이벤트코인]` / 스킨 재화, 판매 품목 교체 |
| EventData | EventInfo (1) / AnniversaryHallNpcInfo | 상점 NPC 숏컷 |

### (g) 6주년 전용 뽑기 – 레퍼런스 `[이벤트뽑기_5주년_프리미엄_확률업]`
| 파일 | 시트 | 작업 |
|---|---|---|
| GachaShopData | GachaShopGroup (1) / GachaShop (3) / GachaGroupMoviePrefab (1) | 1회·10회·천장 (천장 150 → 기획서 100회 확인) |
| ItemData | Item / ItemExpire | `[쿠키커터_확률업_6주년]`, `[확정포인트_확률업_6주년]` |
| RewardData | RandomReward | `[보상_n주년_프리미엄_확률업뽑기_1회]`, `…천장_슈퍼에픽등급이상확정` **재사용** (픽업 쿠키 구성 확인) |
| GachaShopData | 매일 무료 선물 | `[매일무료선물_5주년]`·`[보상_매일무료선물_5주년]`(36행) 6주년판 필요 여부 확인 |

### (h) 6주년 타이틀 퍼즐 – 레퍼런스 `[이벤트_5주년_타이틀조각모음]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo / EventSchedule | |
| EventData | PieceCollectionEvent (195) | 13그룹×15조각, 2026 타이틀 12종 텍스트·썸네일 `neon_6th_puzzle_thumbnail_{n}` |
| EventData | CustomEvent (14) | 액자 완성·최종 보상 |
| CutsceneData | (13) | `[컷씬_타이틀퍼즐_6주년_01~13]`, `fx_cutscene_puzzle_6th_{n}` |
| RecordTowerData | StoryRecordGroup (1) / StoryRecord (13) | `[기록의탑_6주년타이틀퍼즐(_01~13)]` |

### (i) 6주년 선물상자 쌓기 – 신규 (참고 `[이벤트_섬꾸미기_부쉐엘]` 스탬프)
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo / EventSchedule | `[이벤트_6주년_선물상자쌓기]` |
| EventData | CustomEvent | 스탬프 미션 10종 + 전체 달성 보상 (`ClearCount_EventMission`) |
| EventData | CustomEvent | 일일 출석 주화는 홀 `[이벤트_6주년_페스티벌_홀]` 1행 (3·4주년 방식, 2026-12-07 확정: 층수별 주화 증가 스펙 삭제) |
| (개발 확인) | — | 층수·홀 중앙 선물상자 단계(받침/1~5층/토퍼)를 진행도로 표시하는지 |

### (j) 6주년 특별 비스킷 대장간 – 레퍼런스 `[이벤트_5주년_비스킷_대장간]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo / EventSchedule / CustomEvent (6) / EventDialog (2) | 미션 5종 + 전체 달성 |
| BeascuitData | BeascuitAttribute (1) | 재설정 비용 `[6주년_이벤트코인]`, 기간, 해금 ID |
| ContentsUnlockData | ContentsUnlock (1) | `[컨텐츠_이벤트_비스킷대장간]` 값만 6주년 이벤트로 |
| ReservedIdData | ReservedUnlockIdForClient | `BeascuitAnotherResetFifthAnniversary` 재사용 여부 (개발 확인) |
| BeascuitData / ItemData / RewardData | Beascuit (8) / Item / SelectableReward·SelectablePool | 6주년 전설 비스킷 8종 + 선택상자 (B 임시) |

### (k) 6주년 추억 회상 – 레퍼런스 `[이벤트_5주년_추억회상]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo (1) | prefab `neon_6th_remind`, `AcknowledgeEventRewardIds/Quantities` (5주년: 크리스탈 500 + 무지개큐브 200, C 재사용) |
| EventData | EventSchedule (1) | |

### (l) 신규 패스(새싹) – 레퍼런스 미니패스 `[이벤트_이벤트패스_무한생존]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo / EventSchedule / EventPassInfo (1) | `[이벤트_이벤트패스_신규]`, prefab `beginner_mini_pass` |
| EventData | CustomEvent (40) / EventPassMission (80) | 포인트 미션, 단계 보상 |
| ItemData | Item / ItemExpire | 패스 포인트 (신규·복귀 공용 아이콘 신규 → 키 임시) |
| MailData | RewardMail | 무료/패스/보너스 메일 |
| ShopData / PassiveData | ShopManagement·PackageShop·ShopDisplayContents / PassiveGroup·PassiveItem | 패스 상품·패시브 → **패키지 담당 영역, 가데이터에서는 기존 미니패스 상품 구조만 확인** |
| (개발 대기) | — | 유저별 기간(새싹 가이드 기간), 패시브+즉시보상 UI |

### (m) 복귀 패스(웰컴백) – 레퍼런스 미니패스 + `[이벤트_복귀유저가이드_출석]`
(l)과 같은 시트 + EventInfo `EventTriggerRequirementTypes=Logout_Day_Count_UserState`, `HideConditionType=ReturnUser` 패턴 확인. 패스 포인트 만료 시 삭제(ItemExpire).

### (n) 하우징 가이드 – 레퍼런스 `[이벤트_호감도참여유도_010]`
| 파일 | 시트 | 작업 |
|---|---|---|
| EventData | EventInfo / EventSchedule / Navigator (1) | `[이벤트_하우징_01]`, 쿠키 하우스 숏컷 |
| EventData | CustomEvent | 모두 달성 1행 + 개별 미션 5행 |
| (개발 대기) | — | 하우징 RequirementType 5종 없음 → **미션 행은 조건 비운 채 두지 않고 보류**, 모두 달성 행 구조만 준비 |

---

## 2. 보상 소스 판정 목록

### 2-1. A. 직접 추가 (이벤트 담당이 데이터까지 추가)
| 신규 ID (안) | 복제 원본 | 추가할 시트 | 리소스 키 |
|---|---|---|---|
| `[6주년_이벤트코인]` | `[5주년_이벤트코인]` | ItemData.Item, ItemExpire | 신규 주화 아이콘 요청 중 → 키 확정 전 5주년 키 임시 (**목록 안내**) |
| `[수집아이템_타임쉐도우스킨_6주년]` | `[수집아이템_캔디애플스킨_5주년]` | Item, ItemExpire | `neon_collect_item_01` (기획서) |
| `[6주년_주사위]`, `[6주년_주사위_무료]` | 5주년 주사위 2종 | Item, ChargeableItemAttributes, ItemExpire | 기존 리소스 (기획서) |
| `[6주년_룰렛돌리기토큰]` | `[5주년_룰렛돌리기토큰]` | Item, ChargeableItemAttributes, ItemExpire | 기존 리소스 |
| `[쿠키커터_확률업_6주년]`, `[확정포인트_확률업_6주년]` | 5주년 2종 | Item, ItemExpire | 기존(3주년) 리소스 |
| `[납품권_이벤트_6주년_기간제_neon]` | `[납품권_이벤트_5주년_기간제_apt]` | Item, ItemExpire | 기존 리소스 |
| `[6주년_열기구_즉시완료아이템]` | `[5주년_열기구_즉시완료아이템]` | Item, ItemExpire | **열기구 유지 시에만** |
| `[6주년_행운주사위_완주보상]` | `[5주년_행운주사위_완주보상]` (+분할 8행) | RewardData.RandomReward | — |
| `[이벤트_6주년_룰렛_보상그룹_1]` | 5주년 보상그룹 | EventGachaData | — |
| `[보상_탐사완료_6주년_열기구(_대성공)]` + WaitingItem | 5주년 열기구 보상 | RewardData, Item | **열기구 유지 시에만** |
| `[보상핫타임_6주년_쿠키하우스생산속도가속]` | 5주년 RewardHotTime | HotTimeData.RewardHotTime | — |
| `[핫타임_6주년_6주년코인획득량증가]` | 5주년 OperationHotTime | HotTimeData.OperationHotTime | — |

### 2-2. B. 임시 대체 (기존 ID로 넣고 실보상 나오면 교체) – **교체 필수 목록**
| 이벤트 | 필요한 실보상 (기획서) | 임시로 넣을 기존 ID | 담당 영역 |
|---|---|---|---|
| f 상점 | 타임쉐도우 쿠키 페스티벌 스킨 | `[스킨_캔디애플맛쿠키_01]` | 스킨 (CookieSkinData) |
| f 상점 | 6주년 타임쉐도우 프로필 1종 | `[프로필_이벤트081]` (5주년 상점 프로필) | 프로필 (KingdomData.ProfileImage) |
| f 상점 | 6주년 마이쿠키 포토 스티커 1종 | `[프로필_커스텀쿠키스티커_016]` | 프로필 스티커 |
| f 상점 | 상점 칭호 1종 | `[칭호_이벤트_5주년상점]` | 칭호 (KingdomData.ProfileTitle) |
| f 상점 | 아바타 4종 (머리·모자·신발·한벌옷) | `[아바타_*_A빌드_5주년_보상_001]` | 마이쿠키 (CustomCookieLookData) |
| f 상점, j | 전설 6주년 비스킷 선택상자 | `[선택상자_비스킷_5주년_레전더리_8종]` | 비스킷 (BeascuitData + enum 개발 확인) |
| c 코인모으기 | 누적 코인 칭호 1종 (신규 아이콘) | `[칭호_이벤트_5주년누적코인]` | 칭호 |
| c 코인모으기 | 아바타 등장식 | `[아바타_등장식_A빌드_5주년_보상_001]` | 마이쿠키 |
| d 주사위 | 완주 칭호 (아이콘 기존 사용, 칭호명 6주년) | `[칭호_이벤트_5주년주사위]` | 칭호 |
| d 주사위 | 아바타 얼굴장식 | `[아바타_얼굴장식_A빌드_5주년_보상_001]` | 마이쿠키 |
| h 퍼즐 | 아바타 손가방 | `[아바타_손가방_A빌드_5주년_보상_001]` | 마이쿠키 |
| g 뽑기 | 6주년 밀키웨이 프로필 (기획서 연출 리소스) | 사용처 확인 후 결정 | 프로필 |
| i 선물상자 | 3단 선물박스 탑 랜드마크 | 미정 (사용처 개발 대기) | 랜드마크 (StructureResourceData) |
| i 선물상자 | 6주년 이스트 광석(비스킷 창고 확장) | `[5주년_비스킷창고확장보물]` | 패시브 아이템 |
| a 출석 | 운명 쿠키 뽑기 기간제 재화 (N빌드판 없음, 숙명 ID는 운명으로 통일됨) | `[뽑기재화_운명쿠키뽑기_기간제_meow]` 임시 (원본 `[뽑기재화_숙명쿠키뽑기_기간제_apt]`는 만료된 기간제) | 뽑기 (빌드 기간제 재화) |
| l·m 패스 | 패스 보상 (기획서 미정: 아이템 A/B/C) | 무한생존 미니패스 보상 구성 | 패스·패키지 |

> 6주년용으로 이미 있는 것은 `[데코_6주년OST앨범]`(StructureResourceData) 하나뿐이다. 프로필·칭호·스킨·스티커·아바타·비스킷은 모두 아직 데이터가 없다 (프로필 이벤트 번호는 118, 스티커는 023까지 사용 중).

### 2-3. 날짜·결정 사항 (2026-12-07 확정)
| 항목 | 처리 |
|---|---|
| 6주년 종료일 | `##otl1_end##` (2027-02-24 08:59:59) — 확정 |
| 열기구 | **진행 안 함** (기획서 이미지는 작년 참고). 열기구 NPC·슬롯·아이템·TimeSpentEvent·EventGachaInfo 만들지 않음 |
| 홀 EventType | 열기구가 없으므로 `CustomEvent` (4주년 홀 선례) |
| 패스 보상·패시브 | 패키지 담당이 제작. 가데이터는 **기존 보상핫타임을 임시 패시브로** 넣고 4장 목록에 기록 |
| 특별 상점 `ItemShop_6thFestival` | `ItemShop_Anniversary` 사용 (신규 enum이면 개발) |
| 비스킷 `FifthAnniversary` enum | 5주년 값 사용 (`SixthAnniversary` 추가 시 교체) |

### 2-4. C. 그대로 재사용 (시즌 무관)
- 공용 재화·아이템: `[무지개큐브]`, `[크리스탈]`, `[보물뽑기권]`, `[빅스테미너]`, `[빨리감기태엽장치]`, `[마이쿠키뽑기재화]`, 비스킷 재설정 아이템, 영혼석·선택상자류
- 연도 교체만: `[선택상자_2025_에픽쿠키]` → **`[선택상자_2026_에픽쿠키]` (이미 있음)**
- n주년 공용: `[숏컷_n주년페스티벌_*]`, `[보상_n주년_프리미엄_확률업뽑기_1회]`, `[보상_n주년_프리미엄_확률업뽑기천장_슈퍼에픽등급이상확정]`, `ItemShop_Anniversary`, `[이벤트_전용아이템환전_공용]`

---

## 3. 작업 순서 (제안)
1. **공용 소스 먼저**: 2-1 A 아이템·보상 추가 (ItemData → RewardData → HotTimeData)
2. **독립 이벤트**: (a) 출석, (k) 추억 회상, (n) 하우징(구조만)
3. **홀 하위 이벤트**: (c) → (d) → (e) → (g) → (h) → (j) → (f) 상점(다른 이벤트 재화를 가격으로 씀)
4. **홀**: (b) AnniversaryHallNpcInfo는 하위 이벤트 ID가 다 생긴 뒤 숏컷 값 연결
5. **패스**: (l)(m) 이벤트 데이터만, 상품·패시브는 패키지 담당과 협의
6. **(i) 선물상자 쌓기**: 스탬프 미션 10 + 전체 달성 데코. 일일 주화는 홀 출석 1행
7. 마지막에 2-2·2-3 목록을 다시 확인해 임시 ID가 남은 곳을 정리해 전달

---

## 4. 작업 결과 (2026-12-07, ck-patch-data-4 `_clude` 사본 · 원본 미수정)

> **작업 위치:** `ck-patch-data-4/protobuf/20261207_1408_이벤트파일/`의 `<원본명>_clude.xlsx` 14개 (git exclude, 커밋 안 함). 원본 `protobuf/`·`text/`는 수정하지 않았다.
> 작업 시트탭·추가 행 = 노란색, 임시 ID 셀 = 분홍+굵게. **기준 목록은 같은 폴더의 `20261207_1408_작업브리핑.xlsx`** (작업내역: 추가 행 번호 / 임시ID_주의사항: 임시 ID 51종·223셀, 주의사항, 재사용 리소스 키). 아래 4-2는 요약이다.

### 4-1. 반영 범위
- 새 행 588개 + 기존 행 3개 수정, 워크북 14개: EventData, ItemData, RewardData, HotTimeData, EventMinigameData, EventGachaData, ItemShopData, GachaShopData, ContentsUnlockData, TradingData, MailData, AdvertisementData, ReservedIdData, BeascuitData
- 검증: `excel2ools validate --build neon1` = SixthAnniversary Enum 미등록 1건 외 **valid**, 덤프 diff = 계획 행과 1:1 일치 (`ItemOrder`는 시트 수식 자동 순번)
- 기간: 6주년 계열 `##neon1_start_after_30m##` ~ `##otl1_end##`, 패스·선물상자도 `##otl1_end##`, 하우징은 레퍼런스대로 `##kingdom_end##`

| 이벤트 | 새 ID | 레퍼런스 |
|---|---|---|
| a 출석 | `[이벤트_출석_6주년1차]` (지정 출석 1/15·1/22·1/29·2/5 주말) | 5주년 출석 |
| b 홀 | `[이벤트_6주년_페스티벌_홀]` CustomEvent(일일 출석 주화 100 1행), NPC 12, 대사 12, `[컨텐츠_6주년_페스티벌_홀]` | 5주년 홀(열기구 제외) |
| c 코인 | `[이벤트_6주년_코인모으기]` + 획득처 10 + 집계 | 5주년 |
| d 주사위 | `[이벤트_6주년_주사위]` 보드 40칸, 말 `[타임쉐도우쿠키]`, `[6주년_행운주사위_완주보상]` | 5주년 |
| e 룰렛 | `[이벤트_6주년_룰렛]` 슬롯 8 | 5주년 |
| f 상점 | `[이벤트상점_6주년_페스티벌]` 27슬롯(열기구 슬롯 제외), `[ShopSlotItem_6956~6982]`, 시작 2027-01-11 | 5주년 |
| g 뽑기 | `[이벤트뽑기_6주년_프리미엄_확률업]` 1회·10회·천장(150) | 5주년 |
| h 퍼즐 | `[이벤트_6주년_타이틀조각모음]` 13액자×15조각 | 5주년 |
| i 선물상자 | `[이벤트_6주년_선물상자쌓기]` 스탬프 미션 10 + 전체 달성 데코 1(스탬프 10개, 임시 `[데코_2주년케이크들개탑]`) | 부쉐엘 섬 스탬프 |
| j 대장간 | `[이벤트_6주년_비스킷_대장간]` 미션 6, 대사 2 | 5주년 |
| k 추억회상 | `[이벤트_6주년_추억회상]` 크리스탈 500·무지개큐브 200 | 5주년 |
| l 새싹 패스 | `[이벤트_이벤트패스_신규]` HideCondition NewUser, 미션 17, 단계 40 | 무한생존 미니패스 + 슈가파우더 패스 미션 |
| m 웰컴백 패스 | `[이벤트_이벤트패스_복귀]` Logout 45일 / ReturnUser, 미션 17, 단계 40 | 같음 |
| n 하우징 | `[이벤트_하우징_01]` 모두 달성 + 미션 5 | 쿠키톡 가이드 010 |

A 직접 추가: `[6주년_이벤트코인]`, `[수집아이템_타임쉐도우스킨_6주년]`, `[6주년_주사위]`, `[6주년_주사위_무료]`, `[6주년_룰렛돌리기토큰]`, `[쿠키커터_확률업_6주년]`, `[확정포인트_확률업_6주년]`, `[납품권_이벤트_6주년_기간제_neon]`(+TrainEventDeliveryTicket), `[신규패스포인트]`, `[복귀패스포인트]`, 메일 6종, 보상핫타임·운영핫타임 각 1

기존 행 수정 (매년 갱신하는 공용 행)
- AdvertisementData `[광고_3주년_룰렛돌리기토큰]` RewardIds → `[6주년_룰렛돌리기토큰]`
- ReservedIdData ReservedIdForClient `EventDeliveryTicket` → `[납품권_이벤트_6주년_기간제_neon]`
- ContentsUnlockData `[컨텐츠_이벤트_비스킷대장간]` → `[이벤트_6주년_비스킷_대장간], 5`, 기간 neon1~otl1

새 행 (기존 행 덮어쓰지 않음): BeascuitData BeascuitAttribute `SixthAnniversary` (6주년 주화·기간·대장간 숏컷). Enum `BeascuitAcquirementType SixthAnniversary`는 담당자에게 추가 요청함 → 추가 후 적용.

### 4-2. ⚠ 교체 필수 목록 (기존 ID로 임시 입력)
| # | 위치 | 임시 ID | 넣어야 할 실보상 |
|---|---|---|---|
| 1 | f 상점 ShopSlotItem | `[스킨_캔디애플맛쿠키_01]` | 타임쉐도우 쿠키 페스티벌 스킨 |
| 2 | f 상점 | `[프로필_이벤트081]` | 6주년 프로필 |
| 3 | f 상점 | `[프로필_커스텀쿠키스티커_016]` | 6주년 마이쿠키 포토 스티커 |
| 4 | f 상점 | `[칭호_이벤트_5주년상점]` | 6주년 상점 칭호 |
| 5 | f 상점 | `[아바타_머리스타일/모자/신발/한벌옷_A빌드_5주년_보상_001]` | 6주년 아바타 4종 |
| 6 | f 상점(3슬롯)·j 대장간 미션 | `[선택상자_비스킷_5주년_레전더리_8종]` | 6주년 전설 비스킷 선택상자 |
| 7 | c 누적 코인 | `[칭호_이벤트_5주년누적코인]`, `[아바타_등장식_A빌드_5주년_보상_001]` | 6주년 칭호·등장식 |
| 8 | d 완주 | `[칭호_이벤트_5주년주사위]`, `[아바타_얼굴장식_A빌드_5주년_보상_001]` | 6주년 칭호·얼굴장식 |
| 9 | h 최종 | `[아바타_손가방_A빌드_5주년_보상_001]` | 6주년 손가방 |
| 10 | h 퍼즐 13액자 | `CutsceneGroupId=[컷씬_타이틀퍼즐_5주년_01~13]`, 보상 `[이벤트보상_컷씬_*]` 13종, `ImageTitleString`(2025 타이틀명) | 2026 타이틀 12+1 컷씬·해금 아이템·문구 (기록의탑 미생성) |
| 11 | a 출석·i 층 보상·l·m 패스 | `[뽑기재화_운명쿠키뽑기_기간제_meow]` ⚠ meow2_end 만료 | `[뽑기재화_운명쿠키뽑기_기간제_neon]` (뽑기 담당 생성 후) |
| 12 | l·m 패스 EventPassInfo·단계 조건 | `[샵_무한생존미니패스_duck]` | 패스 상품 ID (패키지 담당) |
| 13 | l 패스 유료 1단계 | `[보상핫타임_초보자_현상수배획득량증가]` (임시 패시브) | 새싹 패스 패시브 |
| 14 | m 패스 유료 1단계 | `[보상핫타임_복귀퀘_생산품재료가속]` (임시 패시브) | 웰컴백 패스 패시브 |
| 15 | l·m 패스 단계 보상 전체 | 무한생존 미니패스 구성(시즌 코인 → `[크리스탈]`), 20단계 `[프로필_이벤트098/099]` | 패스 보상 확정안 |
| 16 | i 선물상자 미션 10 | 섬 스탬프 미션 조건·보상 | 6주년 스탬프 미션 10종 |
| 17 | n 하우징 미션 5 | 쿠키톡 미션 조건(`Cookietalk_*`) | 하우징 RequirementType 5종 (담당자 제작) |
| 18 | i 전체 달성 보상 | `[데코_2주년케이크들개탑]` | 6주년 선물상자 탑 데코 (3단 + 토퍼) |
| 19 | j BeascuitAttribute | `SixthAnniversary` (Enum 미등록) | 담당자 Enum 추가 후 유효 |

확인 권장: j 대장간 보상 `[아바타_렌즈_색상_43]`(5주년 그대로), g 뽑기 픽업 쿠키 구성·천장 150, 아이템 아이콘 `icon_anniversary_coin_5th`(주화 신규 아이콘 요청 중), 신규 리소스 키(`neon_6th_*`, `neon_collect_item_01`, `neon_daily_attendance_01`, `beginner_mini_pass`, `return_mini_pass`, `neon_mini_pass_level_icon_point`, `neon_housing_guide`, `neon_6th_anniversary_cake`), 홀 NPC에 선물상자 이벤트 연결, 빌드 네비게이터(Navigator) 미연결

### 4-3. 이벤트 문구 반영 (2026-12-07)
- 출처: [이벤트] 킹덤 이벤트문구 검토 및 관리 시트 (https://docs.google.com/spreadsheets/d/1UXglVu9NZqQed0x5_G74BjfM4Sw5uSQQATlkNRFoGH8), 탭 `Neon빌드 (6주년)`, `Neon빌드 (루틴)`
- 기준: 스토리 파트 검토 문구 → 없으면 기획 초안 문구. 현재 스토리 칸이 비어 있어 **모두 기획 초안**으로 반영 → 스토리 검토 후 다시 반영 필요
- 반영: 이벤트 title/desc(c 코인, d 주사위, e 룰렛, g 뽑기 탭명, h 전시회, j 대장간, k 추억회상, i 선물상자, l·m 패스, n 하우징), 홀 미션 문구, 아이템 4종 이름·설명, 홀 NPC 대사 15줄, 대장간 대사 2줄 (66칸 중 33칸 변경). 5주년 '청사과 코인' 치환으로 생긴 조사 오류(주화으로/주화을)도 정리됨
- 자리표시 남음(분홍): 주화 이름 `000 코인`, 주화 설명 '수식어·청사과 코인', 수집품 `00000`, 주사위 설명 '청사과 요정 쿠키'
- 미반영: '6주년 기념 감사 이벤트'·홀 title '다함께 즐겨요!…'·뽑기 desc(데이터 위치 없음, 배너 문구로 추정), 칭호 3종·프로필·6주년 비스킷 선택상자(대상 아이템 없음, 임시 ID 사용 중), 대장간 3번째 대사(데이터 행 없음)
- NPC 화자 변경(석류마을 쿠키→블루베리맛 쿠키, 두리안 스태프→분홍 곰젤리, 청사과 캔디애플→스킨ver 타임쉐도우): 대사만 바꿈, NPC ID 교체 필요
- 상세: `20261207_1408_작업브리핑.xlsx` › `문구 반영` 시트
