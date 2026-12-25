# notion-template-studio

노션 마켓 판매용 템플릿을 **기획 → 개발 → 테스트 → 검증** 4단계로 만드는 Claude Code 플러그인.

**실행 전제: 노션 템플릿 저장소(`~/notion-templates`, 원격 `ryanchoi919/notion-templates`)를 작업 폴더로 연 세션에서 쓴다.** 기준 문서(`AGENTS.md`, `docs/standards/`, `docs/marketplace-rules.md`)와 결과물(`templates/<slug>/`, `docs/plans/`)은 모두 그 저장소에 있고, 이 플러그인은 그것을 참조만 한다(복사하지 않음). 기준이 바뀌면 그 저장소만 고친다.

```
.claude-plugin/plugin.json
skills/
  template-plan/    1. 기획 → docs/plans/<slug>-<날짜>.md
  template-build/   2. 개발 → 노션 페이지·DB, templates/<slug>/
  template-test/    3. 테스트(기능) → templates/<slug>/user-test-<날짜>.md
  template-verify/  4. 검증(점수) → templates/<slug>/verify-<날짜>/
agents/
  template-verifier.md   과정을 모르는 검증 전용 에이전트(템플릿마다 하나)
rubrics/
  common.md              공통 80점(A 첫 화면·B 입력·C 기능·D 위계·E 휴대폰·F 빈 상태/첫인상)
  types/journal.md       기록·회상형 20점(Still There)
  types/hobby-log.md     취미 기록·평가형 20점(Coffee Notes, 와인·위스키)
  types/tracker.md       관리·점검형 20점(Dear Home, Why I Bought)
references/
  gates.md               매번 사용자 확인(제출·게시·삭제), 휴대폰 직접 확인
  notion-access.md       notion MCP·CDP 브라우저, 원본 보호·복제본 절차, 측정 조건
```

통과 기준: 90점 이상 + 치명 문제 0 + 노션 앱 휴대폰 확인(사용자).

## 설치

```
/plugin marketplace add ryanchoi919/claude-plugins-private   # 이미 추가돼 있으면 생략
/plugin install notion-template-studio@ryanchoi-private
```

설치 뒤 `~/notion-templates`에서 새 세션을 열고 `/notion-template-studio:template-verify`처럼 부르거나 "검증 돌려 줘"라고 말한다. 검증 에이전트는 `notion-template-studio:template-verifier`.

## 이력

- 0.1.0 (2026-12-25): notion-templates 저장소 안에서 처음 만들고, 같은 날 이 마켓으로 옮김. 첫 실행: Still There 71점, Coffee Notes 67점(결과는 notion-templates `templates/*/verify-2026-12-25/`).
