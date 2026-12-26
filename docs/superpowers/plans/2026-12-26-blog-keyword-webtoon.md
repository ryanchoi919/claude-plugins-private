# 키워드 분석 + webtoon-desk 연결 구현 계획

> **For agentic workers:** superpowers:executing-plans로 순서대로 실행한다.

**Goal:** 검색량·SERP로 글감을 고르고, 승인된 글을 webtoon-desk로 넘긴다.
**Architecture:** 결정적인 작업(자동완성, CSV 읽기, 대장 병합)은 스크립트가, 판단은 스킬이 맡는다. 새 기능은 CONSTITUTION 선택 항목이 있을 때만 켜진다.
**Tech Stack:** Python 3.10+ 표준 라이브러리, pytest, Claude Code 스킬(Markdown)
**Spec:** `docs/superpowers/specs/2026-12-26-blog-keyword-webtoon-design.md`

## Global Constraints
- 선택 항목이 없으면 기존 승인 7번과 단계가 그대로다.
- 모르는 검색량은 빈 값 + `unknown`. 0이나 추정치로 쓰지 않는다.
- 이미지 생성은 비용 승인 뒤에만. 커밋·푸시·병합은 사용자 승인 뒤에만.

## Review Focus
1. 저지출 계정의 플래너 값(50/500/5000)은 정확한 값이 아니라 구간 → 범위로 저장
2. 한국어 화면에서 받은 CSV → 열을 인식
3. 다시 가져온 파일의 빈 값 → 기존 검색량을 지우지 않음
4. 같은 검색어의 대소문자·공백 차이 → 한 행
5. 깨진 파일·빈 파일 → 대장을 바꾸지 않고 오류

## Tasks
- [x] **1. `scripts/keyword_volume.py`** (test: `tests/test_keyword_volume.py`)
  - `parse_volume(text) -> tuple[int, int] | None`, `read_planner(path) -> list[dict]`, `merge(rows, incoming) -> list[dict]`, `fetch_suggestions(seed, geo, lang) -> list[str]`
  - CLI: `suggest --seed S... --geo US --lang en [--expression E] [--ledger P]`, `import-planner --csv P --ledger P --geo US --lang en [--expression E]`
  - 열: `query,expression,volume_min,volume_max,source,geo,lang,checked_on,status`; 상태 `exact|range|unknown`; 키 `(query, geo, lang)`
- [x] **2. 새 스킬** `keyword-research`, `comic-handoff`
- [x] **3. 기존 스킬 연결** 설계 4.5의 표대로. `tests/test_skill_contracts.py`가 기본 승인 7번과 조건부 문구를 확인
- [x] **4. webtoon-desk 0.2.0** 글에서 시작, 컷 수, 승인 묶기
- [x] **5. koreanoutloud `CONSTITUTION.md`** 별도 worktree
- [x] **6. 시험** 테스트 전체, "아이고"로 키워드 → 글 → 콘티 → 프롬프트, 존댓말 오류 검출
