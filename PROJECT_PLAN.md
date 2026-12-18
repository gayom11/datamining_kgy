# PROJECT_PLAN.md — Phase 로드맵

연구 제목: Multi-Database Integration of Neurological Adverse Reactions, Drug Interaction Evidence, and Pharmacogenomic Safety of Methylphenidate
작성일: 2026-12-18

**현재 상태: Phase 0~15 실행 완료. 제출 전 통합 감사 완료 (2026-12-18).**

- Phase 14: 본문 전량 Solar Pro4(`upstage/solar-pro4`) 생성, **19쪽**(본문 11pt),
  그림 9 / 표 11, 본문 인용 15건. 보고서 검증 **28/28 PASS**.
- Phase 15: 파이프라인 재현 **29/29 값 일치**, 제출 점검 **12/12 PASS**,
  회귀 테스트 **28 passed**, 분석 검증 22건 중 **21 PASS / 1 INFO / 0 FAIL**.
- GitHub: 사용자 승인 후 `github.com/gayom11/datamining_kgy`에 push 완료.
- 제출 전 감사에서 수집 단위·모집단·방향 오류 **9건을 수정**했고
  **가설 판정은 하나도 바뀌지 않았다** (`experiment/attempt_log.md` A-041).
  H2는 선언된 모집단으로 재산출하여 근거 기반이 45쌍에서 **5쌍으로 축소**되었다.

공통 규칙은 `AGENTS.md`, 안전 범위는 `docs/project_scope.md`, 요구사항 추적은 `docs/requirements_traceability.csv`를 따른다.

---

## Phase 0 — Project Initialization and Requirements Analysis

- **Objective**: 교수님 정식 공지·100점 배점·INCB 자료·예제를 분석하고, 저장소·공통 규칙·요구사항 추적 체계를 구축한다.
- **Prerequisites**: 없음
- **Inputs**: 정식 공지, `INCB_수업안내.md`, `INCB_PubChem_대조표.xlsx`, `INCB_Green_List_36th_EN.pdf`, `INCB_Yellow_List_65th_EN.pdf`, 예제 폴더
- **Tasks**: 제공 자료 검증 및 체크섬 기록 / Excel·PDF 대조 / 예제 감사 / 요구사항 매핑 / 저장소 초기화 / AGENTS.md·PROJECT_PLAN.md 작성
- **Expected artifacts**: 필수 23개 파일 (`docs/phase0_validation.md` §1 목록)
- **Verification commands**: `python scripts/phase0_build_reference.py`; `python -c "import yaml; yaml.safe_load(open('config/project_config.yaml',encoding='utf-8'))"`; `git status`
- **PASS criteria**: 연구 대상의 목록 포함 확인 / 필수 요구사항 매핑 / 초기 산출물 검증 완료
- **Blockers**: Solar Pro4 접근성 미확인; R04 요구사항 해석 미확정; `final_project_example.zip` 부재
- **Fallback**: 해당 없음
- **Related grading criteria**: 전체 (기반 구축)
- **Completion status**: **CONDITIONAL PASS** (2026-12-18)

---

## Phase 1 — Research Protocol and Data Schema Design

- **Objective**: 연구 질문·가설·포함/제외 기준·용어 정의·데이터 사전·분석 기준을 확정한다.
- **Prerequisites**: Phase 0 PASS
- **Inputs**: `docs/research_questions.md`(초안), `docs/project_scope.md`, DailyMed 라벨 구조(사전 조사)
- **Tasks**: 질환·이상반응 용어 목록 확정 / 문헌 검색식 사전 정의 / 근거 등급 기준 정의 / 데이터 사전(컬럼 정의, 허용값) 작성 / 분석 단위 확정 / dexmethylphenidate 포함 여부 결정 / 가설별 판정 지표 수치화
- **Expected artifacts**: `docs/data_dictionary.md`, `docs/inclusion_exclusion_criteria.md`, `docs/search_strategy.md`, `docs/research_questions.md`(확정판)
- **Verification commands**: 스키마 정의와 Phase 3~5 수집 스크립트의 컬럼 일치 검사
- **PASS criteria**: 모든 연구 질문에 데이터와 분석 방법이 연결되고 비교 기준이 정의됨
- **Blockers**: 없음 (외부 의존 없음)
- **Fallback**: 용어 확정이 어려우면 상위 범주로 축소하고 근거를 기록
- **Related grading criteria**: G01, G02
- **Completion status**: **PASS** (2026-12-18) — 데이터 사전·포함제외 기준·검색식·가설 임계값 확정

---

## Phase 2 — Database Feasibility and Pilot Collection

- **Objective**: 실제 DB 접근 및 데이터 수집 가능성을 검증한다.
- **Prerequisites**: Phase 1 PASS
- **Inputs**: `config/database_registry.csv` (19개 DB, 18개 `NOT_TESTED`)
- **Tasks**: DB별 실제 API 호출 / 응답 구조 기록 / Methylphenidate 관련 실제 레코드 수 확인 / 기대 식별자 존재 확인 / rate limit·인증·라이선스 확인 / PubChem CID 4158 구조 독립 검증(D-005 해소) / 파일럿 데이터를 `data/pilot/`에 저장
- **Expected artifacts**: `data/pilot/*`, `docs/feasibility_report.md`, 갱신된 `config/database_registry.csv`
- **Verification commands**: 응답 상태 코드 + 레코드 수 로그 대조; `data/pilot/` 파일 수정 시각 확인
- **PASS criteria**: 실제 응답·확보 가능 레코드·식별자 연결 가능성 확인, 부족한 데이터에 대한 대안 수립
- **Blockers**: 특정 DB 접근 실패 → `BLOCKED`/`SKIPPED` 기록 후 진행
- **Fallback**: REQUIRED DB 실패 시 동일 역할의 대체 DB 탐색. 재시도 최대 3회, 지수 백오프.
- **Related grading criteria**: G01, G02
- **Completion status**: **CONDITIONAL PASS** (2026-12-18) — 19 DB 중 16 접근 성공, 3 BLOCKED(ChEMBL/CTD/IUPHAR)

---

## Phase 3 — Chemical-Centered Data Collection (Track A)

- **Objective**: Methylphenidate의 화학 식별정보·Assay·Gene·Protein·Pathway 자료를 수집한다.
- **Prerequisites**: Phase 2에서 Track A DB가 `OK` 또는 `PARTIAL`
- **Inputs**: 검증된 화합물 식별자, Phase 1 데이터 사전
- **Tasks**: PubChem/ChEMBL/UniProt/NCBI Gene/Reactome/KEGG/IUPHAR 수집 / 종·실험 조건 태깅 / 행별 출처 기록
- **Expected artifacts**: `data/raw/chemical/*`, `data/processed/compound_info.csv`, `pharmacology.csv`, `assay_evidence.csv`, `gene_annotations.csv`, `protein_annotations.csv`, `pathway_annotations.csv`
- **Verification commands**: 행별 `source_url`+`retrieved` 존재 검사; 식별자 형식 검증
- **PASS criteria**: 식별자·실험 조건 검증, 실제 추출 데이터 저장, 출처 확인
- **Blockers**: Phase 2 결과에 종속
- **Fallback**: 확보량이 적으면 분석 범위를 축소하고 사유 기록. 빈 데이터셋을 완성된 데이터로 보고하지 않음.
- **Related grading criteria**: G01, G02 (R01)
- **Completion status**: **PASS** (2026-12-18) — 6 DB, 351행. CID 4158 독립 검증 완료

---

## Phase 4 — Disease-Centered Data Collection (Track B)

- **Objective**: 신경독성·신경 질환·신경계 이상반응·정신질환 관련 근거를 **Track A와 독립적으로** 수집한다.
- **Prerequisites**: Phase 1 용어 확정, Phase 2에서 Track B DB 접근 확인
- **Inputs**: 확정된 질환·이상반응 용어 목록
- **Tasks**: Open Targets/CTD/NCBI Gene/UniProt/Reactome/STRING/DailyMed 수집 / 질환 식별자 표준화 / 근거 유형(genetic/literature/animal 등) 기록 / curated와 inferred 구분
- **Expected artifacts**: `data/raw/disease/*`, `data/processed/disease_evidence.csv`
- **Verification commands**: 질환 식별자 유효성 검사; 근거 유형 분포 집계
- **PASS criteria**: 질환 중심 데이터를 독립 확보하고 식별자 및 근거 유형 기록
- **Blockers**: Phase 1 용어 확정 필요
- **Fallback**: 질환 범위를 상위 범주로 축소
- **Related grading criteria**: G01, G02 (R02)
- **Completion status**: **PASS** (2026-12-18) — 질환 앵커 9개에서 1,460행 + PPI 260엣지

---

## Phase 5 — Pharmacogenomics, Clinical Safety, and Literature Collection (Track C)

- **Objective**: 약물유전체학·이상사례·공식 허가사항·가이드라인·선행문헌을 수집한다.
- **Prerequisites**: Phase 2에서 ClinPGx·PubMed·DailyMed 접근 확인
- **Inputs**: Phase 1 검색식 및 근거 등급 기준
- **Tasks**: ClinPGx 변이-표현형 근거 수집 / PubMed 원저 메타데이터 수집 / 연구 목적별(효과/PK/이상반응) 분류 / DailyMed 라벨 섹션 추출 / 가이드라인 수집 / 가능 시 FAERS 집계 / PMID·DOI 검증
- **Expected artifacts**: `data/raw/pharmacogenomics/*`, `data/raw/clinical_safety/*`, `data/processed/pgx_evidence.csv`, `study_metadata.csv`, `clinical_safety_evidence.csv`, `literature_screening.csv`
- **Verification commands**: PMID/DOI 실재 확인; 원저/리뷰 구분 집계
- **PASS criteria**: 실제 문헌 근거의 추적 가능성 확보, 효과·PK·이상반응 연구 구분
- **Blockers**: ClinPGx 재배포 조건 / 전문 접근 제한
- **Fallback**: 전문 미확보 연구는 "수치 미확인"으로 태깅하고 수치 기반 분석에서만 배제. **FAERS와 PGx를 환자 단위로 연결하지 않는다.**
- **Related grading criteria**: G01, G05 (R05)
- **Completion status**: **PASS** (2026-12-18) — ClinPGx 247 + PubMed 1,537 + DailyMed 66 + FAERS 58

---

## Phase 6 — Data Cleaning and Cross-Database Integration

- **Objective**: 화합물·유전자·단백질·질환·경로·문헌 식별자를 표준화하고 연결한다.
- **Prerequisites**: Phase 3, 4, 5 중 최소 Track A와 B 완료
- **Inputs**: `data/raw/**`, `data/processed/*`
- **Tasks**: 화합물 식별자 검증 / Gene ID 표준화 / UniProt 매핑 / Pathway ID 연결 / 질환 식별자 표준화 / PMID·DOI 검증 / 결측치 처리 / 중복 근거 구분 / 종·조건 구분 / 미확정 관계 분리 / 통합 전후 레코드 수 기록
- **Expected artifacts**: `data/integrated/entity_mapping.csv`, `evidence_master.csv`, `unmatched_records.csv`, `data_quality_audit.csv`
- **Verification commands**: 통합 전후 레코드 수 대조; 매핑 행별 출처 확인; `pytest tests/`
- **PASS criteria**: 연결 근거 검증, 미확정 데이터 분리, 통합 전후 레코드 수 추적, 통합 코드 실제 실행 성공
- **Blockers**: 식별자 중첩이 전혀 없을 경우 → 그 사실 자체가 결과(RQ4)
- **Fallback**: 매칭률이 낮으면 낮은 매칭률을 결과로 보고. 임의 병합하지 않음.
- **Related grading criteria**: **G02** (R01, R02)
- **Completion status**: **PASS** (2026-12-18) — evidence_master 3,886행, 매핑 421행, 미매칭 351행 보존

---

## Phase 7 — Exploratory Data Analysis and Visualization

- **Objective**: 데이터 확보량·결측·연구 유형·연구 집단·출판 동향을 분석한다.
- **Prerequisites**: Phase 6 PASS
- **Inputs**: `data/integrated/*`
- **Tasks**: DB별 레코드 수 / 데이터 유형별 분포 / 연구 유형·연도 분포 / 표본 크기 분포 / 결측률 / 식별자 매칭 성공·실패 현황 / 근거 품질·출처 분포
- **Expected artifacts**: `experiment/tables/table_db_coverage.csv`, `experiment/figures/fig_database_coverage.png`, `fig_missingness.png`
- **Verification commands**: 그림 수치와 표 수치 일치 검증
- **PASS criteria**: 실제 데이터 기반 표·Matplotlib 그림 생성, 수치 검증 완료
- **Blockers**: 없음
- **Fallback**: 데이터 부족 시 그림 생략 + 사유 기록
- **Related grading criteria**: G03
- **Completion status**: **PASS** (2026-12-18) — 표 5종, 그림 5종. 13 DB 커버리지

---

## Phase 8 — Biological Evidence and Network Analysis

- **Objective**: Track A와 Track B 데이터의 생물학적 관계를 분석하고 출처 추적 중심 네트워크를 구축한다.
- **Prerequisites**: Phase 6 PASS
- **Inputs**: `data/integrated/evidence_master.csv`
- **Tasks**: 약물 중심 근거와 질환 중심 근거의 교차점 분석 / Gene·Protein·Pathway 관계 시각화 / Knowledge Graph 구축 / 관찰 관계와 추론 관계 구분 / 엣지별 근거·미확정 상태 기록
- **Expected artifacts**: `experiment/figures/fig_evidence_network.png`, `experiment/tables/table_shared_nodes.csv`
- **Verification commands**: 모든 엣지에 출처 레코드가 연결되는지 검사
- **PASS criteria**: 모든 엣지의 근거 확인, 관찰/추론 구분, 안전 범위 준수
- **Blockers**: 없음
- **Fallback**: 교차점이 적으면 그 사실을 결과로 보고
- **Related grading criteria**: G02, G03
- **안전 제약**: 공통 노드 수를 조합 위험도 순위 산출에 사용하지 않는다. 신규 유해 조합을 탐색하지 않는다.
- **Completion status**: **PASS** (2026-12-18) — 136 노드 / 198 엣지, 출처 미연결 엣지 0

---

## Phase 9 — Existing Drug Interaction and Safety Evidence Review

- **Objective**: 이미 발표된 상호작용 관련 공식 안전성 자료 및 문헌 근거를 검토한다.
- **Prerequisites**: Phase 5 PASS
- **Inputs**: `data/processed/clinical_safety_evidence.csv`, DailyMed 라벨, 원저 논문
- **Tasks**: 공식 자료와 원저 논문 비교 / 근거 직접성 평가 / 관찰 결과와 기전 설명 구분 / 반례 및 연구 한계 기록 / 이상반응 예방 연구 질문 도출
- **Expected artifacts**: `experiment/analysis/phase9_safety_evidence_review.py`, `experiment/tables/table_safety_evidence.csv`, `experiment/figures/fig_clinical_safety_evidence.png`
- **Verification commands**: 라벨 기재 ↔ 원저 PMID 연결 검증
- **PASS criteria**: 실제 근거와 반례 기록, 근거 없는 상승작용 미주장, 미확정 평가 요구사항 명시
- **Blockers**: **R04 요구사항 해석 미확정 (REQUIRES_CLARIFICATION)**
- **Fallback**: 대안 분석을 수행하되 요구사항 충족으로 처리하지 않음
- **Related grading criteria**: G02 (R03, R04)
- **Completion status**: **CONDITIONAL PASS** (2026-12-18) — 대안 분석 수행. **R04는 충족 처리하지 않음**

---

## Phase 10 — Evidence Independence and Reproducibility Analysis

- **Objective**: 동일 원저 논문·연구 집단 기반 근거 중복, 결과 일치도, 독립 재현성, 다중검정 근거를 감사한다.
- **Prerequisites**: Phase 5, 6 PASS
- **Inputs**: `study_metadata.csv`, `pgx_evidence.csv`
- **Tasks**: 동일 원저 논문 기반 DB 기록 중복 확인 / 동일 연구 집단 중복 가능성 검토 / 고유 논문 수와 고유 근거 수 구분 / 연구 결과 방향 일치도 평가 / 독립 재현 여부 평가 / 다중검정 보정 여부 확인 / 비교 가능성 평가 / 가능 시 민감도 분석
- **Expected artifacts**: `experiment/analysis/phase10_evidence_independence.py`, `experiment/figures/fig_evidence_deduplication.png`, `fig_evidence_concordance.png`
- **Verification commands**: 중복 제거 전후 수치 재계산; `pytest`
- **PASS criteria**: 중복 제거 및 비교 기준 검증, 분석 결과 재현, 불일치와 검증 불가 포함
- **Blockers**: 고유 논문 수가 너무 적으면 일부 지표 `NOT_EVALUABLE`
- **Fallback**: 데이터 부족 시 무리한 메타분석을 수행하지 않음
- **Related grading criteria**: G02, G05 (H2, H3, H4)
- **Completion status**: **PASS** (2026-12-18) — R_dup=4.117, 45쌍 중 41쌍 단일연구

---

## Phase 11 — Psychiatric Relevance Analysis (Bonus B01)

- **Objective**: ADHD 및 관련 정신질환 연구 근거를 실제 데이터로 분석한다.
- **Prerequisites**: Phase 4, 6 PASS
- **Inputs**: `disease_evidence.csv`, ADHD 관련 유전자·경로·임상 연구
- **Tasks**: ADHD 관련 유전자·단백질·경로·임상 근거 분석 / 출처 확인된 관계만 사용 / Methylphenidate 표적과의 교차점 분석
- **Expected artifacts**: `experiment/analysis/phase11_psychiatric_relevance.py`, `experiment/figures/fig_disease_association.png`
- **PASS criteria**: 단순 질환명 연결이 아닌, 출처가 확인된 관계와 연구 결과 분석
- **Blockers**: 없음
- **Fallback**: 근거 부족 시 분석 범위 축소 및 사유 기록
- **Related grading criteria**: **G05 (B01)**
- **제약**: "ADHD 치료제다"라는 사실만으로 완료 처리하지 않는다.
- **Completion status**: **PASS** (2026-12-18) — 9개 질환, MPH 표적-정신질환 링크 56건

---

## Phase 12 — Interindividual Adverse Reaction Variability (Bonus B02)

- **Objective**: 약물유전체학 연구에서 보고된 개인차 근거의 일관성과 일반화 가능성을 평가한다.
- **Prerequisites**: Phase 5, 10 PASS
- **Inputs**: `pgx_evidence.csv`, `study_metadata.csv`
- **Tasks**: 연구 집단 차이 / 표본 수 차이 / 이상반응 평가 방식 / 연구 설계 차이 / 근거 일관성 / 일반화 가능성 / 독립 재현 여부 분석
- **Expected artifacts**: `experiment/analysis/phase12_interindividual_variability.py`, `experiment/figures/fig_pgx_evidence_matrix.png`
- **PASS criteria**: 실제 연구 집단·평가 지표 확인, 환자 단위 예측 가능성의 한계 명시
- **Blockers**: 환자 단위 원자료 부재(구조적)
- **Fallback**: 집단 수준 근거 평가로 한정
- **Related grading criteria**: **G05 (B02)**, H1, H2, H5
- **제약**: 개인별 예측 모델을 개발했다고 주장하지 않는다. 연구의 존재만으로 완료 처리하지 않는다.
- **Completion status**: **PASS** (2026-12-18) — 111 연구기록, 코호트 110건 확보, H5 게이트 적용

---

## Phase 13 — Scientific Validation and Error Audit

- **Objective**: 데이터·식별자·출처·통계·시각화·반례·결론을 실제로 검증한다.
- **Prerequisites**: Phase 7~12 중 수행된 것들
- **Inputs**: 전체 산출물
- **Tasks**: 원본 vs 정제 데이터 일치 / 식별자 매핑 정확성 / 논문 제목·PMID·DOI / 출처 및 조회일 / 중복 제거 정확성 / 통계 계산 / 그림·표 수치 / 결론과 원자료 일치 / 반례와 제한 사항 / 깨진 파일 참조 / 재현 실행 방법 / API Key 노출 여부
- **Expected artifacts**: `tests/test_*.py`, `experiment/validation/*`, `docs/validation_report.md`
- **Verification commands**: `pytest tests/ -v`; 전체 분석 스크립트 재실행 후 산출물 체크섬 비교
- **PASS criteria**: 중대한 오류 해결, 검증 불가 사항 기록, 핵심 분석 재실행 가능
- **Blockers**: 없음
- **Fallback**: 해결 불가 오류는 한계로 기록하고 의존 분석을 제외
- **Related grading criteria**: G03, G04
- **제약**: 테스트 개수를 인위적으로 늘리지 않는다.
- **Completion status**: **PASS** (2026-12-18) — 자동검증 18/18, pytest 16/16

---

## Phase 14 — SKILL Optimization and Solar Pro4 Report Generation

- **Objective**: 검증된 분석 결과를 기반으로 SKILL.md를 완성하고, OpenCode에서 **Solar Pro4**가 영문 보고서를 작성한다.
- **Prerequisites**: Phase 13 PASS, Solar Pro4 접근 확인
- **Inputs**: 검증된 `data`·`experiment` 산출물, `experiment/attempt_log.md`, 검증된 문헌 목록
- **Tasks**: `skill/evidence-report/SKILL.md` 작성 / 보고서 작성 지침 정리 / 결과 요약 JSON·CSV 생성 / 섹션별 정보 배치 / 그림·표 삽입 계획 / 보고서 생성 코드 / 분량 통제 규칙 / 핵심 수치 검증 코드 / Solar Pro4 실행
- **Expected artifacts**: `skill/evidence-report/SKILL.md`, `report/report.docx`(또는 pdf), `report/build_report.py`, `docs/report_generation_log.md`
- **Verification commands**: 페이지 수 측정; 보고서 수치 ↔ `experiment/tables` 대조
- **PASS criteria**: Solar Pro4 사용 증빙, 필수 보고서 6항목, Matplotlib 그림, 최대 20쪽 준수
- **Blockers**: **Solar Pro4 접근성 미확인** — 모델 변경·사용자 인증이 필요하면 해당 단계 보류
- **Fallback**: SKILL.md와 생성 입력까지 준비하고 모델 실행만 보류. **다른 모델로 본문을 생성하지 않는다.**
- **Related grading criteria**: **G04** (R07~R11)
- **Completion status**: PASS — 2026-12-18. 본문 전량 Solar Pro4 생성, Word 실측 16쪽, 그림 9 / 표 11, 검증 21/21 PASS (`experiment/validation/report_verification.csv`, `docs/report_generation_log.md`)

---

## Phase 15 — Independent Reproduction and Final Submission

- **Objective**: 새 환경에서 저장된 데이터와 분석 코드를 재실행하고 Solar Pro4로 보고서를 재생성한다.
- **Prerequisites**: Phase 14 PASS
- **Inputs**: 저장소 전체
- **Tasks**: 새 작업 환경에서 `pip install -r requirements.txt` → 분석 재실행 → 보고서 재생성 / 핵심 결론 재현 기준 대조 / 교수님 제공 로컬 자료에 의존하지 않는 재현 경로 확립 / GitHub 제출 준비
- **Expected artifacts**: `docs/reproduction_report.md`
- **Verification commands**: 재현 전후 주요 수치 비교표
- **PASS criteria**: 주요 수치·근거 방향·가설 판단·핵심 결론 유지, 필수 항목·분량 검증, 제출 준비 완료
- **Blockers**: **GitHub 원격 저장소 생성 및 push는 사용자 승인 필요**
- **Fallback**: 로컬 번들로 제출 준비까지만 수행
- **Related grading criteria**: G04 (R12)
- **Completion status**: CONDITIONAL PASS — 2026-12-18. 재현 29/29 값 일치, 보고서 9·10절 재생성 판정 100% 일치, 제출 점검 11/11 PASS (`docs/reproduction_report.md`). **제한: GitHub 원격 저장소 생성·push는 사용자 승인 필요로 미수행.**

---

## 핵심 결론 재현 기준 (Phase 14~15에서 적용)

동일 입력 데이터와 분석 코드로 재실행 시 다음이 유지되어야 한다.

1. DB별 분석 대상 레코드 수
2. 데이터 통합 결과 (매칭 성공/실패 건수)
3. 주요 표와 그림의 수치
4. 근거 중복 감사 결과 (DB 레코드 수 / 고유 PMID 수 / 고유 집단 수)
5. 연구 결과 일치도 분석
6. 정신질환 연관성 분석 결과
7. 개인별 이상반응 관련 근거 분석 결과
8. 기존 안전성 근거에 대한 판단
9. 주요 반례 및 한계
10. H1~H6 각 가설의 판단 상태
11. 핵심 결론

문장 표현·문단 구성·서술 순서의 차이는 허용한다. **연구 결론이 달라지거나 근거 없는 주장이 추가되면 재현성 실패로 판단한다.**

---

## 보고서 분량 계획 (내부 목표)

| 섹션 | 목표 쪽수 |
|---|---:|
| Abstract and Introduction | 2 |
| Database Collection | 2 |
| Data Integration and Methods | 2 |
| Results and Visualization | 5 |
| Discussion, Attempts and Limitations | 2 |
| Conclusion | 1 |
| References | 1 |
| **합계 (내부 목표)** | **15** |

공식 상한은 20쪽이다. 14~16쪽은 내부 목표이며 교수님 지정 분량이 아니다. 실제 확보 결과에 따라 조정하되, **필수 분석 내용을 삭제하여 분량만 줄이지 않는다.**
