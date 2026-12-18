# Validation Report — Phase 13

> ## ⚠ 이 문서의 H2·H3·H6 기록은 이후 갱신·철회되었다
>
> 아래 본문은 **Phase 13 시점의 기록**이며 H6을 SUPPORTED로 적는다.
> 이 판정은 사전 선언 규칙이 요구한 **방향성을 `abs()`로 버린** 계산에
> 근거한 것으로, 이후 감사에서 **철회**되었다.
>
> **현재 확정 판정은 H6 = `NOT_EVALUABLE`이며, 통과 가설로 계산하지 않는다.**
> H3도 `SUPPORTED` → **`PARTIALLY_SUPPORTED`**로 하향되었다(4.117은 ClinPGx
> 내부의 레코드/논문 비이며 DB 간 중복률이 아니다).
> H2는 판정은 `SUPPORTED`로 유지되나 **모집단이 45쌍 → 5쌍**으로 좁혀졌다
> (이상반응 쌍만 해당, 5/5 = 100%).
> 근거: `experiment/tables/table_hypothesis_verdicts.csv`,
> `docs/final_scientific_audit.md`.
> 아래 기록은 판정 변경의 경위를 남기기 위해 수정하지 않고 보존한다.


실행일: 2026-12-18
스크립트: `experiment/analysis/phase13_validate.py`, `tests/test_evidence_integrity.py`
결과: `experiment/validation/validation_checks.csv`, `experiment/tables/table_hypothesis_verdicts.csv`

---

## 1. 자동 검증 결과: **18/18 PASS**

| ID | 검사 | 기대 | 실측 | 상태 |
|---|---|---|---|---|
| D01 | evidence_master 행 존재 | >0 | 3,886 | PASS |
| D02 | 모든 근거 행의 출처 3요소 | 0 결손 | 0 | PASS |
| D03 | 조회일 ISO 형식 | 0 위반 | 0 | PASS |
| D04 | 출처 URL https | 0 위반 | 0 | PASS |
| D05 | DailyMed 행 보존 | 66 | 66 | PASS |
| D06 | Assay 행 보존 | 274 | 274 | PASS |
| D07 | UniProt accession 형식 | 0 위반 | 0 | PASS |
| D08 | dbSNP rsID 형식 | 0 위반 | 0 | PASS |
| D09 | PMID 숫자 | 0 위반 | 0 | PASS |
| D10 | DOI 접두사 `10.` | 0 위반 | 0 | PASS |
| D11 | 표본 수가 정수 리터럴 | all | True | PASS |
| D12 | **프로젝트 작성 파일**의 자격증명 노출 | 0 | 0 | PASS |
| D13 | 외부 수신 payload 내 토큰 형태 문자열 | 정보성 | 1 | INFO |
| F01 | 표 합계 = evidence_master 행수 | 3,886 | 3,886 | PASS |
| F02 | 중복 감사표 ↔ Phase 6 수치 일치 | 247/60 | 247/60 | PASS |
| F03 | 모든 네트워크 엣지에 출처 | 0 결손 | 0 | PASS |
| F04 | 결측표 내부 정합성 | 0 위반 | 0 | PASS |
| F05 | 그림 파일 유효성 | 0 빈 파일 | 14개 정상 | PASS |

### D13에 대한 설명 (중요)

초기 검사는 **PubMed 초록 본문에 포함된 토큰 형태 문자열**(`pubmed_Q05_0.xml`)을
자격증명 노출로 보고해 FAIL을 냈다. 이는 NCBI에서 수신한 **제3자 논문 텍스트**이지
본 프로젝트가 저장한 비밀정보가 아니다.

수정 방향으로 "해당 경로를 스캔에서 제외"를 택하지 않았다. 그렇게 하면 실제 유출이
`data/raw/`에 생겼을 때 영원히 탐지되지 않기 때문이다. 대신 **스캔은 계속하되
출처를 구분**하여, 프로젝트 작성 파일의 매치는 FAIL(D12), 외부 수신 payload의
매치는 INFO(D13)로 분리 보고한다. 본 프로젝트는 어떤 API Key·Token·비밀번호도
저장하지 않는다.

## 2. pytest 결과: **16/16 passed**

테스트는 "분석이 성립하려면 반드시 참이어야 하는 성질"만 담았고, 개수를 늘리지 않았다.

| 테스트 | 검증 내용 |
|---|---|
| `test_every_evidence_row_has_provenance` | 출처 3요소 전수 |
| `test_retrieval_dates_are_iso` / `test_source_urls_are_https` | 형식 |
| `test_records_and_publications_are_counted_separately` | **레코드 수 ≠ 논문 수** (같으면 중복 감사가 공허해짐) |
| `test_negative_findings_are_retained` | 부정적 결과가 10% 초과로 보존 |
| `test_missing_values_are_labelled_not_imputed` | 결측이 0이나 평균으로 대체되지 않음 |
| `test_observed_and_inferred_relations_are_distinguished` | 관찰/추론 구분 |
| `test_identifier_formats` | UniProt/rsID/PMID |
| `test_unmatched_records_are_preserved_not_merged` | 미매칭 0건이면 실패(= 조용한 병합 탐지) |
| `test_faers_is_never_joined_to_genotype` | **FAERS 행이 compound 수준을 벗어나지 않음** |
| `test_faers_counts_are_labelled_as_report_counts` | 발생률로 오기재 금지 |
| `test_shared_node_counts_are_not_presented_as_a_risk_ranking` | 안전 범위 |
| `test_verdicts_use_the_declared_vocabulary` | 판정 어휘 + 규칙 인용 |
| `test_h1_conjunction_is_not_rounded_up` | **H1을 상향 반올림하지 못하게 고정** |
| `test_figures_and_coverage_table_agree` | 그림↔표 수치 일치 |
| `test_all_figures_exist_and_are_non_trivial` | 그림 14개 |

## 3. 가설 판정 (사전 선언 임계값 적용)

| 가설 | 판정 | 실측값 |
|---|---|---|
| H1 | **PARTIALLY_SUPPORTED** | N_ae/N_eff = 5/34 = 0.147 (<0.5 충족) 이나 근거등급 L_ae=3 = L_eff=3 (더 낮음 조건 **미충족**) |
| H2 | **SUPPORTED** (모집단 정정) | 당시 기록: 45쌍 중 41쌍(91.1%). 현재 모집단은 **이상반응 쌍 5건, 5/5 = 100%**. 41/45는 Efficacy 37쌍을 포함한 맥락 수치일 뿐 H2의 지표가 아니다 |
| H3 | ~~SUPPORTED~~ → **PARTIALLY_SUPPORTED** (하향) | 4.117은 **ClinPGx 내부**의 레코드/논문 비다. ClinPGx와 PubChem BioAssay 간 공유 PMID는 **0건**이므로 DB 간 중복률은 확인되지 않았다 |
| H4 | **SUPPORTED** | p_rep=0.000, p_adj=0.150 (둘 다 <0.5), 판정 가능 초록 20건 |
| H5 | **SUPPORTED** | 기준 불일치율 0.833 → study_design 0.667로 감소 |
| H6 | ~~SUPPORTED~~ → **NOT_EVALUABLE** (철회됨) | 당시 기록: 기전 28.5% vs 임상안전성 0.0%, 차이 28.5%p. 그러나 사전 규칙은 **기전이 더 낮을 것**을 요구했고 실제 부호는 반대(-28.5%p)였다. `abs()`가 이 방향을 버렸다 |

### 3.1. H1을 SUPPORTED로 올리지 않은 이유

사전 선언 규칙은 **"비율 < 0.5 **그리고** L_ae가 L_eff보다 낮을 것"**이라는 연언이었다.
수량 조건(0.147)은 크게 충족했지만, 이상반응과 효과 근거 **모두 최고 등급이 Level 3**에
머물러 등급 조건이 충족되지 않았다. 수량만 보고 SUPPORTED로 처리하면 데이터를 본 뒤
기준을 완화하는 것이 되므로 PARTIALLY_SUPPORTED로 유지했다.
이 규칙은 `tests/test_h1_conjunction_is_not_rounded_up`로 고정되어 있다.

### 3.2. H5에 적용된 자체 게이트와 그 결과

ancestry 축이 불일치율을 가장 크게 낮췄으나(0.833 → 0.583), 사전 선언된
**"층화 변수 결측 > 50%면 NOT_EVALUABLE"** 조건에 따라 **ancestry 결측률 86%**로
해당 축을 **판정에서 제외**했다. 남은 축 중 study_design(0.667)이 감소를 보여
SUPPORTED가 되었다.

**다만 판정 가능 그룹이 6개뿐이므로 이 판정은 취약하다.** 견고한 효과로 읽어서는
안 되며, 보고서에서 한계로 명시한다.

### 3.3. H6 — 가설과 반대 방향의 결과

초기 구현은 "임상안전성 = DIRECT, 기전 = NOT_DIRECT"로 **정의**해 100% vs 0%를
산출했다. 이는 측정이 아니라 동어반복이므로 폐기했다.

재구현한 지표는 **"각 근거 종류가 명시된 원저 논문으로 추적 가능한 비율"**이며,
실측 결과는 다음과 같다.

| 근거 종류 | 행 수 | 논문 추적 가능 비율 |
|---|---:|---:|
| 경로 소속 (Reactome/KEGG) | 21 | 0.0% |
| 단백질 상호작용 (STRING) | 260 | 0.0% |
| In vitro assay (PubChem) | 274 | **57.7%** |
| 라벨 기재 (DailyMed) | 66 | 0.0% |
| FAERS 집계 | 58 | 0.0% |
| 약물유전체 주석 (ClinPGx) | 197 | **100.0%** |

**(철회된 당시 서술)** H6은 "차이가 존재한다"는 방향 무관 가설이므로 SUPPORTED이지만,
**차이의 방향은 직관과 반대**다. 기전 근거(28.5%)가 임상 안전성 근거(0.0%)보다
오히려 더 추적 가능했다. 라벨과 FAERS 레코드는 레코드 수준에서 원저 PMID를
전혀 보유하지 않기 때문이다. 이는 "라벨에 근거가 없다"는 뜻이 **아니라**,
라벨이 근거의 **요약**이며 원저 연결이 DB 레코드에 담기지 않는다는 구조적 사실이다.

## 4. 검증 불가 항목 (해결하지 않고 기록)

| 항목 | 이유 | 영향 |
|---|---|---|
| DOI 실재 여부 | 오프라인 검증 범위 밖 (형식만 확인) | 인용 시 개별 확인 필요 |
| 전문(full text) 기반 다중검정 보정 | 초록만 보유 | p_adj는 **하한값**이며 과소추정 가능 |
| ChEMBL 표준화 활성값 | API 장애 | 활성 수치의 종·조건 정규화 불가 |
| 종(organism) 정보 | PubChem assaysummary 미제공 | 274 Assay 전부 `CONDITION_UNKNOWN`, 수치 비교에서 제외 |
| 환자 단위 유전형-결과 연결 | 접근 가능한 원자료 부재 | **개인별 위험 예측을 수행하지 않았고 주장하지도 않음** |
| 코호트 중복 확정 | `cohort_key`는 추정 | `INFERRED`로 표기, 확정 주장 안 함 |

## 5. 재현 실행 방법

```
pip install -r requirements.txt
python scripts/phase3_collect_chemical.py        # data/cache 있으면 네트워크 미사용
python scripts/phase4_collect_disease.py
python scripts/phase5_collect_pgx_clinical.py
python scripts/phase6_integrate.py
python experiment/analysis/phase7_eda.py
python experiment/analysis/phase8_network.py
python experiment/analysis/phase9_safety_evidence_review.py
python experiment/analysis/phase10_evidence_independence.py
python experiment/analysis/phase11_psychiatric_relevance.py
python experiment/analysis/phase12_interindividual_variability.py
python experiment/analysis/phase13_validate.py
pytest tests/ -v
```

수집과 분석이 분리되어 있어 `data/cache/`가 존재하면 Phase 7~13은
**네트워크 없이** 재실행된다.

## 6. Phase 13 판정: **PASS**

중대한 오류는 모두 해결했고, 해결하지 못한 항목은 §4에 한계로 기록했다.
핵심 분석은 전부 재실행 가능하다.
