---
name: search
description: careerfit 공고 탐색. 사람인·잡코리아·비즈니스피플(bzpp.co.kr)에서 채용 공고를 모아 이력 저장소 기준 적합도로 추려 보여주고, 고른 공고를 apply로 넘긴다. 처음 실행하면 이력 저장소·인사이트·지원 이력으로 탐색 조건(키워드·경력 범위·지역·제외어)을 자동으로 제안해 확정받고 CAREER.md에 저장하며, 이후에는 저장된 조건으로 새 공고만 보여주고 고른·버린 공고를 바탕으로 조건 조정을 제안한다. "공고 찾아줘", "지원할 만한 데 있어?", "이번 주 새 공고", "탐색 조건 바꾸자"라고 할 때 쓴다.
---

# 공고 탐색

규칙: `${CLAUDE_PLUGIN_ROOT}/references/job-sources.md` (조건 형식·소스별 특성·수집 예절), `${CLAUDE_PLUGIN_ROOT}/references/schemas.md`. 묻는 방식: `${CLAUDE_PLUGIN_ROOT}/references/asking.md` (AskUserQuestion으로 한 결정에 한 질문, 선택지 2~4개·권장안 먼저, 한 호출 최대 4문항)

판정: `CAREER.md`가 없으면 setup으로 안내하고 멈춘다. frontmatter에 `search.keywords`가 없으면 "처음 실행", 있으면 "다시 탐색".

## 1. 조건 (처음 실행: 자동 제안 → 확정)
1. 근거 읽기. 묻기 전에 아래에서 조건 초안을 만든다
   - 이력 저장소: `임팩트: 핵심` 노트의 `영역`·역할·`tags`·본문 키워드, 가장 최근 노트의 역할
   - 총 경력: `CAREER.md`의 `career_start`부터 오늘까지 연수 (`## 경력 타임라인`의 공백기는 뺀다)
   - `CAREER.md`의 `## 경력 방향` (setup 인터뷰 1층 결과: 목표 직무·산업·지역·고용형태·피할 것)
   - `insights.md`: `서류 전형` 이상으로 간 공고 유형과 강조점 (표본이 적으면 가설로만 반영)
   - 지원 폴더 `공고.md`들의 공고 유형과 상태
2. 초안 표를 보여준다. 항목마다 "왜 이 값인지" 한 줄 근거를 붙인다
   - `keywords` 3~6개: 핵심 영역을 채용 사이트 직무명으로 옮긴 것 (예: 영역 "AX" → "AI 전환", "업무 자동화", "AX 기획") + 최근 역할명. 너무 넓은 단어("기획", "매니저") 하나만 쓰지 않는다
   - `career_years`: [총 경력 − 2, 총 경력 + 3]. 근거가 리더 직급이면 상한을 올린다
   - `locations`: `## 경력 방향`의 희망 근무지. 없으면 마지막 회사 근무지를 제안하고 묻는다
   - `exclude`: 경력직이면 "인턴", "신입"부터. `## 경력 방향`의 피할 것
   - `must`·`prefer`: 고용형태·산업 선호
   - `sources`: 세 곳 모두 (bzpp는 경력 10년 이상·리더 포지션에 강하다고 한 줄 덧붙인다)
3. 확정: 표를 보여준 뒤 AskUserQuestion으로 `확정 (Recommended)` / `수정`을 묻는다(고칠 값은 Other로). 확정하면 `CAREER.md` frontmatter `search`에 쓰고(`updated` = 오늘), 본문 `## 탐색 조건 메모`에 근거를 남긴다. 확인: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/job_search.py urls <CAREER.md>`
4. 이력 저장소가 비어 있으면 조건을 지어내지 않는다. setup의 처음부터 인터뷰를 먼저 권하고, 사용자가 바로 찾고 싶다면 `## 경력 방향` 1층 질문(목표 직무·경력 연수·지역)만 묻고 진행한다

## 2. 수집
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/job_search.py fetch <CAREER.md> --out <search>/<YYYY-MM-DD>.json
```
- `<search>`는 `CAREER.md`의 `paths.search` (기본 `search/`). 이미 본 공고는 `<search>/seen.json`으로 `new: false`가 된다
- bzpp는 헤드리스 Chrome이 필요하다. 없으면 `--sources saramin,jobkorea`로 돌리고 알린다. `errors`에 샌드박스 안내가 나오면 외부 페이지를 샌드박스 없이 여는 위험을 설명하고, 동의할 때만 `CAREERFIT_CHROME_NO_SANDBOX=1`을 붙여 다시 돌린다
- 결과의 `errors`(0건·차단 의심)는 숨기지 않고 보고한다. 같은 요청을 반복하지 않는다

## 3. 1차 추림 (Claude)
- 대상: `new: true`이고 `decision`이 `제외`가 아닌 공고. 다시 탐색이면 지난번 `관심`도 마감 전이면 포함
- 버린다: 이미 지원 폴더가 있는 회사·직무 (`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/status.py scan <applications>`), 마감 지난 것, 요구 경력이 `career_years`와 겹치지 않는 것, `must` 위반
- `kw_in_title: false`이고 제목·태그가 핵심 영역과도 무관하면 버린다 (bzpp는 이런 공고가 많다)
- 남은 것 중 제목·태그로 상위 최대 15건을 고른다

## 4. 적합도 평가 (상세 확인)
- 15건 이하만 상세 페이지를 연다 (`references/job-sources.md`의 상세 URL, 막히면 `${CLAUDE_PLUGIN_ROOT}/references/jd-capture.md`)
- 공고마다 이력 저장소와 대조해 판정한다. brief의 적합도 매트릭스를 간단히 한 것이고, 노트에 없는 경험을 끌어오지 않는다
  - `상`: 담당업무 핵심이 `임팩트: 핵심` 프로젝트와 바로 이어지고 자격요건에 갭이 없거나 1개
  - `중`: 영역은 맞지만 산업·도구·직급 중 하나가 갭
  - `하`: 갭 2개 이상, 또는 연결이 억지스러움 (표에는 남기지 않고 개수만)
- 각 공고에 근거 한 줄(어느 프로젝트가 어느 요건에 맞는지)과 갭 한 줄

## 5. 결과 기록과 보고
`<search>/<YYYY-MM-DD> 탐색.md`:
- frontmatter `탐색일`, `조건`(그때의 `search` 사본), `created`
- 표 `| 적합도 | 회사 | 공고 | 출처 | 경력·지역 | 마감 | 근거 | 갭 |` (상 → 중, 같은 판정은 마감 임박순). 회사명이 가려진 헤드헌팅 공고는 그대로 표기
- `## 수집 요약`: 소스·키워드별 원 건수(`raw_counts`), 추림 단계별로 빠진 수, 오류
- `## 조건 조정 제안` (아래 6)

사용자에게는 `상` 위주로 최대 7건을 보여주고 고르게 한다. 고르면:
- 고른 것: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/job_search.py mark <search>/seen.json <source:id> 관심` → apply 스킬에 공고 URL을 넘긴다 (apply가 지원 폴더를 만들면 `지원`으로 다시 mark)
- 버린 것에 사유를 말하면 `제외`와 사유를 mark한다 (예: "계약직", "산업 무관")

## 6. 조건 조정 제안 (자동)
매 탐색 끝에 근거가 있는 것만 1~3개 제안하고(제안마다 한 질문, `반영` / `그대로`), 승인받으면 `search`를 고치고 `updated`를 갱신한다:
- 결과가 적음(`상`+`중` 3건 미만): 키워드 동의어 추가, 경력 범위 완화, 지역 확대 중 원 건수로 효과가 큰 것
- 결과가 너무 많음(1차 추림 후 40건 초과): 키워드 구체화, `exclude` 추가
- 같은 `제외` 사유가 2번 이상: 그 사유를 `exclude`·`must`로 옮기기
- `관심`·`지원` 공고 제목에 반복되는 직무명이 `keywords`에 없음: 키워드 추가
- 특정 키워드가 두 번 연속 `상` 0건: 그 키워드 빼기
- `insights.md`에 새 패턴(서류 전형 이상이 특정 공고 유형에 몰림)이 생김: 그 유형 키워드 우선

## 7. 정기 실행
사용자가 원하면 같은 탐색을 정기로 돌릴 수 있다고 한 줄 안내한다 (예: `/loop 1d /careerfit:search`, 또는 schedule 스킬). 정기 실행에서는 조건을 바꾸지 않고 새 `상` 공고만 보고하며, 조건 조정은 제안으로만 남긴다.

마지막으로 `CAREER.md`의 `## 저장 후 처리`를 수행한다.
