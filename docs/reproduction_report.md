# 재현성 검증 보고서 (Phase 15)

검증 실행: 2026-12-18
스크립트: `scripts/verify_reproducibility.py`
결과 파일: `experiment/validation/reproducibility_check.csv`,
`experiment/validation/report_reproducibility.csv`

---

## 1. 분석 파이프라인 재현 (오프라인, 네트워크 불필요)

저장된 데이터에서 오프라인 파이프라인 9개 스크립트를 **독립적으로 재실행**하고,
재실행 전 기준값을 별도 경로에 복사해 둔 뒤 재실행 후 값과 대조했다.
기존 결과는 이 검증으로 덮어쓰지 않는다.

| 스크립트 | 종료 |
|---|---|
| `scripts/phase6_integrate.py` | OK |
| `experiment/analysis/phase7_eda.py` | OK |
| `experiment/analysis/phase8_network.py` | OK |
| `experiment/analysis/phase9_safety_evidence_review.py` | OK |
| `experiment/analysis/phase10_evidence_independence.py` | OK |
| `experiment/analysis/phase11_psychiatric_relevance.py` | OK |
| `experiment/analysis/phase12_interindividual_variability.py` | OK |
| `experiment/analysis/phase13_validate.py` | OK |
| `scripts/phase14_build_evidence_package.py` | OK |

**대조 결과: 29/29 값 완전 일치 (소요 8초).**

대조 항목은 다음을 포함한다.

- 통합 데이터 값: `evidence_master.csv` 행 수, 기여 DB 수,
  `entity_mapping.csv` 행 수, `unmatched_records.csv` 행 수
- 핵심 분석 결과: ClinPGx 레코드/논문 비, 단일연구 쌍 수와 분모,
  Track A∩B Jaccard, 접근 가능·수집 DB 수
- 가설별 판정 6건과 각 지표값
- 검증 체크 수 / PASS 수 / FAIL 수

## 2. 보고서 재현 (Solar Pro4 실제 재실행)

Solar Pro4가 접근 가능하므로 보고서 재현도 수행했다.
가설 판정을 담은 **9절·10절을 다시 생성**하고, 재생성본을 최초 생성본과
대조했다. 최초 생성본은 16:48에 조립된 `report/report.docx`에서 추출했다.

| 비교 축 | 결과 |
|---|---|
| 9절·10절에서 서술된 모든 가설 판정 | **저장된 `hypothesis_summary.csv`와 100% 일치** |
| 두 판본 간 판정 상호 일치 | 서술된 가설 전부 일치 |
| 핵심 수치 (0.125, 0.147, 0.833, 4.117, 91.1 등) | 모순 없음 |
| 전체 | **16/18 일치, 2건은 모순이 아닌 서술 범위 차이** |

차이 2건의 내용:

1. **10절 H6 서술 유무** — 최초 생성본(280단어)은 H6을 10절에서 명시하지
   않았고 재생성본(488단어)은 명시했다. 두 판본 모두 9절에서는 H6을
   NOT_EVALUABLE로 서술했고, 어느 판본도 저장된 판정과 어긋나지 않는다.
2. **10절이 언급한 수치 집합** — 최초 생성본은 28.5, 32를, 재생성본은
   111, 247을 추가로 언급했다. 양쪽 모두 검증된 값이며 상충하는 값을
   쓴 경우는 없다.

즉 **문장 표현과 서술 범위는 달라졌고, 판정·수치·근거 방향·반례·한계는
달라지지 않았다.** 이는 사전에 허용한 차이 범위에 해당한다.

## 3. 재현 실행 시 발견된 결함

재현 검증 자체가 생성 코드의 결함 두 개를 드러냈다.

1. 재현 생성 경로를 지정해도 `build_prompt()`가 출력 경로를
   `report/sections/`로 **하드코딩**하고 있어, 재생성본이 제출본 9·10절을
   덮어썼다. 출력 경로가 `SEC` 설정을 따르도록 수정했다.
   (덮어쓰기 자체는 손실로 이어지지 않았다. 최초 생성본이 이미 조립된
   DOCX 안에 보존되어 있어 그것을 대조 기준으로 사용했다.)
2. 재현 실행이 끝나며 DOCX를 재조립해 **제출본을 2개 절짜리 단편으로
   교체할 뻔했다.** 섹션 경로가 기본값이 아닐 때 조립을 건너뛰는 가드를
   추가했다. 중단 시점의 `report.docx`(16:48:39, 951,042 B) 무결성을
   확인한 뒤 진행했다.

두 결함 모두 `experiment/attempt_log.md`에 기록되어 있다.

## 4. 범위 밖

- 수집 단계(Phase 3~5)의 네트워크 재실행은 수행하지 않았다.
  `data/cache/`에 138개 응답이 보존되어 있어 오프라인 재현이 가능하며,
  외부 DB의 현재 상태는 조회 시점과 달라질 수 있으므로 수집 재실행은
  재현성 판정 기준에서 제외한다.
- 전체 11개 절을 모두 재생성하지는 않았다. 판정을 담은 9·10절을
  재생성 대상으로 선정했다.
