# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 저장소 성격

빌드/린트/테스트 체계가 없는 **쿠키런 킹덤 이벤트 기획·데이터용 Claude 스킬과 가이드 모음**이다. 스킬은 `.claude/skills/<스킬명>/` 아래에 있고, 진입점은 `SKILL.md`(동작 규칙), 세부 규칙은 `references/`다. 빌드별 이벤트 데이터 가이드는 `guides/`에 둔다. 스킬 원본은 이 저장소이며 claude.ai에 올린 패키지는 원본이 아니다. 규칙을 고칠 때는 SKILL.md/references를 직접 수정하고, 사용자가 말할 때만 커밋·푸시한다.

사용자와 문서는 한국어다. 응답·커밋 메시지·문서도 한국어로 쓴다. 커밋 제목 형식은 `스킬명: 변경 요약` (가이드만 고치면 `guides: 변경 요약`).

## 문서 작성 시 사람 관련 표현

md·스킬 파일을 만들거나 고칠 때 항상 적용하고, 커밋 전에 바뀐 내용을 다시 훑어 해당 문장을 고친 뒤 커밋한다. 세션·슬랙·시트 내용을 옮겨 적을 때 특히 확인한다.

- 실명은 가급적 쓰지 않는다. 날짜와 결정 내용, 필요하면 역할(서버 담당자 등)로 적는다.
- 특정인을 평가하는 것처럼 읽히는 표현을 쓰지 않는다. 이름이 없어도 담당 범위나 대화 링크로 누구인지 짐작되면 같다. 문제와 예방법만 중립적으로 적고, 동료의 피드백은 원문 대신 요지로 쓴다.

## 스킬·문서 흐름

- `guides/이벤트_담당자_공용가이드.md`: 모든 빌드(OTL, POP, QQQ …) 공용 규칙의 기준 문서. 이벤트 데이터·밸런스·QA 작업 전에 먼저 읽는다. 공용 규칙은 여기에, 특정 빌드의 ID·수치는 `{빌드}_` 문서에 적는다.
- `guides/{빌드}_이벤트타입별_데이터가이드.md`: 빌드 담당 이벤트를 타입별로 정리. 복제형 이벤트(레퍼런스 행을 ID 치환)는 여기 방법대로 작업한다.
- `ck-eventsheet-maker`: 복제가 안 되는 신규 타입 이벤트의 구조 제안 구글 시트를 정비한다. 규칙은 `references/structure_rules.md`, 변경 이력은 `references/feedback_log.md`.
- `ck-eventdata-maker`: 복제형 이벤트의 가데이터를 `ck-patch-data-5/protobuf/<날짜_시각>_이벤트파일/`에 `<원본명>_clude.xlsx` 사본으로 만든다(원본 미수정, 노랑=작업 행·시트탭, 분홍+굵게=임시 ID, 수식 셀 유지, `<날짜_시각>_작업브리핑.xlsx`). 밸런스(보상) 시트가 있으면 복제 계획 위에 시트 값을 덮어쓴다(`sheet_apply.py`, 없는 ID·REQ는 지어내지 않고 기존 값을 분홍으로). 파이프라인 스크립트는 `scripts/`.
- 일반 데이터 초안 생성·개발 관점 리뷰는 `ck-patch-data-5` 저장소의 `data-proposal-draft` / `data-proposal-review` 스킬이 맡는다.

## 외부 인터페이스

- 패치 데이터: 로컬 `ck-patch-data-5` 저장소. `protobuf/*Data.xlsx`가 원본, `text/*.toml`이 덤프다. 조회는 그 저장소의 `scripts/query-data` 도구(`rows` / `lookup` / `find`)로 하고, **이 저장소 작업 중에는 패치 데이터를 고치지 않는다.**
- 구글 시트: 데이터 구조 제안 시트. 시트 작업 전 `anthropic-skills:google-workspace` 스킬을 로드한다.
- Figma: 이벤트 기획서 (「2027 킹덤 이벤트 기획서 (Neon~)」 등).

## 환경 참고

- Windows + Git Bash/PowerShell. 임시 작업물은 세션 scratchpad 또는 `%TEMP%` 하위 폴더에 둔다.
- Python을 한글 출력과 함께 돌릴 때는 스크립트 안에서 `sys.stdout.reconfigure(encoding="utf-8")`를 쓰고, 경로는 `C:/...` 형식으로 넘긴다.
