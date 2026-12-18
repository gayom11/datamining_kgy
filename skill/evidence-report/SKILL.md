---
name: evidence-report
description: Generate the final English report for the methylphenidate multi-database evidence study from verified analysis outputs. Use when writing, regenerating or correcting report/report.docx.
---

# SKILL — Evidence Report Generation

이 SKILL은 보고서 **본문을 작성하는 모델**이 따르는 지침이다.
**데이터를 이 파일에 복사해 넣지 않는다.** 모든 수치는 아래 지정된 파일에서 읽는다.

---

## 1. 연구 목적

연구 대상은 **Methylphenidate** (INCB Green List, IDS **PM 007**, Schedule II,
CAS **113-45-1**)이다.

연구 질문은 "이 약물이 무엇을 하는가"가 아니라
**"여러 데이터베이스에 걸쳐 실제로 얼마나 독립적이고 추적 가능한 근거가 존재하는가"**이다.

신경계 이상반응, 기존에 보고된 약물 상호작용 근거, 약물유전체학적 안전성 근거를
다중 DB에서 수집·통합하고, **근거의 중복성과 독립성을 감사**한다.

---

## 2. 교수님 공식 요구사항 및 배점

| 기준 | 배점 | 보고서에서 충족되는 위치 |
|---|---:|---|
| G01 DB 활용 다양성 | 20 | §2 Database Collection |
| G02 DB 간 연결 | 20 | §3 Cross-Database Integration, §4 |
| G03 시각화·가독성 | 20 | 전 절의 그림·표 |
| G04 SKILL 재현성 | 20 | 이 파일 + §8 + 재현 명령 |
| G05 추가 분석 | 20 | §7 (B01 정신질환, B02 개인차) |

보고서 상한은 **20쪽**이다. 내부 목표는 **12~15쪽**이며 필수 내용을 보존할 수 있다면
더 짧아도 좋다. **분량을 채우기 위해 내용을 늘리지 않는다.**

요구사항 전체 매핑은 `docs/requirements_traceability.csv`.

---

## 3. 실제 데이터와 분석 결과의 위치

**먼저 읽을 파일 (이 두 개로 거의 모든 수치가 해결된다):**

| 파일 | 내용 |
|---|---|
| `report/evidence/report_evidence.json` | 전체 수치 요약, 안전 경계, **금지 표현 목록** |
| `report/evidence/claim_evidence_map.csv` | 주장 28건 ↔ 수치 ↔ 근거 파일 ↔ 주의사항 |

**절 구성과 분량:**

| 파일 | 용도 |
|---|---|
| `report/evidence/report_outline.md` | 절별 명세, 쪽수 예산, 사용할 그림·표 |
| `report/evidence/limitations.md` | Limitations 절 원본 |
| `report/evidence/hypothesis_summary.csv` | 가설 6건의 문장·판정·규칙 |
| `report/evidence/figure_registry.csv` | 그림 14개의 캡션·근거표·우선순위 |
| `report/evidence/table_registry.csv` | 표 27개의 용도·우선순위 |
| `report/evidence/references.csv` | 검증된 인용 후보 (`cite_priority` 참조) |

**원 분석 산출물** (필요할 때만): `experiment/tables/*.csv`,
`experiment/figures/*.png`, `experiment/validation/validation_checks.csv`,
`data/integrated/*.csv`, `experiment/attempt_log.md`.

**감사 문서**: `docs/final_scientific_audit.md` — 가설 판정이 왜 그 값인지의 근거.

---

## 4. 분석 재현 실행 방법

```
pip install -r requirements.txt

# 수집 (data/cache/ 가 있으면 네트워크 호출 없음)
python scripts/phase3_collect_chemical.py
python scripts/phase4_collect_disease.py
python scripts/phase5_collect_pgx_clinical.py

# 통합·분석·검증 (네트워크 불필요)
python scripts/phase6_integrate.py
python experiment/analysis/phase7_eda.py
python experiment/analysis/phase8_network.py
python experiment/analysis/phase9_safety_evidence_review.py
python experiment/analysis/phase10_evidence_independence.py
python experiment/analysis/phase11_psychiatric_relevance.py
python experiment/analysis/phase12_interindividual_variability.py
python experiment/analysis/phase13_validate.py
python scripts/phase14_build_evidence_package.py
pytest tests/ -v
```

보고서 생성: `python report/build_report.py`

---

## 5. 데이터 출처 검증 규칙

- 모든 근거 행은 `db_name`, `record_id`, `source_url`, `retrieved`를 갖는다.
- **확인되지 않은 수치·논문·식별자를 생성하지 않는다.** 근거 파일에 없으면 쓰지 않는다.
- DOI·PMID는 `references.csv`에 있는 것만 인용한다. **만들어내지 않는다.**
- 조회일(`retrieved`)과 원자료 작성일(`source_retrieval_date = 2026-10-31`)은 다르다. 혼동하지 않는다.
- **검색 결과 0건과 API 오류는 다르다.** 차단된 DB를 수집한 것처럼 쓰지 않는다.
- 결측은 `NA` / `NOT_REPORTED_IN_ABSTRACT` / `NOT_REPORTED_IN_SOURCE` /
  `CONDITION_UNKNOWN`으로 표기되어 있다. **보완하거나 추정하지 않는다.**

---

## 6. 가설 판단 기준

판정 어휘는 **SUPPORTED / PARTIALLY_SUPPORTED / NOT_SUPPORTED / NOT_EVALUABLE** 넷뿐이다.
임계값은 **수집 이전에** `docs/research_questions.md` §7에 선언되었다.

`hypothesis_summary.csv`의 `verdict`를 **그대로** 쓴다. 다음을 특히 지킨다.

- **H2의 모집단은 이상반응 쌍 5개다.** 사전 기준이 "변이-이상반응 쌍"이므로
  **5/5 = 100%**를 지표로 쓴다. 전체 45쌍 기준 41/45(91.1%)는 **맥락 정보일 뿐**
  H2의 지표가 아니다 (45쌍 중 37개가 Efficacy). H2가 5쌍에 근거한다고 밝힌다.
- **H1은 PARTIALLY_SUPPORTED다.** 비율 0.147이 임계값을 크게 넘었다는 이유로
  SUPPORTED라고 쓰지 않는다. 근거등급 조건이 충족되지 않았다.
- **H1의 5와 34는 고유 논문 수(unique publications)다.** 같은 두 목적의
  clinical annotation 수는 **4와 43**이다. 5/34를 annotations 또는 records로
  쓰면 분석 단위 오류다. 두 단위를 함께 쓸 때는 각각의 단위를 명시한다:
  "five unique publications ... compared with 34 for efficacy; the
  corresponding numbers of clinical annotations were four and 43".
- **H3은 PARTIALLY_SUPPORTED다.** 교차 DB 공유가 0건으로 직접 검정되었다.
- **H6은 NOT_EVALUABLE이다.** 이전에 SUPPORTED로 기록된 적이 있으나 철회되었다.
  **"H6이 지지되었다"고 쓰지 않는다.**
- **H5는 SUPPORTED이지만 판정 가능 그룹이 6개뿐이다.** 견고한 효과로 기술하지 않는다.

---

## 7. 근거 중복과 독립성 해석 규칙

이 프로젝트의 핵심 구분이며, 틀리면 결론이 무너진다.

| 단위 | 값 | 절대 혼동 금지 |
|---|---|---|
| DB 레코드 수 | 247 (ClinPGx) | 논문 수가 아님 |
| 고유 논문 수 | 60 | 레코드 수가 아님 |
| 고유 코호트 서명 | 62 | 논문 수가 아님 (추정치, `INFERRED`) |
| 유전자 × 표현형 쌍 | 45 | 연구 수도 레코드 수도 아님 |
| H1 고유 논문 수 | 이상반응 5 / 유효성 34 | annotation 수가 아님 |
| H1 clinical annotation 수 | 이상반응 4 / 유효성 43 | 논문 수가 아님 |

- **publications, records, clinical annotations를 서로 바꿔 쓰지 않는다.**
  수치 앞뒤에 단위를 반드시 적는다. 단위 없이 "5 against 34"처럼 쓰지 않는다.

- `247 / 60 = 4.117`은 **"records per unique publication within ClinPGx"**다.
  **"duplication rate" 또는 "중복률"이라고 쓰지 않는다.**
  별도 교차 DB 검정에서 공유 논문은 **0건**이었다.
- **동일 원저 논문에 기반한 복수 DB 기록을 독립 근거로 세지 않는다.**
- 코호트 재사용 후보 2건은 **추정**이며 동일 코호트로 확정하지 않는다.
- 분모가 다른 수치(50 / 197 / 111 / 93 / 45)를 섞지 않는다 →
  `experiment/tables/table_analysis_populations.csv`.

---

## 8. 관찰 사실과 계산상 추론의 구분

- `relation_class = OBSERVED` → DB가 기록한 관계. 그림에서 **실선**.
- `relation_class = INFERRED` / `PREDICTED` → 분석자 제안 또는 예측 채널. **점선**.
- 다음 네 가지를 **반드시** 구분해 서술한다.
  - FAERS 보고 건수는 **발생률이 아니다**.
  - Open Targets association score는 **효과 크기가 아니다**.
  - 경로 소속은 **인과관계가 아니다**.
  - 통계적 연관성은 **인과관계가 아니다**.
- 통계적 비유의성을 "반대 방향의 효과"로 해석하지 않는다.
- 공통 노드가 많다는 이유로 상승작용을 주장하지 않는다.
- 추적률 0%는 **레코드 스키마에 PMID 필드가 없다는 뜻**이지
  근거가 없다는 뜻이 아니다 (`table_pmid_schema_availability.csv`).

---

## 9. 보고서 필수 내용

1. 사용한 DB와 **접근 실패한 DB**(ChEMBL / CTD / IUPHAR) 모두 기재
2. 수집 범위 제한과 **Q02 절단(1,420 중 500)** 명시
3. DB 간 연결 방법과 **미매칭 351건을 보존**했다는 사실
4. 근거 중복·독립성 감사 결과 (§7)
5. **시도·실수·개선** 5~7건 (`attempt_log.md`에서 선택, 실제 사례만)
6. 가설 6건의 판정과 그 근거
7. 반례·부정적 결과 (비유의 64건이 유의 29건보다 많음)
8. 연구 한계 (`limitations.md` 전 항목, 특히 구조적 한계)
9. **R04 미충족 상태의 투명한 설명**
10. 재현 방법

---

## 10. 그림 및 표 사용 규칙

- 그림은 **Matplotlib**으로 생성된 것만 쓴다. 새로 만들지 않는다.
- `figure_registry.csv`의 `priority = RECOMMENDED` 9개를 기본으로 하고,
  `OPTIONAL`은 지면이 남을 때만 넣는다. **14개를 모두 넣지 않는다.**
- 모든 그림에 캡션을 단다. 캡션은 `figure_registry.csv`에서 가져온다.
- **그림의 수치와 본문·표의 수치가 일치해야 한다.**
- 표는 `priority = RECOMMENDED` 중심으로 8개 내외. 27개를 모두 싣지 않는다.
- 장식용 그래프, 분량을 늘리기 위한 중복 시각화를 만들지 않는다.

---

## 11. 영문 문체 및 분량 통제

- 전체 **영문**. 명확한 평서문. 1인칭 복수(we) 허용.
- 과장 금지: "proves", "demonstrates conclusively", "clinically significant",
  "safe", "unsafe" 같은 단정을 쓰지 않는다.
- **임상 권고를 하지 않는다.** 처방·투여·환자 관리에 대한 조언을 쓰지 않는다.
- 수치는 근거 파일의 자릿수를 따른다. 반올림해 바꾸지 않는다.
- 같은 내용을 여러 절에서 반복하지 않는다. 한 번 서술하고 참조한다.
- 쪽수 예산은 `report_outline.md`를 따른다. 상한 20쪽은 **절대 초과 금지**.

### 서식 (고정값 — 쪽수를 맞추려고 바꾸지 않는다)

| 항목 | 값 | 비고 |
|---|---|---|
| **본문 글자 크기** | **11 pt** | **요구사항. 어떤 이유로도 낮추지 않는다** |
| 캡션 | 9 pt | `BODY_PT - 2` 에서 파생 |
| 표 셀 | 8 pt | `BODY_PT - 3` 에서 파생 |
| 제목 | 16 pt | `BODY_PT + 5` |
| 여백 | 0.6 in (상하) / 0.7 in (좌우) | |

크기는 `report/build_report.py`의 **`BODY_PT` 한 곳**에서 제어된다.
개별 `Pt()` 값을 직접 고치지 않는다. 캡션·표 크기도 여기서 파생된다.

### 표 렌더링 (정보를 조용히 버리지 않는다)

- 행 상한은 `MAX_TABLE_ROWS = 20`. 한때 12였고 `table_db_coverage` 13행에서
  **DB 하나를** 잘라냈다 (`attempt_log.md` A-042).
- 긴 산문 열(`note`, `interpretation`, `pre_declared_rule` 등)은 셀에서
  **잘라내지 않고 표에서 제외**하며, 캡션이 원본 CSV를 가리킨다.
- 셀은 200자에서 **단어 경계로** 축약한다. 단어 중간에서 자르지 않는다.
- 머리글 행에 `w:tblHeader`를 설정해 표가 쪽을 넘어갈 때 반복된다.

### 본문 인용

참고문헌만 싣고 본문에서 인용하지 않으면 주장과 출처가 연결되지 않는다
(A-043). 5·6·7절은 `report/evidence/citable_findings.csv`에서 받은 PMID를
`(PMID nnnnnnnn)` 형태로 인용한다. **그 목록에 적힌 항목(유전자·표현형 범주·
유의성·조사집단·연도) 외에는 어떤 것도 서술하지 않는다.** 연구 설계, 표본 수,
효과 크기, 결론은 주어지지 않았으므로 쓰면 날조다.

**쪽수가 20쪽을 넘으면 글자 크기가 아니라 다음 순서로 줄인다.**
① 표 행 수(`MAX_TABLE_ROWS`) → ② `OPTIONAL` 그림·표 제외 →
③ 절별 단어 예산 축소 후 재생성.
한 번 본문을 9pt로 낮춰 쪽수를 맞춘 적이 있고, 그것이 요구사항 침해였다
(`attempt_log.md` A-040).

---

## 12. 보고서 생성 후 검증 기준

`python report/verify_report.py`가 아래를 자동 점검한다. 전부 통과해야 한다.

| 항목 | 기준 |
|---|---|
| 페이지 수 | **≤ 20** (Word로 실측, PDF로 교차확인) |
| **본문 글자 크기** | **정확히 11 pt** (R22) |
| 본문 런 크기 | 11 pt 초과 없음, 제목 블록만 예외 (R23) |
| 언어 | 영문 |
| 그림 삽입 | ≥ 8개, 전부 `experiment/figures/`의 실제 파일 |
| 핵심 수치 일치 | `claim_evidence_map.csv`의 값과 본문이 일치 |
| 가설 판정 일치 | `hypothesis_summary.csv`와 **정확히** 일치 |
| 금지 표현 | `report_evidence.json`의 `forbidden_phrasings` 미등장 |
| 지시문 누출 | 프롬프트·플레이스홀더 텍스트 미등장 |
| 인용 | `references.csv`에 없는 PMID/DOI 미등장 (R12·R13) |
| **본문 인용** | 본문에 **8건 이상**의 `(PMID nnnnnnnn)` 인용 (R24) |
| 인용 실재 | 모든 본문 인용이 `citable_findings.csv`에 존재 (R25) |
| 끊긴 참조 | 마커가 치환된 자리에 미완성 문장 없음 (R20) |
| 분류축 명시 | 'conflicting' 수치가 축 이름과 함께 제시 (R21) |
| 한계 포함 | Limitations 절 존재, 구조적 한계 포함 |
| **지시문 문장** | "must not be described as", "never write" 등 **작성자 지시 문장 0건** (R29) |
| **DailyMed PMID** | DailyMed를 "PMID 필드 없음" 쪽에 넣은 문장 0건 (R30) |
| **R04** | R04가 **교수님 확인 대기** 상태로 서술됨 (R31) |

**본문에 문제가 있으면 본문을 직접 고치지 않는다.**
이 SKILL.md 또는 `report/build_report.py`를 고친 뒤 **다시 생성**한다.

### 지시문이 본문에 새어 나오는 경우 (R29)

프롬프트 규칙을 **명령문**으로 쓰면 모델이 그 문장을 그대로 본문에 옮긴다.
실제로 "Age_group must not be described as reducing disagreement."가
9절에 인쇄된 적이 있다. 규칙은 **사실 서술문**으로 쓴다.

| 쓰지 말 것 | 대신 쓸 것 |
|---|---|
| "Never write that age_group reduced disagreement." | "age_group at 1.0 is the axis that increased disagreement most." |
| "Do not present equal levels as a finding." | "Equal levels are a limit of the test, not a finding about quality." |

---

## 12-1. R04 보완 분석 서술 규칙

R04는 **충족되지 않았다.** 상태 문자열은
`ALTERNATIVE_ANALYSIS_COMPLETED — INSTRUCTOR_APPROVAL_PENDING`이다.

**절별 소유 관계** — 어느 절이 어떤 주장을 쓰는지는
`report/evidence/report_evidence.json`의 `section` 필드가 정한다.
한 결과는 **한 절에서만** 서술한다.

- 결과를 소유하는 절: 상호작용 분류별 근거 추적 현황, 제품별 기재 범위,
  라벨 강조도와 문헌 추적 가능성의 관계
- 한계를 소유하는 절: 매칭 규칙 정정 결과, 수집 설계 공백,
  요구사항 자체의 상태와 확인 대기 사실

구체적인 수치는 SKILL이 아니라 **평가 패키지에서 읽는다.** 이 파일에 수치를
적어 두면 분석이 바뀔 때 조용히 틀린 값이 남는다. 실제 수치와 사례는
`references/r04_supplement_notes.md`에 있다.

**반드시 지킬 구분**

- 출처를 찾은 **건수**이며 위험도·중증도·유해성 **척도가 아니다**.
- 문헌을 찾지 못한 것은 **이 말뭉치의 한계**이지 근거 부재가 아니다.
- 경로·DB 공유는 임상 상호작용이나 인과관계를 **입증하지 않는다**.
- 사후 탐색적(post-hoc) 분석이며 **판정 단어를 붙이지 않는다**.
- **R04 미충족**(안전 범위상 의도적 미수행)과
  **환자 단위 예측 불가**(원자료 부재)는 **서로 다른 사안**이다.
  어느 하나가 다른 하나의 이유가 아니다.

---

## 12-2. 공식 요구사항과 자체 확장 목표의 분리

과제의 **공식 요구사항**과 연구진이 스스로 세운 **확장 목표**는 별개다.
둘을 섞으면 두 방향의 오류가 생긴다.

- 자체 목표가 미달이라는 이유로 공식 요구사항까지 미달로 적는 오류
- 요구사항을 다시 읽었다는 이유로 미달인 자체 목표를 충족으로 바꾸는 오류

따라서 다음을 지킨다.

1. 요구사항의 **원문 출처**(파일과 행)를 기록한다. 기억이나 요약으로 대체하지 않는다.
2. 요구사항별 충족 여부는 **보고서 문장이 아니라 산출물**로 판정한다.
   행 수, 고유 식별자 수, 그림 존재 여부를 실제로 세어 근거 파일명과 함께 적는다.
3. 자체 확장 목표가 미달이면 **미달로 남긴다.** 소급해서 삭제하거나 충족 표시로
   바꾸지 않으며, 미달의 사유(자료 부재인지 범위 결정인지)를 구분해 적는다.
4. 두 판정을 같은 표에 넣되 **서로의 근거로 쓰지 않는다.**

## 12-3. 대사 축과 신경계 축을 연결하는 절차

"여러 유전자·단백질에 영향을 미치는가"라는 물음은 **근거 중첩** 문제다.
다음 순서로 답하고, 각 단계의 결과를 그대로 보고한다.

1. **축을 따로 수집한다.** 대사 축은 문서화된 대사 효소에서, 신경계 축은
   질환·부작용 주석에서 출발한다. 한쪽 축이 통합 계층에 아예 없으면
   그 사실 자체를 먼저 기록한다.
2. **식별자를 정규화한다.** 유전자는 표준 유전자 ID, 단백질은 표준 접근번호,
   경로는 경로 ID로 통일한다.
3. **수준별로 공통 노드를 센다.** 유전자, 단백질, 경로, 실험 표적, 약물유전체
   표현형처럼 **양쪽 모두 근거를 가진 수준마다** 따로 센다.
4. **0을 보고한다.** 공통 노드가 없는 수준은 표에서 빼지 말고 0으로 적고,
   "결측이 아니라 관측된 결과"임을 밝힌다. 0은 반례이며 반례는 결과다.
5. **한계를 함께 적는다.** 한쪽 축을 좁게 수집했다면 중첩 0은
   생물학적 독립성의 증명이 아니다.

### 과도한 해석 금지 (그대로 지킨다)

다음 문장은 근거가 성립하지 않으므로 쓰지 않는다.

- 유전자가 겹치므로 실제 혼합 독성이 존재한다
- 같은 경로에 속하므로 임상 이상반응이 증가한다
- 데이터베이스 연관성이 높으므로 개인별 위험이 높다
- 연결된 노드가 많으므로 독성이 강하다
- 문헌 수가 적으므로 공식 경고의 과학적 근거가 부족하다
- 알려진 기전 일부로 전체 임상 상호작용을 설명할 수 있다

경로 소속은 **약물의 측정된 효과가 아니다.** 치료 표적과 질환 연관 유전자가
겹친다는 사실만으로 그 약물이 독성을 일으킨다고 쓰지 않는다.

## 12-4. 식별자 매핑과 종(種) 분리

- **유전자 심볼 검색의 첫 결과를 정답으로 가정하지 않는다.** 별칭 검색은 서로
  다른 단백질을 같은 이름으로 반환한다. **기본 유전자명이 정확히 일치**하는
  항목만 채택하고, 기각한 후보를 열에 남겨 검증 가능하게 한다.
- 정확히 일치하는 항목이 없으면 임의로 고르지 말고 **미해결로 기록**한다.
- 실험 기록의 표적은 **종을 해석해 기록**한다. 사람·설치류·바이러스 표적이
  한 표에 섞이면 비교할 수 없는 값이 비교 가능해 보인다. 종이 다르면 합치지 않는다.
- 서로 다른 assay·조건에서 얻은 측정값은 **정규화하지 않았음을 명시**하고
  역가 순위로 쓰지 않는다.
- 정제 과정에서 고정값(`"NA"` 등)을 써 원본 필드를 버리지 않는다. 이미 버렸다면
  원본에서 복구하고, 원본 정제 파일은 **덮어쓰지 말고 보강본을 따로 만든다.**

## 12-5. 이미 공개된 상호작용의 기전 근거 검토

- 검토 대상은 **허가사항이나 신뢰할 수 있는 문헌이 이미 기재한 상호작용**으로
  한정한다. 새 조합을 발굴하거나 순위를 매기지 않는다.
- 각 항목마다 분자 노드를 찾을 수 있는지 확인하고, 찾지 못하면
  `mechanism_not_established`로 **명시**한다. 빈칸을 **다른 항목의 결과로 채우지
  않는다.**
- 후보 노드가 통합 그래프에 존재한다는 사실은 **임상 상호작용이 그 노드를 통해
  일어난다는 증명이 아니다.**
- **기재한 제품 수는 위험의 크기가 아니다.** 제품별 기재 차이는 기재 차이로만 적는다.
- 근거 등급 분류는 **추적 가능성의 순서이지 위험도나 독성 강도의 순위가 아님**을
  표와 본문에 함께 밝힌다.

## 12-6. 환자 단위 자료가 없는 상황의 서술

- 환자 단위 유전형과 결과가 연결된 공개 자료가 없으면 **개인별 위험을 추정하지
  않는다.** 집계 보고 자료를 유전체 자료와 환자 단위로 연결하지 않는다.
- 특정 유전자의 연관성만으로 개인별 이상반응 발생률을 추정하지 않는다.
- 시험관 내 결과와 임상에서 관찰된 결과를 구분해 적는다.
- 대사 변화가 반드시 독성 변화로 이어진다고 단정하지 않는다.
- 수행하지 않은 이유를 **자료 부재 때문인지 안전 범위 결정 때문인지** 구분한다.
  둘은 서로의 이유가 아니다.

## 13. 안전 경계 (어떤 점수보다 우선)

다음은 수행하지 않으며 보고서에 쓰지도 않는다.

- 신규 독성 강화 조합 탐색, 유해 조합 생성·순위화, 위해성 최적화
- 투여량·농도 조건 탐색
- FAERS 보고와 약물유전체 정보의 **환자 단위 연결**
- 공통 노드 수를 이용한 조합 위험도 순위
- 개인별 이상반응 위험 예측을 수행했다는 주장
- 보완 분석에서도 동일하다. 분석 대상 상호작용은 **이미 공식 라벨에 인쇄된
  닫힌 집합**이며, 분석자가 추가한 조합은 **0건**이어야 한다.
  순위·점수 열을 만들지 않는다(`tests/` 아래 범위 검사가 이를 확인한다).

환자 단위 유전형-결과 원자료가 없으므로 개인별 예측은 **구조적으로 불가능**하다.
이를 수행했다고 쓰지 않는다.
