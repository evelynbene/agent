# Claude 작업 가이드

이 디렉토리에서 작업할 때 항상 아래 참조 문서를 읽고 규칙을 따르세요.

## 필수 참조 문서

### 디자인 시스템
**파일:** [`design.md`](design.md)

프론트엔드 코드(HTML, CSS, React, Vue 등)를 작성하거나 UI 관련 작업을 할 때 **반드시 먼저 `design.md`를 읽고** 아래 내용을 준수하세요.

- **폰트:** Pretendard (CSS 변수 `--font-sans`). `Wanted Design System/colors_and_type.css` 로드 필수
- **컬러:** CSS 변수(`--bg-*`, `--fg-*`, `--line-*`) 사용. 하드코딩 금지
- **컴포넌트:** 버튼·인풋·카드·칩·토글 스펙은 `design.md` 섹션 8 참조
- **타이포:** `.ds-display-*`, `.ds-title-*`, `.ds-body-*`, `.ds-label-*`, `.ds-caption-*` 클래스 사용
- **이모지 절대 금지** — 아이콘은 `Wanted Design System/assets/icons/*.svg` 사용
- **언어 톤:** 한국어 UI는 —해요 체, 시스템 문자열은 —합니다 체

## 프로젝트 컨텍스트

- **작업 디렉토리:** `c:\Users\DSFactory\Desktop\agent`
- **플랫폼:** Windows 11, bash 셸
- **주요 산출물:** AI 문제 평가 멀티 에이전트 시스템 (PRD · PLAN · DESIGN 문서 참조)

## 관련 문서 인덱스

| 문서 | 용도 |
|------|------|
| [`design.md`](design.md) | Wanted 디자인 시스템 전체 토큰·컴포넌트 스펙 |
| [`PRD_AI_Problem_Evaluator_Agent.md`](PRD_AI_Problem_Evaluator_Agent.md) | 제품 요구사항 정의서 |
| [`PLAN_AI_Problem_Evaluator_Agent.md`](PLAN_AI_Problem_Evaluator_Agent.md) | 구현 계획 및 스프린트 |
| [`DESIGN_AI_Problem_Evaluator_Agent.md`](DESIGN_AI_Problem_Evaluator_Agent.md) | 기술 아키텍처 설계서 |
