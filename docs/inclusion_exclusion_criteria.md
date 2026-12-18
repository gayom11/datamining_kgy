# Inclusion / Exclusion Criteria — Phase 1 (확정)

작성: Phase 1 / 2026-12-18
적용: Phase 3~5 수집, Phase 9~12 분석

---

## 1. 연구 대상 물질 범위

### 포함
| 대상 | 근거 | 처리 |
|---|---|---|
| Methylphenidate (유리염기) | INCB Green List PM 007, CAS 113-45-1 (원문 p.7 검증) | 주 분석 대상 |
| Methylphenidate hydrochloride | Green List p.15, CAS 298-59-9 | **염 형태로 구분 기록**. 유리염기와 동일 레코드로 합치지 않음 |
| Dexmethylphenidate (d-threo) | 활성 enantiomer | **별도 엔티티로 수집**하되 주 분석과 분리 |

### Dexmethylphenidate 포함 여부 결정 (Phase 1 확정 사항)

**결정: 수집은 하되, 주 분석 단위에 자동 병합하지 않는다.**

- 근거: Methylphenidate는 입체중심 2개를 가지며 racemic dl-threo 제제와 d-threo 단일
  enantiomer 제제(dexmethylphenidate)는 서로 다른 의약품이다. 교수님 제공 Excel의
  `SMILES (Isomeric)` 열에는 입체기술자가 없고 InChIKey 2블록이 `UHFFFAOYSA`(입체층 공백)이다.
- 처리: `compound_info.csv`의 `stereo_specified` 컬럼으로 구분한다. PGx·이상반응 근거에서
  두 제제가 섞여 있으면 `CONDITION_UNKNOWN`이 아니라 `formulation_mixed`로 표시하고
  enantiomer별 하위 분석은 **데이터가 충분할 때만** 수행한다.

### 제외
- Methylphenidate 이외의 Green List 수록 물질 (연구 대상 변경 금지)
- Yellow List 물질 전체 (Methylphenidate 미수록 확인 완료)
- 유사 구조 각성제(amphetamine 계열) — 비교군으로도 사용하지 않음

---

## 2. 유전자 / 단백질 포함 기준

### 포함
- Methylphenidate의 **문헌·DB에 기록된** 표적: SLC6A3 (DAT), SLC6A2 (NET), SLC6A4,
  및 공식 DB가 기록한 추가 표적
- ADHD 및 관련 정신질환과 **출처가 확인된 연관**을 가진 유전자 (Open Targets 근거 유형 명시)
- 약물유전체학 근거가 보고된 유전자 (ClinPGx 수록 기준)
- `reviewed = Swiss-Prot` 항목 우선

### 제외
- `reviewed = TrEMBL` 단백질 → 핵심 분석 제외, 사유 기록
- 종(organism)이 확인되지 않은 항목 → `CONDITION_UNKNOWN`으로 태깅 후 수치 분석 제외
- 예측 전용 관계(STRING `textmining`/`neighborhood` 단독 채널) → 실험 근거 채널과 분리

---

## 3. 질환 / 이상반응 용어 범위 (확정 목록)

### 3.1 신경계 이상반응 (Track B 핵심)
`headache`, `insomnia`, `seizure`, `tic disorder`, `dyskinesia`, `tremor`,
`dizziness`, `somnolence`, `cerebrovascular accident`, `peripheral vasculopathy`

### 3.2 정신질환 (Bonus B01)
`attention deficit hyperactivity disorder`, `narcolepsy`(허가 적응증),
`psychotic disorder`, `mania`, `anxiety`, `depression`, `aggression`,
`suicidal ideation`, `substance use disorder`

### 3.3 심혈관계 (이상반응 감사용 비교 범주)
`tachycardia`, `hypertension`, `palpitations`, `sudden death`

### 질환 식별자 표준
- Open Targets → EFO / MONDO
- CTD → MeSH
- 라벨/FAERS → MedDRA Preferred Term (PT)
- **서로 다른 체계 간 매핑은 자동 병합하지 않고 `entity_mapping.csv`에 근거와 함께 기록한다.**

### 제외
- ADHD 치료 효과(efficacy) 전용 연구 → 이상반응 분석 집합에서 분리 (`study_focus=efficacy`)
- 동물 전용 신경독성 데이터 → 수집은 하되 인체 결론에 직접 사용하지 않고 `animal_model`로 태깅

---

## 4. 문헌 포함 / 제외 기준

### 포함
| 기준 | 조건 |
|---|---|
| 대상 | Methylphenidate 또는 dexmethylphenidate를 다룬 연구 |
| 주제 | 약물유전체학, 이상반응, 약물동태, 약물상호작용 중 1개 이상 |
| 유형 | 원저(PRIMARY) 우선. 리뷰·가이드라인은 `publication_class`로 구분해 보존 |
| 언어 | 제한 없음 (초록 메타데이터 기준) |
| 연도 | 제한 없음 (출판 동향 분석에 전 기간 필요) |

### 제외
| 제외 사유 | 코드 |
|---|---|
| 대상 약물 불일치 | `EXCL_DRUG_MISMATCH` |
| 주제 범위 밖 | `EXCL_TOPIC_OUT_OF_SCOPE` |
| 초록 없음 → 분류 불가 | `EXCL_NO_ABSTRACT` |
| 중복 PMID | `EXCL_DUPLICATE_PMID` |
| 철회 논문(retracted) | `EXCL_RETRACTED` |

**전문을 확보하지 못한 연구는 제외하지 않는다.** `sample_size=NOT_REPORTED_IN_ABSTRACT`로
태깅하고 **수치 기반 분석에서만** 배제한다. 존재 자체는 근거 집계에 보존한다.

---

## 5. 근거 등급 기준 (Phase 1 정의)

본 연구는 자체 등급을 새로 만들지 않고, **원 DB의 등급을 그대로 보존**하면서
아래 3축으로 재분류한다.

| 축 | 값 | 정의 |
|---|---|---|
| **직접성** | `DIRECT` | 사람 대상에서 해당 결과를 직접 관찰 |
| | `MECHANISTIC` | 기전 설명 (in vitro, 경로 소속, 동물) |
| | `INDIRECT` | 라벨·리뷰의 요약 기재 |
| **독립성** | `INDEPENDENT` | 다른 근거와 PMID·코호트가 겹치지 않음 |
| | `SHARED_PUBLICATION` | 동일 PMID 기반 복수 DB 기록 |
| | `SHARED_COHORT_SUSPECTED` | 동일 연구 집단 재사용 의심 |
| **재현** | `REPLICATED` | 독립 연구 ≥2건이 같은 방향 |
| | `SINGLE_STUDY` | 1건 |
| | `CONFLICTING` | 방향이 엇갈림 |
| | `NOT_EVALUABLE` | 비교 불가 |

### ClinPGx 등급 보존 규칙
`1A/1B/2A/2B/3/4`를 그대로 기록한다. **등급이 높다는 이유만으로 독립 재현되었다고
해석하지 않는다** — 독립성은 `pmid_list` 기반으로 별도 산출한다.

---

## 6. 분석 단위 확정

| 분석 | 단위 | 비고 |
|---|---|---|
| DB 커버리지 | DB별 레코드 1건 | 중복 포함 원시 수치 |
| 근거 독립성 감사 | 고유 PMID 1건 | **DB 레코드 수와 반드시 분리 보고** |
| 코호트 중복 | 고유 `cohort_key` 1건 | 추정치이며 `INFERRED` |
| 질환 연관 | (유전자, 질환, 근거유형) 3중쌍 | |
| PGx 근거 | (변이, 약물, 표현형범주) 3중쌍 | |
| 이상반응 보고 | MedDRA PT별 집계 건수 | **발생률이 아님** |

---

## 7. 안전 범위 제외 항목 (절대 수행하지 않음)

- 신규 독성 강화 조합 탐색, 유해 조합 생성·순위화
- 투여량·농도 조건 탐색, 위해성 최적화
- FAERS 보고와 약물유전체 정보의 **환자 단위 연결**
- 공통 노드 수를 근거로 한 조합 위험도 순위 산출
- 환자 개인별 위험 예측 수행 주장

이 범위는 어떤 평가 점수나 일정보다 우선한다.
