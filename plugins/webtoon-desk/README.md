# webtoon-desk

교육 목표(그날 가르칠 한국어 표현)를 중심에 두고, 웹툰 한 편을 **그림을 그리기 전 단계까지** 만드는 키트.

| 단계 | 스킬 | 산출물 | 검수 에이전트 |
|---|---|---|---|
| 1 기획 | webtoon-plan | brief.md (교육 목표 카드, 이야기 씨앗 2~3안) | lesson-reviewer |
| 2 스토리 | webtoon-story | story.md (컷별 인과 사슬, 심기·회수 표) | story-reviewer |
| 3 콘티·대사 | webtoon-conti | conti.md (장면, 대사, 한마디 카드) | story-reviewer, lesson-reviewer |
| 4 장면 기획 | webtoon-scene | scenes.md, 시트·컷 프롬프트 | 그림 규칙 체크리스트 |

- 진입점: `webtoon-desk` 스킬. 단계마다 사용자 확인을 받는다.
- **글에서 시작**: `blog-content-pipeline`의 `comic-handoff`가 만든 `comic-brief.md`를 받으면 글의 내용을 교육 목표로 쓰고, 사용자 확인은 콘티에서 한 번 받는다.
- 컷 수는 기본 6컷, 1·4·7·8컷도 가능.
- story-reviewer는 작성 의도를 모르는 첫 독자로 읽고 "왜 갑자기?"를 찾는다.
- 프로젝트 자료: `docs/plan/PLAN.md`(시리즈 바이블), `mascot/README.md`(그림 규칙), `webtoon/epNN-<slug>/`(산출물). `.claude/webtoon-desk.local.md`에 다른 경로를 적으면 그걸 쓴다.
- 이미지 생성은 하지 않는다. 4단계는 프롬프트와 비용 안내로 끝난다.
- 공통 기준: `references/story-rules.md`.
