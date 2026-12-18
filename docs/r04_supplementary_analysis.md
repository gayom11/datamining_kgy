# R04 보완 분석 — 이미 공표된 상호작용 안전성 근거의 출처 추적

- **작성**: 2026-12-18
- **분석 코드**: `experiment/analysis/r04_safety_evidence_analysis.py`
- **분석 성격**: **사후 탐색적(post-hoc exploratory)**. 사전 선언 가설이 아니다.
  H1~H6의 판정 기준·임계값·결론은 **일절 변경하지 않았다**.
- **R04 상태**: `ALTERNATIVE_ANALYSIS_COMPLETED — INSTRUCTOR_APPROVAL_PENDING`
  (상세: `docs/r04_requirement_assessment.md`)

---

## 1. 무엇을 했고 무엇을 하지 않았는가

이 분석은 **공식 허가사항(FDA SPL)이 이미 기재하고 있는** 상호작용 항목에 대해,
그 기재를 뒷받침하는 근거를 어느 출처에서 어느 수준까지 추적할 수 있는지를 측정한다.
근거 출처 추적(provenance audit)이지 위험도 평가가 아니다.

**수행하지 않은 것** (`docs/project_scope.md` 안전 범위):

- 신규 약물 조합의 탐색·발굴·제안 — **0건**
- 조합의 위해성 순위화 또는 점수화 — **0건**
- 용량·농도·투여 조건 탐색 — **0건**
- FAERS 보고와 유전형의 환자 단위 연결 — **수행하지 않음**
- 공통 유전자·경로 개수를 임상 위험도로 환산 — **수행하지 않음**

분석 대상 상호작용 분류 9종은 **닫힌 집합**이다. 모두 이미 허가된 라벨에
인쇄되어 있는 항목이며, 분석자가 추가한 조합은 없다.

---

## 2. 입력 데이터 (전부 기존 수집분, 신규 네트워크 호출 없음)

| 입력 | 레코드 | 출처 |
|---|---:|---|
| DailyMed SPL 원본 XML | 12건 (총 2,452,878자) | `data/raw/clinical_safety/dailymed_*.xml` |
| 문헌 메타데이터 | 1,537행 / 고유 PMID 1,361 | `data/processed/study_metadata.csv` |
| 초록 전문 | 1,324건 | `data/raw/clinical_safety/pubmed_Q*.xml` |
| ClinPGx 연구 파라미터 | 111행 / 고유 PMID 40 | `data/processed/pgx_study_parameters.csv` |
| ClinPGx 임상 주석 | 50행 | `data/processed/pgx_evidence.csv` |
| 통합 근거 테이블 | 3,886행 | `data/integrated/evidence_master.csv` |

§4가 요구한 추가 수집은 **수행하지 않았다.** 기존 수집분으로 분석이 가능했고,
AGENTS.md의 "필요 범위를 넘는 수집을 하지 않는다" 규칙이 우선하기 때문이다.
접근이 차단되었던 3개 DB(ChEMBL, CTD, IUPHAR/BPS)는 **재조회하지 않았다.**

---

## 3. Experiment A — 출처별 근거 확인

`experiment/tables/r04_source_comparison.csv` · 그림 R01

9개 상호작용 분류 **전부**가 라벨에 기재되어 있다. 이 중:

- **7개**는 수집된 문헌 말뭉치에서 **원저 논문**을 찾을 수 있었다.
- **2개**(coumarin 항응고제, 위산도 조절제)는 라벨에 기재되어 있으나
  이 말뭉치에서 **원저 논문을 찾지 못했다.**

가장 주목할 불일치는 MAO 저해제다. 12개 제품 **전부**가 이를
CONTRAINDICATIONS(금기)에 기재하여 라벨상 가장 강한 진술인데,
제목 수준에서 대조되는 원저 논문은 **1건**뿐이다.
라벨 진술의 강도와 이 말뭉치에서의 문헌 추적 가능성은 **비례하지 않는다.**

> **중요한 해석 제한**: 문헌을 찾지 못한 것은 근거가 없다는 뜻이 **아니다.**
> 이 말뭉치는 질의로 한정되어 있고(Q02는 1,420건 중 500건만 회수),
> 라벨은 이 검색이 색인하지 않는 자료(제출 자료, 시판 후 보고)를 인용한다.
> 표의 수치는 **이 말뭉치에서의 추적 가능성**이며 근거의 존부가 아니다.

---

## 4. Experiment A2 — 라벨 간 기재 불일치 (신규 소견)

`experiment/tables/r04_label_coverage.csv`

전문을 읽자 **허가사항끼리도 기재 범위가 고르지 않다**는 점이 드러났다.

| 관찰 | 값 |
|---|---|
| 제품별 기재 상호작용 분류 수 | **2 ~ 7개** (9개 중) |
| 9개 전부를 기재한 제품 | **0개** |
| 12개 제품 전부가 기재한 분류 | antihypertensive, MAO inhibitor — **2개뿐** |
| coumarin·anticonvulsant·tricyclic 기재 제품 | **1개** (`2c312c31`) |
| 위산도 조절제 기재 제품 | **1개** (`33f70f58`) |
| DRUG INTERACTIONS 절 길이 | 393자 ~ 2,671자 |

즉 **어떤 methylphenidate 제품의 라벨을 보느냐에 따라** 고지되는 상호작용
항목이 달라진다. 이 불일치는 통합하거나 숨기지 않고 제품별로 기록했다.
`r04_source_comparison.csv`의 `label_products` 열은 모두 이 표로 역추적된다.

---

## 5. Experiment B — 매개 유전자의 통합 테이블 표현

`experiment/tables/r04_mediator_representation.csv` · 그림 R02

라벨과 문헌이 대사 경로로 지목하는 **CES1과 CYP2D6**는 ClinPGx에는
주석이 있으나 `evidence_master.csv`에는 **0행**이다. 이 두 유전자는
Open Targets·STRING·NCBI Gene 어느 채널로도 통합 그래프에 들어오지 않았다.

이는 **본 프로젝트 수집 설계의 공백**이지, 공표된 기전을 반박하는 근거가
아니다. 수집 앵커가 질환(Track B)과 화합물(Track A)이었고,
대사효소는 어느 앵커로도 1-hop 안에 들어오지 않았다.

> 생물학적 경로나 상호작용 DB에 함께 등장한다는 사실은 임상적 상호작용이나
> 인과관계를 **입증하지 않는다.** 반대로 통합 테이블에 없다는 사실도
> 상호작용이 없다는 뜻이 **아니다.**

그림 R02에서 약물유전체 유전자군이 상호작용 분류군과 **분리된 성분**으로
나타나는 것은 작도상의 문제가 아니라 소견이다. 이 말뭉치 안에는 둘을
잇는 레코드가 없다.

---

## 6. Experiment C — 개인차 연구의 연구 특성

`experiment/tables/r04_pgx_study_characteristics.csv`

표현형 범주별 주석 수, 고유 논문 수, 코호트 크기 보고/결측, 인종 보고/결측,
유의성 보고를 **연구 특성으로만** 집계했다. 최대 범주인 Efficacy는
주석 101행이 고유 논문 **34편**에서 나오며, 인종은 101행 중 **51행이 결측**,
유의성은 **"유의하지 않음" 63건이 "유의함" 23건보다 많다.**

범주별 코호트 중앙값(예: Efficacy 172.0)은 전체 110건 기준 중앙값
**164.5**와 분모가 다르다. 두 수치는 모순이 아니며 혼용해서는 안 된다.

> 집단 수준 연관성은 **개인 단위 임상 위험 예측이 아니다.**
> 환자 단위 유전형-결과 자료가 없다는 기존 한계는 그대로 유지된다.

---

## 7. Experiment D — 근거 강건성 (민감도 분석)

`experiment/tables/r04_evidence_robustness.csv` · 그림 R03

근거를 **세는 규칙**을 바꾸어 결론이 흔들리는지 본 것이며,
약물 조합의 위험성을 최적화하거나 순위화하는 분석이 아니다.

| 시나리오 | 관찰 | 분모 |
|---|---|---|
| 전체 근거 | 7 | 9 라벨 기재 분류 |
| 원저 논문만 | 7 | 9 |
| 제목 일치만 | 7 | 9 |
| 어두 고정 매칭 | 오탐 283건 제거, **등급 변화 0건** | 12 Phase 9 토픽 |
| ClinPGx 논문 중복 제거 | 111행 → **고유 논문 40편** | 111 |
| 단일 DB 의존 | Open Targets 1,460행 = **37.6%** | 3,886 |
| 매개 유전자 미표현 | **2개**(CES1, CYP2D6) | 8 |

가장 큰 취약점은 **ClinPGx 논문 중복**이다. 111개 주석을 독립 연구로
세면 근거량이 약 2.8배 과대평가된다. 기존 H3 판정이 이 문제를 이미
반영하고 있으며, 본 분석은 그 판정을 **변경하지 않는다.**

---

## 8. Phase 9 결과의 정정

`experiment/tables/r04_matching_correction.csv` · 그림 R03 · 기록 A-048

Phase 9는 토픽 검색어를 제목에 **부분문자열**로 대조했다. `tic`이
"pharmacogene**tic**"에, `cyp`가 "tranyl**cyp**romine"에 일치했다.

- `tics` 토픽: **324건 → 47건** (오탐 277건)
- 전체 오탐: **283건**
- **근거 직접성 등급 변화: 0건.** DIRECT 9 / INDIRECT 1 / LABEL_ONLY 2는
  수정 전후 동일하다.

건수는 과대 집계되었으나 **어떤 판정도 바뀌지 않는다.**
Phase 9 산출물은 덮어쓰지 않고 정정 결과를 별도 파일로 기록했다.

---

## 9. 재현 방법

```bash
python experiment/analysis/r04_safety_evidence_analysis.py
python -m pytest tests/test_r04_evidence.py -q
```

네트워크 접속이 필요 없다. 입력은 모두 `data/` 안의 저장된 추출본이다.
