# Multi-Database Integration of Neurological Adverse Reactions, Drug Interaction Evidence, and Pharmacogenomic Safety of Methylphenidate

데이터마이닝 기말 프로젝트 · 연구 대상: **Methylphenidate** (INCB Green List, IDS **PM 007**, Schedule II, CAS **113-45-1**)

---

## 현재 상태 (2026-12-18 기준)

| 항목 | 상태 |
|---|---|
| **Phase 0~15** | **실행 완료** |
| Phase 14 (SKILL + Solar Pro4 보고서) | **완료** — 본문 전량 Solar Pro4 생성 |
| Phase 15 (재현성 + 제출 점검) | **완료** |
| 최종 보고서 | `report/report.docx` · `report/report.pdf` — **20쪽**(상한 20), 그림 11 / 표 11 |
| `skill/evidence-report/SKILL.md` | **완료** (13개 절) |
| GitHub 원격 저장소 | `github.com/gayom11/datamining_kgy` — **push 완료**, 원격 = 로컬 |
| 원격 클론 재현 검증 | **통과** — 스크립트 8/8 · 판정 6/6 일치 (R04 보완 후 재검증 예정) |
| 최종 제출 판정 | **GO** — `docs/final_submission_report.md` |

> **최종 보고서 본문은 Solar Pro4(`upstage/solar-pro4`)가 작성했다.**
> 실행 에이전트는 프롬프트 구성·근거 제공·조립·검증만 수행했고 본문 문장을
> 작성하거나 직접 수정하지 않았다. 생성 이력은 `docs/report_generation_runs.csv`,
> 경위는 `docs/report_generation_log.md`.

### 검증 현황

| 검증 | 결과 | 산출물 |
|---|---|---|
| 분석 검증 | 22건 — **21 PASS / 1 INFO / 0 FAIL** | `experiment/validation/validation_checks.csv` |
| 보고서 검증 | **28 / 28 PASS** | `experiment/validation/report_verification.csv` |
| 제출 점검 | **13 / 13 PASS** | `experiment/validation/submission_check.csv` |
| 파이프라인 재현성 | **29 / 29 값 일치** | `experiment/validation/reproducibility_check.csv` |
| 보고서 재현성 | 9·10절 재생성, 판정 100% 일치 | `experiment/validation/report_reproducibility.csv` |
| 회귀 테스트 | **100 passed** | `tests/test_evidence_integrity.py`, `tests/test_r04_evidence.py`, `tests/test_molecular_evidence.py`, `tests/test_report_integrity.py` |

INFO 1건은 D13 — 외부에서 내려받은 PubMed 초록 본문에 들어 있는 자격증명 형태
문자열을 보고하는 정보성 검사다. PASS로 집계하지 않는다.

### 가설 판정 (사전 선언 임계값 적용, 사후 변경 없음)

| 가설 | 판정 | 지표 |
|---|---|---|
| **H1** 이상반응 근거가 효과 근거보다 희소·저검증 | **PARTIALLY_SUPPORTED** | N_ae/N_eff = 5/34 = 0.147 (충족) · L_ae 3 = L_eff 3 (미충족) |
| **H2** 이상반응 약물유전체 결과의 독립 재현성 제한적 | **SUPPORTED** | **이상반응 쌍 5/5 단일연구 = 100%** (전체 45쌍 기준 41/45는 맥락 정보) |
| **H3** 서로 다른 DB 근거가 동일 원저에 기반 | **PARTIALLY_SUPPORTED** | ClinPGx 내 247/60 = 4.117 · **교차 DB 공유 논문 0건** |
| **H4** 일부 연관성은 독립 재현·임상검증 부재 | **SUPPORTED** | p_rep 0.0 · p_adj 0.125 (초록 **보고율**, 32개 초록 53% 커버리지) |
| **H5** 연구집단·설계 차이가 결과 불일치와 관련 | **SUPPORTED** | base 0.833 / 6개 평가가능군 · 감소 축은 study_design **하나뿐** |
| **H6** 경로 근거와 임상안전성 근거의 등급 차이 | **NOT_EVALUABLE** | 지표 순환성에 따른 **사후 철회** (사전 게이트는 미작동) |

H6은 통과 가설로 계산하지 않는다. 판정 근거와 철회 사유는
`docs/final_scientific_audit.md`, 수정 이력은 `experiment/attempt_log.md` A-041.

---

## 실제로 수집한 데이터

19개 등록 DB 중 **16개 접근 성공**, **14개에서 실제 수집**, **13개가 통합 표에 기여**.
**3개는 `BLOCKED`**(접근 실패), **2개는 접근 가능했으나 범위 축소로 미수집** —
합쳐서 5개가 레코드를 내지 않았다. 접근 실패와 미수집은 다른 사실이다.

| 수집 트랙 | 데이터베이스 | 산출 |
|---|---|---|
| **A — 화합물 중심** | INCB Green List, PubChem, UniProt, NCBI Gene, Reactome, KEGG | 351행 |
| **B — 질환 중심** | Open Targets, STRING | 1,720행 |
| **C — 약물유전체·임상안전성·문헌** | ClinPGx, PubMed, DailyMed, openFDA FAERS, dbSNP | 1,871행 |
| **통합** | — | `evidence_master.csv` **3,886행**, 13개 DB |

접근 차단 3건: **ChEMBL**(API 500/504, 서버 장애 → PubChem BioAssay로 역할 대체),
**CTD**(302, 세션 요구), **IUPHAR/BPS**(401, 인증 요구 → 사용자 승인 사안이므로 미시도).
접근 가능했으나 미수집 2건: **gnomAD**, **NCBI BioProject** — 범위 축소 결정이며
접근 실패가 아니다 (`docs/decision_log.md`).
자세한 내용은 `docs/feasibility_report.md`.

### 수집 범위 제한
모든 쿼리는 사전 선언한 앵커(CID 4158 / 3개 수송체 / 9개 질환 ID)에서 **1-hop**으로
제한했고 `MAX_RECORDS_PER_QUERY = 500`을 적용했다. **어떤 DB도 전체 다운로드하지 않았다.**
PubMed Q02는 1,420건 중 500건만 수집했으며 이 절단을 산출물에 명시했다.

---

## 주요 결과

| 발견 | 수치 |
|---|---|
| ClinPGx 레코드 수 ÷ 고유 논문 수 | **4.117** (247 레코드 / 60 논문) |
| 단일 논문에만 의존하는 유전자×표현형 쌍 | **41 / 45 (91.1%)** |
| ClinPGx 근거 등급 분포 | Level 3: 47건, Level 4: 3건 — **1A~2B 전무** |
| 표현형 범주 | Efficacy 43 vs **Toxicity 4** |
| 보고된 유의성 | 유의 29 / **비유의 64** / 미기재 18 |
| Track A ∩ Track B 유전자 | **3개** (SLC6A2/3/4), Jaccard 0.0085 |
| 약물유전체 연구 유전자 42개 중 ADHD 유전자 집합 포함 | **3개** |
| 연구 집단 ancestry 미기재 | **95 / 111 (86%)** |

가설 판정 (수집 **이전**에 선언한 임계값 적용):

| H1 | H2 | H3 | H4 | H5 | H6 |
|---|---|---|---|---|---|
| PARTIALLY_SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED |

H1은 수량 조건(0.147 < 0.5)을 충족했으나 근거등급 조건이 미충족이라 상향하지 않았다.
H6은 **가설이 예상한 방향과 반대**의 실측 결과다. 근거는 `docs/validation_report.md`.

---

## 검증

```
python experiment/analysis/phase13_validate.py   # 21 PASS / 1 INFO / 0 FAIL
pytest tests/ -v                                  # 100 passed
```

---

## 재현 방법

### 1~2. 수집 · 통합 · 분석 (Phase 3~14 근거 패키지)

```bash
pip install -r requirements.txt

# 수집 (data/cache/ 가 있으면 네트워크 호출 없이 캐시 사용)
python scripts/phase3_collect_chemical.py
python scripts/phase4_collect_disease.py
python scripts/phase5_collect_pgx_clinical.py

# 통합 및 분석 (네트워크 불필요)
python scripts/phase6_integrate.py
python experiment/analysis/phase7_eda.py
python experiment/analysis/phase8_network.py
python experiment/analysis/phase9_safety_evidence_review.py
python experiment/analysis/phase10_evidence_independence.py
python experiment/analysis/phase11_psychiatric_relevance.py
python experiment/analysis/phase12_interindividual_variability.py
python experiment/analysis/phase13_validate.py

# R04 보완: 이미 공표된 상호작용의 근거 출처 추적 (사후 탐색적, 네트워크 불필요)
python experiment/analysis/r04_safety_evidence_analysis.py
python scripts/phase16_collect_molecular_gaps.py      # 네트워크 필요
python experiment/analysis/phase16_molecular_mechanism.py
python experiment/analysis/phase16_requirement_audit.py

python scripts/phase14_build_evidence_package.py
```

`r04_safety_evidence_analysis.py`는 **공식 라벨이 이미 기재한** 상호작용
9종에 대해 근거를 어느 출처까지 추적할 수 있는지만 측정한다.

`phase16_*`은 공식 요구사항 3번에 답한다. 약물 대사 축(문서화된 효소)과
신경계 축의 분자 근거를 식별자 기준으로 연결하고, **5개 수준에서 공통 노드 수**를
센다. 구조적 네 수준의 결과는 **0**이며, 이는 결측이 아니라 관측된 반례다.

어느 분석도 **새 조합을 제안하거나 위해성을 순위화하지 않는다.**
`tests/test_r04_evidence.py`와 `tests/test_molecular_evidence.py`가 이를 검사한다.

### 3. 최종 보고서 생성 및 검증 (Phase 14)

보고서 본문은 **Solar Pro4**가 작성한다. OpenCode에 Upstage 자격증명이
등록되어 있어야 한다 (`opencode providers list` 로 확인).

```bash
python report/build_report.py            # 11개 절을 Solar Pro4로 생성 + DOCX 조립
python report/build_report.py 5 9        # 특정 절만 재생성
python report/build_report.py --assemble # 생성 없이 DOCX만 재조립
python report/verify_report.py           # 31개 검증 (쪽수·본문 11pt 실측)
```

### 4. 재현성 및 제출 점검 (Phase 15)

```bash
python scripts/verify_reproducibility.py  # 파이프라인 재실행 후 32개 값 대조
python scripts/sanitize_paths.py          # 문서의 로컬 절대경로 치환
python scripts/check_submission.py        # 제출 점검 13개
pytest tests/ -q                          # 100 passed
```

수집과 분석이 분리되어 있어 Phase 6~13은 오프라인에서 재실행된다.

---

## 디렉터리 구조

```
data/        raw/ → processed/ → integrated/  (3계층 분리) + pilot/, reference/, cache/
experiment/  analysis/ figures/ tables/ validation/ + attempt_log.md
scripts/     수집 및 통합 스크립트
docs/        요구사항·설계·감사·검증 문서
config/      project_config.yaml, database_registry.csv
tests/       pytest 무결성 테스트
reference/   입력 자료 매니페스트 + 교수님 예제 사본
skill/       (Phase 14에서 생성 예정 — 현재 비어 있음)
report/      (Phase 14에서 생성 예정 — 현재 비어 있음)
```

---

## 연구 범위 및 안전성

본 연구는 **공개 자료와 기존 문헌 기반의 안전성 근거 평가**로 한정한다.
다음은 수행하지 않았으며 산출물로도 생성하지 않았다.

- 신규 독성 강화 조합 탐색, 유해 조합 생성·순위화, 위해성 최적화
- 투여량·농도 조건 탐색
- **FAERS 보고와 약물유전체 정보의 환자 단위 연결** (테스트로 강제)
- 공통 노드 수를 이용한 조합 위험도 순위 산출 (테스트로 강제)
- 개인별 이상반응 위험 예측 — 환자 단위 원자료가 없어 **구조적으로 불가능**하며,
  수행했다고 주장하지 않는다

FAERS 보고 건수는 **발생률이 아니다**. Open Targets의 association score는
**효과 크기가 아니다**. 경로 소속은 **인과관계가 아니다**.

---

## 미해결 사항

| ID | 내용 | 확인 필요 대상 |
|---|---|---|
| BL-01 | **자체 확장 목표 R04**("최종 조합과 상호작용이 높다고 본 이유") 해석 — 안전 범위와 충돌. 이미 공표된 상호작용의 **근거 출처 추적**으로 대안 분석을 수행했다(`docs/r04_requirement_assessment.md`). 상태는 `ALTERNATIVE_ANALYSIS_COMPLETED — INSTRUCTOR_APPROVAL_PENDING`이며 **충족 처리하지 않았다**. 다만 교수님 예제가 정의한 **공식 요구사항 3번**(P03, 대사·신경계 분자 근거의 공통 노드 분석)은 Phase 16에서 **충족**했다. 두 판정은 서로의 근거가 아니다 | **교수님** |
| BL-08 | 일부 DB 라이선스 (KEGG 재배포 제한, ClinPGx 비상업 조건) | 기록 완료, 공개 범위 준수 중 |
| ~~BL-02~~ | ~~Solar Pro4 접근성~~ → **해소**: `upstage/solar-pro4`로 본문 전량 생성, 실행 기록 `docs/report_generation_runs.csv` | — |
| ~~BL-05~~ | ~~GitHub 원격 저장소 생성 및 push~~ → **해소**: `github.com/gayom11/datamining_kgy`에 push 완료 | — |

**BL-01은 자동으로 해소할 수 없다.** 안전 범위상 새 약물 조합의 제안·탐색·
순위화를 수행하지 않기 때문이며, 이는 교수님 안내문의 안전 조건과도 일치한다.
대안 해석이 R04 충족으로 인정되는지는 교수님 확인이 필요하다.

---

## 데이터 출처 및 재배포

교수님 제공 원본 4종(`INCB_*.md/xlsx/pdf`)과 예제 폴더는 재배포 권한이 확인되지
않아 **Git 추적에서 제외**했다. 체크섬과 공식 URL은 `reference/input_manifest.csv`에
기록되어 있어 재현 경로는 유지된다. 외부 DB 데이터는 각 DB의 이용 조건을 따른다.
