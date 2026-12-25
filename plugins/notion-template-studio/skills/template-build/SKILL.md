---
name: template-build
description: 기획이 정해진 노션 템플릿을 실제로 만들 때 쓴다. "템플릿 만들어 줘", "노션에 DB·메인 페이지 구성", "버튼·공식·보기 설정", "커버·예시 사진 넣기" 같은 요청. Releases 아래 독립 페이지, DB·속성·보기·템플릿 본문·버튼·예시 데이터·이미지·리스팅 초안까지. 4단계(기획 → 개발 → 테스트 → 검증) 중 2단계.
---

# 2단계: 개발

> 실행 전제: 노션 템플릿 저장소(`~/notion-templates`, 원격 `ryanchoi919/notion-templates`)를 작업 폴더로 연 세션에서 쓴다. 기준 문서(`AGENTS.md`, `docs/standards/`, `docs/marketplace-rules.md`)는 그 저장소에만 있고 이 플러그인에 복사하지 않는다. 작업 폴더 루트에 `AGENTS.md`와 `docs/standards/`가 없으면 멈추고 "노션 템플릿 저장소에서 다시 열어 달라"고 안내한다.
>
> 경로 안내: "플러그인 `X`"는 이 스킬 폴더 기준 `../../X`(플러그인 루트), "저장소 `X`"는 노션 템플릿 저장소 루트 기준.

결과물: 노션 Releases 아래 템플릿 페이지, `templates/<slug>/`(template.json, images/, listing/), 노션 대장 행.

## 먼저 읽을 것

- 기획서 `docs/plans/<slug>-*.md`와 사용자 결정
- 저장소 `README.md` "새 템플릿 추가 순서", `AGENTS.md` 4번 표에 따라 하는 일마다 해당 `docs/standards/*.md`
- 플러그인 `references/notion-access.md`, `references/gates.md`

기준 문서 내용은 여기 옮기지 않는다. 작업 단위마다 해당 문서를 열어 그대로 따른다.

## 순서

1. 대장 행 + Releases 아래 독립 페이지 + `templates/<slug>/template.json`.
2. DB·속성·관계·공식 (MCP 먼저, 아이콘·공식 필터·공식/관계 설명은 브라우저). `database.md` 설정 방법 절.
3. 기본 템플릿 본문(첫 안내는 콜아웃, 그 아래 "이 페이지" 버튼과 연결된 보기), "모든 보기에 적용".
4. 메인 페이지(왼쪽 버튼·사용 순서, 오른쪽 핵심 보기, 주의 문구는 토글).
5. 예시 데이터(가짜 이름, 개인정보 없음, Sample 표시) + 예시 항목에 템플릿 본문 적용.
6. 이미지: 방향이 정해진 것만 생성(`shared/image-style.md`, `tools/images/`). 이미지 외부 업로드 금지.
7. `listing/<locale>/listing.md` 초안.

## 바꿀 때마다 확인

- 노션을 바꾸면 MCP로 다시 읽고, 화면 요소는 스크린샷.
- **DB 스키마를 바꾼 뒤에는 메인 버튼을 다시 눌러** 템플릿 본문이 들어가는지 본다. 빠지면 버튼 편집에서 템플릿을 다시 고른다(2026-12-25 Why I Bought 재발).
- 진행 중 채점표(`rubrics/`)의 A·B·D 항목을 스스로 대조해 본다. 점수는 매기지 않는다(채점은 4단계 검증자 몫).

## 멈추는 곳

- 커버·모티프·사진은 사용자가 고른 안만 만든다.
- Notion Site 게시·템플릿 복제 켜기, 예시·기존 페이지 삭제는 `gates.md`대로 확인받는다.

## 다음 단계

`template-test`.
