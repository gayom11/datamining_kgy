# 교수님 예제 프로젝트 감사 (Phase 0)

검토일: 2026-12-18
검토 대상: `reference/professor_example/` (원본 `final_project_example/final_project_example/`의 복사본, 파일 16개)
원본 수정 여부: **없음**

> **중요:** 예제의 Python 코드는 **실행하지 않았다.** 아래 분석은 소스 코드 정적 읽기와 동봉된 산출물(CSV/PNG/PDF) 대조에 근거한다. 실행 검증을 완료했다고 주장하지 않는다.

---

## 1. ZIP 상태

`final_project_example.zip`은 작업 디렉터리에 **존재하지 않는다.** 이미 압축이 해제된 폴더만 제공되었다. 따라서 압축 해제 단계와 경로 순회·심볼릭 링크 검증은 NOT_APPLICABLE이며, 수행했다고 기록하지 않는다.

### 1.1. 실제 파일 목록 (16개) — 프롬프트의 우선 검토 목록과 대조

| 예상 파일 | 실제 존재 | 비고 |
|---|---|---|
| `README.md` | O | 3,262 B |
| `requirements.txt` | O | 38 B (matplotlib, beautifulsoup4, python-docx) |
| `skill/evidence-report/SKILL.md` | O | 5,265 B |
| `data/collect_aopwiki.py` | O | 4,344 B |
| `data/aop10_kers.csv` | O | 5행 |
| `data/aop10_stressors.csv` | O | 7행 |
| `data/aop_events.csv` | O | 29행 |
| `data/aops.csv` | O | 3행 |
| `experiment/build_network.py` | O | 6,892 B |
| `experiment/attempt_log.md` | O | 1,271 B |
| `experiment/fig1_aop_network.png` | O | 155,667 B |
| `experiment/table_node_degree.csv` | O | 28행 |
| `experiment/table_stressor_pairs.csv` | O | 21행 |
| `report/build_report.py` | O | 9,081 B |
| `report/report.docx` | O | 183,587 B |
| `report/report.pdf` | O | 399,788 B, **2쪽** |

누락 파일 없음. 이름 불일치 없음. 단, 예제 `collect_aopwiki.py` 독스트링은 "CSV 5개"를 만든다고 적었으나 `data/`의 실제 CSV는 **4개**다 — 문서와 산출물의 경미한 불일치 사례로 기록한다(우리 프로젝트의 문서·산출물 일관성 점검 필요성의 근거).

---

## 2. 예제 구조 분석

| 항목 | 예제의 방식 |
|---|---|
| 저장소 구성 | `data/`, `experiment/`, `skill/`, `report/` 4개 + `README.md`, `requirements.txt` |
| DB 추출 방식 | `urllib.request` + `BeautifulSoup`로 AOP-Wiki HTML 스크래핑. `User-Agent` 지정, `timeout=60`. 수집 대상을 AOP 10/57/646으로 **명시적 제한** |
| 출처·조회일 기록 | **모든 CSV의 모든 행**에 `source_url`, `retrieved` 열. `TODAY = datetime.date.today().isoformat()` |
| 데이터 정리 | 수집 스크립트가 CSV로 저장 → 이후 분석은 CSV만 읽음. raw/processed 분리는 없음(단일 계층) |
| 분석 코드 구성 | `experiment/build_network.py` 단일 스크립트가 표 2개 + 그림 1개 생성 |
| 실험 기록 | `experiment/attempt_log.md`, 6열 표(시도/결과/배운 점/개선/상태), 완료·예정 구분 |
| 시각화 | Matplotlib + networkx, 그림 1개 (`fig1_aop_network.png`) |
| SKILL.md의 역할 | 보고서 작성 에이전트가 **가장 먼저 읽는** 지침. 근거 점검 게이트, 필수 항목, 판단 규칙, 분량 규칙 |
| 보고서 생성 | `report/build_report.py` → `report.docx` (python-docx), `report.pdf`는 변환본 |
| 재현성 확인 기준 | 채점자가 GitHub 링크를 코딩 에이전트에 전달 → "README와 SKILL.md를 읽고 보고서 작성" 요청 → 후보 조합·근거 방향·핵심 결론·필수 내용·분량 비교 |

### 2.1. 폴더 이름은 규칙인가, 예시인가

README 원문: *"이 폴더는 제출물이 어떤 모습인지 보여 주는 **최소 예시**다. **폴더 이름과 구성은 달라도 된다.**"* 또한 SKILL.md §1-1: *"폴더 이름이 달라도 README 표를 따른다."*

→ **세부 구조는 EXAMPLE_ONLY**(복제 의무 없음). 다만 정식 공지는 `data/`, `experiment/`, `skill/`, `report/` **4개 폴더 자체는 MANDATORY**로 요구한다. 우리 프로젝트는 4개 최상위 폴더명을 유지하되 내부 구조는 연구 설계에 맞게 확장한다.

---

## 3. 예제 SKILL.md 규칙 매핑

파일: `reference/professor_example/skill/evidence-report/SKILL.md` (5,265 B, YAML frontmatter `name: evidence-report` 포함)

| 규칙 | Section | 원문 요지 |
|---|---|---|
| 저장소 탐색 규칙 | §1-1 | README 구성표에서 자료 위치 파악. README 없으면 CSV/Excel=추출자료, 스크립트/그림=분석, 문서=보고서 |
| 분석 스크립트 재실행 확인 | §1-2 | 실행해 그림·표 재생성 확인. 실패 시 오류 기록 후 기존 산출물 사용하되 한계에 명시 |
| 행 단위 출처 기록 | §2-1 | 모든 행에 DB명·레코드 ID·출처 URL·조회일. 없으면 **행 목록을 돌려주고 근거로 쓰지 않음** |
| 종·조직·단위·조건 | §2-2 | 없으면 "조건 미상" 표시 후 **결론에서 제외** |
| 수치 추적성 | §2-3 | 모든 수치·그림·표가 분석 파일에서 나와야 함 |
| 사용 불가 자료 처리 | §2-4 | "Do not cite" 자료는 근거 불가, **구조 설명에만** 사용 |
| 보고서 필수 6항목 | §3 표 | 아래 3.1절 |
| 추가 분석 | §3 | 정신질환 연관성·개인별 부작용 차이는 **수행했을 때만** 기재. 안 했으면 안 했다고 명시 |
| 용어 통일 | §4 | 한 개념에 한 이름 |
| 기본 판단 규칙 | §5 | 공통 노드에 많이 연결될수록 상호작용 높다고 봄. 공통 노드 수 + 출처 DB 병기 |
| 동점 처리 | §5 | 점수 같거나 노드가 한 DB에서만 나오면 **순위 만들지 않고 "구분할 수 없다"** |
| 상가·상승·길항 | §5 | 혼합 관측치나 증감 방향 정보가 **있을 때만** 분류. 없으면 분류하지 않고 이유 기재 |
| 근거 중복 | §5 | **"같은 논문을 인용한 DB 두 곳은 독립 근거 두 건이 아니다"** |
| 반례·결측 | §5 | 지지 근거와 **나란히** 기재 |
| 관찰 vs 추론 | §5 | 실선=DB 기록 관계, 점선=분석자 제안. 화살표는 방향성 관계에만 |
| Matplotlib | §3-6, §6 | 그림은 matplotlib으로 생성 |
| 분량·문체 | §6 | 20쪽 이하. 표·그림 우선, 본문은 해석 1~2문장. **문단 3문장 이하**. 쪽 예산: DB정보 1·연결방법 2·결과 4·시도개선 1·한계 1·참고문헌 1 |
| 출력 | §7 | 보고서 + 생성 스크립트를 report 폴더에. 마지막 답변에 완료 점검표 |
| 재현·개선 | §8 | 재작성해도 후보 조합·근거 방향·핵심 결론·필수 내용 유지. **문체 문제는 보고서가 아니라 SKILL.md를 고쳐 재생성** |

### 3.1. 보고서 필수 6항목 (§3 원문)

| # | 내용 | 형식 |
|---|---|---|
| 1 | 사용한 DB에서 추출한 정보 | 표 1개: DB, 답하려는 질문, 추출 레코드 수, 파일 |
| 2 | 서로 다른 데이터를 연결한 방법 | 연결 지도 그림 + 식별자·종·조건 설명 |
| 3 | 최종 조합과 상호작용이 높다고 본 이유 | 공통 노드 수, 연결 근거, 반례, 한계 |
| 4 | DB 밖 논문·공신력 기관 자료 | 저자·연도·URL 필수. 블로그·출처 불명 자료 금지 |
| 5 | 시도·실수·배운 점·개선 결과 | 표 1개. 완료와 예정 구분 |
| 6 | 영문, 20쪽 이하 | 그림은 matplotlib |

§3의 프로젝트 요구↔보고서 위치 매핑도 원문에 존재: 화학물질 기준 DB 정보(assay/유전자/단백질/pathway) → 필수 1 · 신경독성·정신질환 기준 유전자/단백질/pathway → 필수 1,2 · 혼합 독성 가능성 → **필수 3** · 시각화와 연관 분석 → 그림과 표 · 문헌 추가 수집 → 필수 4.

---

## 4. 예제의 실제 한계 — 사실 검증

README·`attempt_log.md`·CSV 실측값을 대조한 결과:

| 주장 | 검증 방법 | 결과 |
|---|---|---|
| AOP-Wiki 단일 DB 사용 | `collect_aopwiki.py`의 `BASE = "https://aopwiki.org"` 1개뿐, CSV 전 행 `source_url`이 aopwiki.org | **사실 확인** |
| 공통 노드 분석 동점 | `table_stressor_pairs.csv` 실측: 21행 전부 `shared_nodes = 6` | **사실 확인** (21쌍 = 7종의 모든 쌍 C(7,2)=21와 일치) |
| 혼합 관측치 부족 | README·SKILL §5 기재, 데이터에 혼합 노출 열 없음 | **사실 확인** |
| 상가·상승·길항 미수행 | 산출물에 분류 결과 없음 | **사실 확인** |
| 최종 조합 확정 실패 (필수 3번 미충족) | README "동점이라 제시하지 못했고" | **사실 확인** |
| 외부 문헌 미수집 (필수 4번 미충족) | README "추가하지 않았다" | **사실 확인** |
| 정신질환 연관성 분석 미수행 | README 명시 | **사실 확인** |
| 개인별 부작용 차이 분석 미수행 | README 명시 | **사실 확인** |
| "Do not cite" 자료 근거 제외 | `aops.csv` AOP 646 `author_status` = "Under development: Not open for comment. Do not cite" | **사실 확인** |

### 4.1. 예제 CSV 실측 행 수와 열 이름

| 파일 | 데이터 행 | 열 |
|---|---:|---|
| `data/aops.csv` | 3 | aop_id, title, author_status, oecd_status, source_url, retrieved |
| `data/aop_events.csv` | 29 | aop_id, event_id, event_type, title, source_url, retrieved |
| `data/aop10_kers.csv` | 5 | aop_id, ker_id, upstream_event_id, upstream_title, downstream_event_id, downstream_title, adjacency, evidence, quantitative_understanding, source_url, retrieved |
| `data/aop10_stressors.csv` | 7 | aop_id, stressor, source_url, retrieved |
| `experiment/table_node_degree.csv` | 28 | event_id, event_type, title, aop_ids, n_aops, n_stressors_reaching |
| `experiment/table_stressor_pairs.csv` | 21 | stressor_a, stressor_b, shared_nodes |

스트레서 7종: Dieldrin, Endosulfan, Fipronil, Heptachlor, Lindane, Picrotoxin, RDX.

### 4.2. `attempt_log.md` 실제 내용 (3건)

1. AOP 10의 사건 6개 공유 여부 확인 → 6개 모두 AOP 10에만 수록 → KE 80(AOP 57·646)을 별도 network 예로 추가 — **완료**
2. 대표 스트레서 7종 21쌍 공통 노드 수 계산 → 21쌍 전부 6개 동점 → "물질마다 다른 DB 노드 추가" — **예정(이 예시에서는 하지 않음)**
3. AOP 646의 스트레서 16종 포함 검토 → "Do not cite" 상태 → `aops.csv`에 상태 열 추가, 구조 예시로만 사용 — **완료**

→ 예제는 **예정/완료를 정직하게 구분**하고 있으며, 실패와 미수행을 숨기지 않는다. 우리 프로젝트의 `experiment/attempt_log.md`도 동일 원칙을 따른다.

### 4.3. 코드 구조 (정적 검토)

- `collect_aopwiki.py`: 수집 범위를 `AOPS = [10, 57, 646]`, `KER_AOPS = [10]` 상수로 선언 → **DB 전체 다운로드 금지 요구사항을 구조적으로 구현**한 방식. 네트워크 호출에 `timeout=60`과 `User-Agent` 지정.
- `build_network.py`: CSV만 읽고 표 2개 + 그림 1개 생성. 네트워크 호출 없음 → 분석의 오프라인 재현 가능.
- `build_report.py`: python-docx로 DOCX 조립.

→ **수집과 분석을 분리하고, 분석을 오프라인에서 재현 가능하게 만드는 설계**를 우리 프로젝트에 그대로 채택한다.

---

## 5. 예제의 성격과 우리 프로젝트의 차별화

예제는 **제출 구조와 근거 관리 방법을 보여 주는 최소 예시**이며, 과학적 결론을 제시하지 않는다(README: "보고서 문장은 구조를 보여 주기 위한 것이며 과학적 결론이 아니다"). 본문 2쪽짜리 보고서도 그 성격을 반영한다.

### 5.1. 재활용할 요소

- `data`/`experiment`/`skill`/`report` 4폴더 구성
- 행 단위 `source_url` + `retrieved` 기록
- 수집 범위를 코드 상수로 명시적 제한
- 수집과 분석의 분리 (분석은 오프라인 재현)
- Matplotlib 시각화
- `attempt_log.md`의 완료/예정 구분
- SKILL.md 기반 보고서 생성 및 근거 점검 게이트
- 핵심 결론 재현성 검증

### 5.2. 독립적으로 구현할 요소 (예제에 없음)

- **다중 DB** 연결 (예제는 단일 DB) — 식별자 기반 교차 연결
- 물질 중심(Track A) / 질환 중심(Track B) **분리 수집 후 통합**
- 약물유전체학 근거 정형화 (Track C)
- raw / processed / integrated **3계층 데이터 분리**
- **동일 원저 논문·연구 집단 기반 중복 근거 감사** (예제는 규칙만 선언, 분석 미수행)
- 독립 연구 간 결과 일치도 및 재현성 분석
- 정신질환 연관성 분석 (예제 미수행)
- 개인별 이상반응 차이 분석 (예제 미수행)
- 기존 임상 안전성 근거와 공식 허가사항 비교
- 반례·민감도 분석

### 5.3. 하지 않을 것

- 예제의 물질 쌍(Dieldrin 등 살충제 7종) 분석을 확장하지 않는다.
- 새로운 유해 물질 조합을 탐색하지 않는다.
- 예제를 복제하고 대상 물질만 바꾸지 않는다.
- 단순 DB 수·노드 수 증가를 독창성으로 주장하지 않는다.

---

## 6. 예제 감사에서 도출한 우리 프로젝트의 설계 제약

1. 예제는 **필수 3번(최종 조합)과 4번(외부 문헌)을 채우지 못했고**, README가 "실제 프로젝트에서는 두 항목을 채워야 한다"고 명시한다 → 우리 프로젝트는 이 두 항목을 반드시 다룬다. 단 필수 3번은 안전 범위 때문에 "새 조합 탐색"이 아니라 **기존 보고된 상호작용의 안전성 근거 평가**로 수행하며, 그 인정 여부는 REQUIRES_CLARIFICATION이다 (`docs/requirements_analysis.md` Issue 01).
2. SKILL.md §5의 "같은 논문을 인용한 DB 두 곳은 독립 근거 두 건이 아니다"는 **예제가 규칙으로만 선언하고 분석하지 않은** 항목이다 → 우리 프로젝트의 Phase 10 중복 근거 감사가 바로 이 지점을 실제 분석으로 구현한다.
3. 예제는 동점으로 순위를 만들지 못했다 → 우리도 **데이터가 구분을 지지하지 않으면 순위를 만들지 않는다**는 규칙을 그대로 승계한다.
