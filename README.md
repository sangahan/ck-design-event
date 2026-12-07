# ck-design-event

이벤트 기획·데이터 작업을 위한 Claude 스킬과 가이드 모음입니다. 목표는 **[이벤트 작업 경량화]**: 쿠키런 킹덤 이벤트 데이터 작업을 쉽고 안정적으로 진행하는 것입니다.

## 스킬 목록

| 스킬 | 설명 |
|---|---|
| `ck-eventdraft-maker` | 신규 타입 이벤트(기존 이벤트 복제가 안 되는 이벤트, 예: 빛의 탐험 `RoadGachaEvent`)의 데이터 구조 제안 구글 시트를 실버전으로 정비합니다. 기획서 요소 점검, 개발 용어 변수, 신규 시트·컬럼, ID 규칙, Requirement·Enum 리스트를 정리하고, 사용자가 고친 시트 기준으로 규칙을 다시 맞춥니다. |

## 가이드

| 문서 | 내용 |
|---|---|
| `guides/Neon_이벤트타입별_데이터가이드.md` | Neon(N1) 빌드 담당 이벤트 15종의 이벤트 타입별 데이터 작업 방법 (레퍼런스 이벤트, 시트별 작업, 확인 필요 리스트) |

## 사용 방법 (Claude Code)

1. 이 저장소를 받습니다.
   ```
   git clone https://github.com/sangahan/ck-design-event.git
   ```
2. 저장소 폴더에서 Claude Code를 엽니다. `.claude/skills/` 안의 스킬이 자동으로 인식됩니다.
3. 사용 전에 `git pull`로 최신 스킬을 받습니다.
4. 구조 시트 링크와 기획서를 주고 요청합니다.
   ```
   ck-eventdraft-maker 스킬로 [구글 시트 링크] 데이터 구조 시트를 실버전으로 정비해줘
   ```

## 필요한 준비

- Google Sheets(또는 Drive), Figma 커넥터를 본인 계정으로 인증합니다.
- 레퍼런스 데이터 조회용으로 로컬 `ck-patch-data-4` 저장소가 필요합니다 (읽기만 합니다).

## 수정 방법

- 스킬 내용(`.claude/skills/<스킬명>/SKILL.md`, `references/`)을 고친 뒤 커밋·푸시합니다.
- 규칙을 바꾸면 `references/feedback_log.md`에 이유와 영향을 함께 남깁니다.
- 스킬 원본은 이 저장소입니다. claude.ai에 올린 스킬 패키지는 원본이 아닙니다.
