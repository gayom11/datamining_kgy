# 의사결정 기록 (Decision Log)

각 결정의 근거를 기록한다. 이전 기록을 삭제하거나 덮어쓰지 않고, 변경 시 새 항목을 추가한다.

---

## D-001 — 연구 대상으로 Methylphenidate 선정

- **Date**: 2026-12-18
- **Decision**: 기말 프로젝트 연구 대상을 Methylphenidate (INCB Green List, PM 007, Schedule II)로 확정한다.
- **Alternatives**: Green List의 다른 Schedule II 물질(64종), Yellow List 물질
- **Rationale**: (1) ADHD 치료제로서 **치료 효과**와 **이상반응**에 관한 약물유전체학 연구가 모두 존재할 가능성이 높아 H1(효과 대비 이상반응 근거 부족) 검증이 가능하다. (2) 정신질환(ADHD) 연관성과 개인별 부작용 차이라는 추가 점수 항목(G05)을 모두 다룰 수 있는 드문 대상이다. (3) 공식 허가사항(DailyMed)이 존재하여 RQ9(공식 자료 vs 원저 논문 대조)이 가능하다.
- **Supporting evidence**: `docs/incb_source_audit.md` §3.4, §4.2 — Excel 행 69 및 Green List PDF 7쪽에서 수록 확인
- **Related grading criterion**: G05 (B01, B02)
- **Revision condition**: Phase 2 feasibility에서 Track C(약물유전체학) 근거가 분석 불가능할 정도로 희소한 것으로 확인될 경우 재검토. 단 연구 대상 변경은 **사용자 승인 필요**.
- **Status**: CONFIRMED

---

## D-002 — 교수님 제공 INCB 목록을 연구 대상 선정의 유일한 출발점으로 사용

- **Date**: 2026-12-18
- **Decision**: 연구 대상은 교수님이 제공한 `INCB_PubChem_대조표.xlsx`에서 선정하고, IDS 코드·Schedule·원문 페이지·CID·조회일을 기록한다.
- **Alternatives**: 외부 통제물질 목록 사용, 임의 선정
- **Rationale**: `INCB_수업안내.md` §학생 수행 사항 1의 명시적 요구사항.
- **Supporting evidence**: `INCB_수업안내.md`, `reference/input_manifest.csv`
- **Related grading criterion**: G01, G02
- **Revision condition**: 없음
- **Status**: CONFIRMED

---

## D-003 — 신경계 이상반응 및 약물유전체학 중심 연구 설계

- **Date**: 2026-12-18
- **Decision**: 연구의 초점을 "근거의 양"이 아니라 **"근거의 신뢰성(독립성·일관성·재현성)"**에 둔다.
- **Alternatives**: 표적·경로 중심 기술적 기술(descriptive) 연구, 단순 DB 통합 보고
- **Rationale**: 교수님 예제가 SKILL.md §5에서 "같은 논문을 인용한 DB 두 곳은 독립 근거 두 건이 아니다"를 규칙으로 선언했으나 **실제 분석으로 수행하지 않았다**(`docs/example_audit.md` §4). 이 공백을 실제 분석으로 채우는 것이 예제 복제를 피하면서 G02에 기여하는 길이다.
- **Supporting evidence**: `docs/example_audit.md` §4.2, §6.2
- **Related grading criterion**: G02, G05
- **Revision condition**: Phase 5에서 고유 원저 논문 수가 중복 감사를 수행하기에 너무 적을 경우 분석 범위 축소
- **Status**: CONFIRMED

---

## D-004 — 물질 중심(Track A)과 질환 중심(Track B)의 분리 수집

- **Date**: 2026-12-18
- **Decision**: 두 트랙을 독립적으로 수집한 뒤 식별자로 연결한다. 질환 데이터를 물질 데이터에서 파생시키지 않는다.
- **Alternatives**: 물질에서 출발해 표적 → 질환으로 단방향 확장
- **Rationale**: 단방향 확장은 "물질이 이미 연결된 질환"만 보게 되어 교차 검증이 불가능하다. 독립 수집해야 "양쪽에서 모은 근거가 실제로 어디서 만나는가"(RQ4)를 측정할 수 있고, 매칭 실패 자체가 분석 결과가 된다.
- **Supporting evidence**: 정식 공지 수행내용 1과 2가 **별도 항목**으로 제시됨
- **Related grading criterion**: G01, G02
- **Revision condition**: 없음
- **Status**: CONFIRMED

---

## D-005 — PubChem CID 4158을 입체화학 미지정 유리염기 parent로 취급

- **Date**: 2026-12-18
- **Decision**: Excel의 CID 4158 및 관련 구조 식별자를 `STRUCTURE_VERIFICATION_PENDING`으로 기록하고, 입체화학이 지정되지 않은 유리염기 parent로 취급한다.
- **Alternatives**: Excel 값을 검증 완료로 간주, 임의로 d-threo 이성질체 CID로 교체
- **Rationale**: Excel의 `SMILES (Isomeric)` 값에 입체기술자가 전혀 없고 InChIKey 2블록이 `UHFFFAOYSA`(입체층 공백)이다. 그러나 methylphenidate는 입체중심 2개를 가지며 활성체는 d-threo(dexmethylphenidate)다. 또한 안내문은 "열 제목만으로 입체화학 확정 금지", "`검토 사항` 공란도 검증 완료를 뜻하지 않음"을 명시한다. 추가로 Green List 15쪽에서 임상 유통 형태가 **염산염(CAS 298-59-9)**임을 확인했으므로 유리염기/염 구분도 필요하다.
- **Supporting evidence**: `docs/incb_source_audit.md` §5.1, §4.3; `INCB_수업안내.md` 정리 방법과 한계
- **Related grading criterion**: G02
- **Revision condition**: Phase 2/3에서 PubChem에 직접 조회하여 구조·입체화학·염 형태를 확인하면 상태를 갱신한다.
- **Status**: OPEN (Phase 2/3에서 해소 예정)

---

## D-006 — 근거 독립성과 재현성을 차별화 축으로 설정

- **Date**: 2026-12-18
- **Decision**: Phase 10을 독립된 Phase로 두고, DB 레코드 수 / 고유 PMID 수 / 고유 연구 집단 수를 **세 개의 구분된 지표**로 집계한다.
- **Alternatives**: 중복 제거를 Phase 6 데이터 정제의 하위 작업으로 처리
- **Rationale**: 중복 감사는 데이터 정제가 아니라 **연구 결과**다(H3). 하위 작업으로 묻으면 분석 결과로 보고할 수 없다.
- **Supporting evidence**: `docs/research_questions.md` RQ7, H3
- **Related grading criterion**: G02, G05
- **Revision condition**: 없음
- **Status**: CONFIRMED

---

## D-007 — 기존에 보고된 상호작용의 안전성 근거 검토로 대체 수행

- **Date**: 2026-12-18
- **Decision**: 정식 공지의 "혼합 독성 / 최종 조합" 요구사항에 대해, 새로운 조합 탐색 대신 **기존에 이미 발표된 상호작용의 공식 안전성 근거 평가**를 수행한다.
- **Alternatives**: (a) 공지대로 조합 탐색 수행 — 안전 범위 위반으로 **배제**, (b) 요구사항 자체를 삭제 — 원문 보존 원칙 위반으로 배제
- **Rationale**: `INCB_수업안내.md` 안전 범위가 "독성을 강화할 조합이나 용량의 탐색·실행"을 명시적으로 배제한다. 안전 범위는 평가 점수보다 우선한다.
- **Supporting evidence**: `docs/requirements_analysis.md` Issue 01, `docs/project_scope.md` §3.2
- **Related grading criterion**: R04 (G02)
- **Revision condition**: 교수님이 대안의 인정 여부를 확인해 주면 갱신
- **Status**: **REQUIRES_CLARIFICATION** — 임의로 충족 처리하지 않는다

---

## D-008 — 환자 단위 예측 대신 출판된 연구 근거 평가

- **Date**: 2026-12-18
- **Decision**: 개인별 이상반응 차이(B02)를 환자 단위 예측 모델이 아니라 **출판된 약물유전체학 연구 근거의 일관성·일반화 가능성 평가**로 수행한다.
- **Alternatives**: FAERS와 변이 데이터를 결합한 개인별 위험 모델 구축
- **Rationale**: FAERS와 약물유전체 자료 사이에 환자 단위 연결 식별자가 없다. 없는 연결을 가정하면 결과 전체가 허구가 된다. 또한 보고 빈도는 발생률이 아니다.
- **Supporting evidence**: `docs/project_scope.md` §5, 해석 원칙 4·8
- **Related grading criterion**: G05 (B02)
- **Revision condition**: 없음 (환자 단위 공개 원자료를 합법적으로 확보하지 않는 한)
- **Status**: CONFIRMED

---

## D-009 — Solar Pro4 최종 보고서 작성을 MANDATORY로 기록

- **Date**: 2026-12-18
- **Decision**: Solar Pro4를 권장·선택 모델이 아닌 **필수 요구사항**으로 기록한다. 현재 에이전트(Claude Opus 5)는 최종 보고서 본문을 생성하지 않는다.
- **Alternatives**: 다른 모델로 초안 작성 후 Solar Pro4로 다듬기 — 공지 위반 소지로 배제
- **Rationale**: 정식 공지에 "반드시"로 명시. SKILL.md·수집/분석/검증 코드는 다른 에이전트로 작성 가능하다고 공지가 구분해 허용한다.
- **Supporting evidence**: `docs/requirements_analysis.md` Issue 02
- **Related grading criterion**: G04 (R10)
- **Revision condition**: 없음
- **Status**: CONFIRMED

---

## D-010 — 보고서 분량: 공식 상한 20쪽, 내부 목표 14~16쪽

- **Date**: 2026-12-18
- **Decision**: 20쪽을 공식 상한으로, 14~16쪽을 내부 목표로 구분하여 관리한다.
- **Alternatives**: 20쪽을 목표 분량으로 설정
- **Rationale**: 공지의 "동일 점수인 경우 분량이 적으면 가산점"(B03)과 예제 SKILL §6의 쪽 예산(합계 10쪽)을 함께 고려. 단 14~16쪽을 교수님 지정 분량으로 표현하지 않는다.
- **Supporting evidence**: `docs/requirements_analysis.md` Issue 03
- **Related grading criterion**: G05 (B03), G04 (R08)
- **Revision condition**: 필수 분석 내용이 늘어 14~16쪽에 담기지 않으면 **내용을 삭제하지 않고** 상한 20쪽 내에서 확장
- **Status**: CONFIRMED

---

## D-011 — 교수님 최종 조합 요구사항의 해석 불확실성 유지

- **Date**: 2026-12-18
- **Decision**: R04를 `REQUIRES_CLARIFICATION` 상태로 유지하고, 보고서와 모든 진행 보고에서 이 미확정 상태를 명시한다.
- **Alternatives**: 대안 분석으로 충족 처리, 요구사항 미기재
- **Rationale**: 임의 충족 처리는 요구사항 추적의 신뢰성을 훼손한다. 미확정을 드러내는 것이 숨기는 것보다 평가에 정직하다.
- **Supporting evidence**: `docs/requirements_analysis.md` Issue 01
- **Related grading criterion**: R04
- **Revision condition**: 교수님 확인
- **Status**: OPEN

---

## D-012 — 저장소 루트를 기존 작업 디렉터리로 설정

- **Date**: 2026-12-18
- **Decision**: `git init`을 현재 작업 디렉터리(`...\datamining_kgy`)에서 수행하고, 프롬프트가 제시한 `datamining_mph_pgx/` 하위 폴더를 새로 만들지 않는다. `datamining_mph_pgx`는 `config/project_config.yaml`의 `project.name`으로만 기록한다.
- **Alternatives**: `datamining_kgy/datamining_mph_pgx/`로 중첩 생성 후 자료 이동
- **Rationale**: 프롬프트는 "프로젝트 이름이 **별도로 지정되지 않았다면**" 임시 이름을 쓰라고 했고, 사용자의 디렉터리명 `datamining_kgy`가 사실상 지정된 이름이다. 또한 교수님 제공 원본 5종이 이미 이 디렉터리에 있어, 중첩 생성 시 원본을 이동해야 하는데 이는 "원본 자료를 수정·삭제하지 않는다" 규칙과 충돌한다.
- **Supporting evidence**: 프롬프트 §13, §18 (기존 파일 보존)
- **Related grading criterion**: R12
- **Revision condition**: 사용자가 다른 저장소 경로를 지정하면 변경
- **Status**: CONFIRMED

---

## D-013 — 교수님 제공 원본을 git 추적에서 제외

- **Date**: 2026-12-18
- **Decision**: INCB PDF 2종, Excel, 수업안내 md, 예제 폴더를 `.gitignore`로 제외하되, `reference/input_manifest.csv`(파일명·크기·SHA-256·공식 URL)는 **반드시 추적**한다.
- **Alternatives**: 전부 커밋, 전부 제외
- **Rationale**: 재배포 권한이 확인되지 않았다. 그러나 원본을 재식별할 수 없으면 재현성이 깨진다. 체크섬 매니페스트가 두 요구를 동시에 만족한다.
- **Supporting evidence**: 프롬프트 §13, `INCB_수업안내.md` 용도 제한
- **Related grading criterion**: R12
- **Revision condition**: 재배포 권한이 확인되면 포함 여부 재검토. Phase 15에서 로컬 전용 자료에 의존하지 않는 재현 전략을 확립해야 한다 (미해결 과제).
- **Status**: CONFIRMED (단 Phase 15 재현 전략은 OPEN)

---

## D-014 — 예제 폴더 구조는 EXAMPLE_ONLY, 4개 최상위 폴더는 MANDATORY

- **Date**: 2026-12-18
- **Decision**: `data`/`experiment`/`skill`/`report` 폴더명은 유지하고, 내부 구조는 연구 설계에 맞게 확장한다(raw/processed/integrated 3계층 등).
- **Alternatives**: 예제 구조 그대로 복제
- **Rationale**: 예제 README는 "폴더 이름과 구성은 달라도 된다", SKILL §1-1은 "폴더 이름이 달라도 README 표를 따른다"고 명시. 반면 정식 공지는 4폴더를 요구한다.
- **Supporting evidence**: `docs/requirements_analysis.md` Issue 05
- **Related grading criterion**: R12, G04
- **Revision condition**: 없음
- **Status**: CONFIRMED

---

## D-015 — scikit-learn·beautifulsoup4를 프로젝트 의존성에서 제외

- **Date**: 2026-12-18
- **Decision**: 환경에 설치되어 있으나 `requirements.txt`에 선언하지 않는다.
- **Alternatives**: 설치된 패키지를 모두 선언
- **Rationale**: 계획된 분석 중 ML이나 HTML 스크래핑을 요구하는 것이 없다. 데이터 규모가 뒷받침하지 않는 머신러닝·클러스터링을 강제 수행하지 않는다는 규칙에 따른다. 선언하면 "쓸 예정"이라는 잘못된 신호를 준다.
- **Supporting evidence**: `docs/environment_check.md` §2.1
- **Related grading criterion**: —
- **Revision condition**: 실제로 필요한 분석이 생기면 근거와 함께 추가
- **Status**: CONFIRMED

---

## D-016 — ChEMBL 차단 시 PubChem BioAssay로 역할 대체

- **배경**: ChEMBL(DB03, REQUIRED)의 API가 500/504를 반환. 웹사이트는 정상이므로 서버 측 장애.
- **대안**: (a) 무기한 재시도 (b) REQUIRED 실패로 Phase 3 중단 (c) 동일 역할 DB로 대체
- **결정**: (c). PubChem BioAssay(DB02)가 "큐레이션된 약리 활성 레코드" 역할을 대체한다.
- **이유**: PROJECT_PLAN Phase 2 Fallback이 "REQUIRED DB 실패 시 동일 역할의 대체 DB 탐색"을 명시. 재시도 3회를 소진했고, 장애가 우리 쪽 원인이 아님을 웹사이트 200 응답으로 확인했다.
- **한계**: ChEMBL의 단위 정규화된 활성값(IC50/Ki)은 확보하지 못했다. PubChem assaysummary는 종(organism)을 제공하지 않아 274건 전부 `CONDITION_UNKNOWN`으로 태깅하고 **수치 비교 분석에서 제외**했다. 이 공백은 보고서 한계로 명시한다.
- **기록**: `config/database_registry.csv` DB03 = `BLOCKED` / `NOT_COLLECTED`. 수집한 것처럼 기록하지 않았다.

## D-017 — IUPHAR 401에 대해 인증을 시도하지 않음

- **배경**: IUPHAR/BPS(DB17)가 모든 경로에서 401을 반환. 인증 토큰이 있으면 접근 가능할 가능성.
- **결정**: 인증을 시도하지 않고 `BLOCKED`로 기록한다.
- **이유**: AGENTS.md "사용자 승인 없이 수행하지 않는 작업"에 **"접근 권한 요청 또는 외부 계정 인증"**이 포함된다. OPTIONAL DB 하나를 얻으려고 승인 범위를 넘지 않는다.
- **대체**: UniProt 기능 주석(DB04)이 표적 기능 설명 역할을 부분 대체.

## D-018 — Track B를 질환 앵커에서 독립 수집

- **배경**: Track A(화합물 중심)와 Track B(질환 중심)를 같은 앵커에서 수집하면 교차점이 인위적으로 커진다.
- **결정**: Track B는 **질환 ID(MONDO/EFO)에서 출발**해 유전자를 수집하고, Track A의 유전자 집합을 참조하지 않는다. 교차 측정은 Phase 6에서만 수행한다.
- **이유**: RQ4("두 근거가 실제로 어디서 교차하는가")가 의미를 가지려면 교차가 설계의 산물이 아니어야 한다.
- **결과**: Track A 12개 vs Track B 345개 유전자 중 교차 3개(Jaccard 0.0085). 교차가 작다는 것 자체가 RQ4의 결과다.
- **한계**: Track A의 유전자 집합이 작은 것은 화합물의 큐레이션된 표적 수가 적기 때문이며, 교차율은 이 비대칭의 영향을 받는다. 보고서에 명시한다.

## D-019 — 식별자를 가정하지 않고 조회로 확정

- **배경**: ADHD의 Open Targets ID를 `EFO_0003888`로 가정했으나 0건 반환 (A-019).
- **결정**: 모든 외부 식별자는 **해당 플랫폼의 search API로 실제 확인한 뒤** 상수로 고정한다.
- **이유**: 보너스 B01(20점) 전체가 이 ID 하나에 걸려 있었다. 0건을 "데이터 없음"으로 받아들였다면 근거 없이 "ADHD 연관 데이터가 없다"고 보고할 뻔했다.
- **적용**: ADHD = `MONDO_0007743`, depression = `MONDO_0002009`, nervous system = `MONDO_0005071`로 교체.

## D-020 — 반증 불가능한 지표를 폐기 (H6)

- **배경**: H6 1차 구현에서 "임상안전성=DIRECT, 기전=NOT_DIRECT"로 분류해 100% vs 0%를 산출 (A-026).
- **결정**: 해당 지표를 폐기하고 **"명시된 원저 논문으로 추적 가능한 레코드 비율"**이라는 실측 지표로 교체한다.
- **이유**: 결과가 구조적으로 고정된 지표는 가설을 검증하지 못한다. SUPPORTED가 나왔다는 이유로 수용했다면 동어반복이 결론으로 보고되었을 것이다.
- **결과**: 기전 28.5% vs 임상안전성 0.0%. **가설이 예상한 방향과 반대**지만 실측값 그대로 보고한다.

## D-021 — 자기 기준에 걸린 유리한 결과를 배제 (H5)

- **배경**: ancestry 축이 불일치율을 가장 크게 낮췄으나(0.833→0.583) 해당 변수의 결측률이 86%였다 (A-028).
- **결정**: Phase 1에 사전 선언한 "층화 변수 결측 > 50% → NOT_EVALUABLE" 게이트를 적용해 ancestry 축을 판정에서 제외한다.
- **이유**: 사전 선언한 기준은 결과가 불리할 때만 적용하는 것이 아니다. 유리한 결과에 적용하지 않으면 기준이 아니다.
- **결과**: 남은 study_design 축으로 SUPPORTED. 단 판정 가능 그룹이 6개뿐이므로 **취약한 판정**으로 명시한다.

## D-022 — 비밀정보 검사에서 "제외" 대신 "출처 구분"

- **배경**: 자격증명 검사가 PubMed 초록 본문의 토큰 형태 문자열을 FAIL로 보고 (A-025).
- **대안**: (a) `data/raw/`를 스캔에서 제외 (b) 정규식 완화 (c) 스캔은 유지하되 출처별로 분리 보고
- **결정**: (c).
- **이유**: (a)는 실제 유출이 `data/raw/`에 생겨도 영원히 탐지되지 않게 만든다. (b)는 탐지력을 떨어뜨린다. (c)는 탐지를 유지하면서 오탐을 FAIL로 올리지 않는다.
- **구현**: 프로젝트 작성 파일 매치 → `D12` FAIL 대상. 외부 수신 payload 매치 → `D13` INFO로 가시화.

## D-023 — KEGG는 식별자만 저장

- **배경**: KEGG는 학술 이용은 가능하나 **데이터 재배포가 제한**된다.
- **결정**: 경로 ID와 유전자 매핑만 저장하고 경로 명칭 본문은 `NAME_NOT_STORED_REDISTRIBUTION_LIMIT`로 표시한다.
- **이유**: AGENTS.md "재배포 권한이 확인되지 않은 자료를 공개하지 않는다". 식별자는 사실 정보이며 재현에 필요하다.

## D-024 — Q02 검색식 절단을 숨기지 않음

- **배경**: PubMed Q02가 1,420건 중 500건만 수집됨 (`MAX_RECORDS_PER_QUERY`).
- **결정**: 전체 건수와 수집 건수를 **둘 다** 기록하고 `truncated: true`로 표시한다.
- **이유**: 수집 범위 제한은 DB 전체 다운로드를 막기 위한 의도된 설계지만, 문헌 총량을 논할 때 절단을 숨기면 과소 보고가 된다.
- **기록**: `data/raw/clinical_safety/_pubmed_totals.json`, `docs/feasibility_report.md` §6.

---

## D-16. 요구사항 3번을 개인별 예측이 아니라 근거 중첩 분석으로 수행

**일시**: 2026-12-18 · **Phase**: 16

**결정**: 공식 요구사항 3번(혼합 독성 가능성)을 **분자 근거 중첩 분석**으로
수행한다. 환자 단위 위험 예측 모델은 개발하지 않는다.

**근거**: 교수님 제공 예제의 SKILL.md(37~41행)가 요구사항 3번을 "약물 대사나
신경계 부작용과 연관된 여러 유전자·단백질에 영향을 미치는지"로 정의하고,
같은 파일의 필수 항목 표가 이를 "공통 노드 수, 연결 근거, 반례, 한계"로
보고하도록 규정한다. 예제 산출물
`reference/professor_example/experiment/table_stressor_pairs.csv`도
AOP-Wiki에 **이미 함께 기록된** stressor 쌍의 공유 노드 수를 계산했을 뿐
새 조합을 제안하지 않았다. 즉 요구사항은 근거 중첩 문제다.

**대안 검토**: R04를 개인별 예측으로 읽는 기존 해석을 유지하는 방안.
기각 사유는 아니고, **병행**한다. R04는 프로젝트 자체 확장 목표로 남기고
미충족 상태를 그대로 보존한다. 두 판정을 같은 표에 넣되 서로의 근거로 쓰지 않는다.

**영향**: 대사 효소 축 신규 수집(3종), 통합 레지스트리 신설,
5개 수준 공통 노드 산출. H1~H6 판정은 변경하지 않는다.

---

## D-17. 공통 노드 0을 결과로 보고한다

**일시**: 2026-12-18 · **Phase**: 16

**결정**: 유전자·단백질·경로·assay 표적 네 수준에서 공통 노드가 0인 사실을
표와 그림에 **0으로 명시**한다. 해당 수준을 표에서 빼지 않는다.

**근거**: 0은 결측이 아니라 관측이다. 요구사항이 명시적으로 "반례"를 요구한다.
중첩이 나온 수준만 보고하면 가설에 부합하는 결과만 고르는 것이 된다.

**함께 기록하는 한계**: 대사 축을 문서화된 효소 3종으로 한정 수집했으므로
중첩 0은 **생물학적 독립성의 증명이 아니다.**

---

## D-18. 분자 근거 커버리지 히트맵은 보고서에 넣지 않는다

**일시**: 2026-12-18 · **Phase**: 16

**결정**: `fig_molecular_coverage.png`는 실험 폴더에만 둔다.
`fig_metabolism_neuro_overlap.png`만 보고서에 싣는다.

**근거**: `fig_database_coverage.png`가 이미 출처별 기여를 보여준다.
같은 사실의 두 번째 그림은 20쪽 한도를 소비할 뿐 결과를 더하지 않는다.
그림 수를 늘리기 위한 중복 시각화를 만들지 않는다는 규칙에 따른다.
`report/build_report.py`의 `EXPERIMENT_ONLY`에 등록해 조용히 사라지지 않게 한다.

---

## D-19. UniProt 유전자 검색에서 기본 유전자명 정확 일치만 채택

**일시**: 2026-12-18 · **Phase**: 16

**결정**: 유전자 심볼로 단백질을 조회할 때 **첫 결과를 쓰지 않고**, 기본
유전자명이 요청 심볼과 정확히 일치하는 항목만 채택한다. 기각한 후보는
`rejected_candidates` 열에 남긴다. 일치 항목이 없으면 미해결로 기록한다.

**근거**: `gene_exact:CES1` 질의가 메탈로티오네인-2(P02795)를 **첫 번째로**
반환했다. CES1이 MT2A의 과거 별칭이기 때문이다. 올바른 답
P23141(Liver carboxylesterase 1)은 두 번째였다. 첫 결과를 채택한 탓에
대사 경로 분석 전체가 틀린 단백질 위에 세워질 뻔했다(A-054).

---

## D-20. 45행 표를 두 축의 결합 분포 교차표로 교체

**일시**: 2026-12-19 · **Phase**: 17

**결정**: 보고서에는 `table_variant_replication_summary.csv`(5행)를 싣고,
45행 전체 표는 `experiment/tables/table_variant_replication.csv`에 보존한다.

**근거**: 45행을 본문에 나열하면 약 1쪽을 소비하는데, 그 표에서 본문이 쓰는
정보는 두 분류축의 분포뿐이다. 교차표는 **선별이 아니라 결합 분포 전체**이므로
어떤 분류군도, 어떤 음성 결과도 빠지지 않는다. 합계가 원표와 일치하는지
`tests/test_report_integrity.py`가 검사한다.

**대안 기각**: 대표 사례만 발췌하는 방식은 선정 기준이 필요하고 긍정적 결과만
남을 위험이 있어 택하지 않았다.

---

## D-21. 보류된 그림은 번호 대신 파일 경로로 참조

**일시**: 2026-12-19 · **Phase**: 17

**결정**: 보고서에 싣지 않는 그림을 본문에서 가리킬 때 그림 번호를 쓰지 않고
`experiment/figures/<이름>.png` 경로를 쓴다.

**근거**: 번호를 붙이면 문서에 없는 "Figure 12"가 생겨 독자가 따라갈 수 없다
(A-057). 경로는 저장소에 실재하므로 따라갈 수 있고, 그림을 뺐다는 사실도
숨기지 않는다.

---

## D-22. LibreOffice 쪽수 검증은 미수행으로 기록

**일시**: 2026-12-19 · **Phase**: 17

**결정**: Word 기준 쪽수만 검증하고, LibreOffice 렌더링은 **미수행**으로 남긴다.

**근거**: 이 환경에 LibreOffice가 설치되어 있지 않다. 사용자 승인 없이 외부
프로그램을 설치하지 않는다는 규칙에 따라 설치하지 않았다. 검증하지 못한 항목을
PASS로 기록하지 않는다.

**완화**: 본문을 8,558단어에서 7,114단어로 줄이고 Word 19쪽(상한 20쪽)을
확보했다. 다만 목표였던 17~18쪽에는 이르지 못했다. 쪽수를 더 줄이려면 그림이나
근거를 빼야 하는데, 두 후보 그림(이상반응 topic 분포, 상호작용 class별 근거
위치)은 주제가 다르고 후자는 근거 0건 반례를 담고 있어 삭제하지 않았다.

---

## D-23. 분석 단위를 지표 문자열 자체에 싣는다

**일시**: 2026-12-19 · **Phase**: 17

**결정**: 가설 지표 문자열에 단위를 함께 적는다. H1은
`N_ae/N_eff = 5/34 unique publications = 0.147 (clinical annotations 4 vs 43)`.

**근거**: 9·10절이 H1의 숫자를 `table_hypothesis_verdicts.csv`의 `metric_value`
에서 읽는데 그 문자열이 `5/34`만 주고 단위를 말하지 않았다. 단위 없는 숫자쌍을
받은 생성 모델이 두 절에서 서로 다른 단위(annotations, records)를 붙였고 둘 다
틀렸다. 단위를 프롬프트 지침에만 적어 두면 지침을 읽지 않은 경로가 생긴다.
**데이터가 스스로 단위를 말하면 어느 소비자도 추측하지 않는다** (A-061).

**부수 결정**: 같은 두 목적의 annotation 수(4, 43)도 Phase 10 요약 JSON으로
내보낸다. 세 단위(논문·annotation·레코드)가 모두 다른 값을 가지므로, 하나만
내보내면 나머지를 그 값으로 오해할 여지가 남는다.

---

## D-24. 최종 보고서 생성 경로를 학교 AIMy 게이트웨이로 바꾼다

**일시**: 2026-12-19 · **Phase**: 17

**결정**: 보고서 본문 생성 모델은 **Solar Pro4를 유지**하되, 호출 경로를
Upstage 콘솔(`upstage/solar-pro4`)에서 학교 AIMy 게이트웨이
(`mindlogic/solar-pro4`, baseURL은 AIMy Gateway)로 바꾼다.

**근거**: Upstage 키가 결제 상태 문제로 403을 반환하여 재생성이 불가능했다
(A-062, A-064). 과제 안내에 첨부된 OpenCode 설정 예시에서 AIMy 게이트웨이가
`solar-pro4`를 제공하는 것을 확인했고, 직접 호출로 HTTP 200과 응답 모델명
`solar-pro4-260806`을 검증한 뒤에 전환했다. **모델이 아니라 경로만 바뀌므로
"최종 보고서는 Solar Pro4가 작성한다"는 규칙은 그대로 지켜진다.**

**대안 검토**: 과제 안내는 Solar Mini 4.5 사용도 허용했다. 공급자 등록은
마쳤으나(`upstage/solar-mini-4-5` 확인) 채택하지 않았다. AIMy 목록에 없어 학교
크레딧으로 쓸 수 없고, 1~7·11절이 모두 Solar Pro4로 작성되어 있어 한 보고서
안에서 모델을 섞지 않는 편이 낫다고 판단했다. Upstage 결제가 복구되면 전환할
수 있도록 설정은 남겨 두었다.

**자격증명**: AIMy 키를 새로 설정 파일에 쓰지 않았다. 기존 `mindlogic` 공급자가
같은 게이트웨이를 가리키며 사용자 본인 키를 이미 보유하고 있어, 모델 선언만
추가했다. 새로 병합한 네 공급자(`upstage`, `factchat-openai`, `factchat-claude`,
`factchat`)에는 `apiKey` 필드를 넣지 않았고, 키 연결은 사용자가 OpenCode에서
직접 수행한다.
