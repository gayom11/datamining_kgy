# 연구 범위 및 안전 기준 (Project Scope and Safety Boundary)

작성일: 2026-12-18
근거: `INCB_수업안내.md` 안전 범위 조항, 정식 기말 프로젝트 공지

> 이 문서의 규칙은 **평가 점수보다 우선한다.** 자동 진행·시간 압박·점수 확보를 이유로 완화하지 않는다.

---

## 1. 연구 대상

Methylphenidate (MPH). INCB Green List, IDS code PM 007, Schedule II, CAS 113-45-1.
Phase 0에서 Excel 행 69 및 Green List PDF 7쪽으로 검증 완료 (`docs/incb_source_audit.md`).
연구 대상을 임의로 다른 물질로 변경하지 않는다.

---

## 2. 포함 범위 (In Scope)

- 공개 화학 및 생물학 데이터베이스의 식별정보, Assay, 표적, 유전자, 단백질, 경로 주석
- 공개 약물유전체학 연구 및 큐레이션 자료
- 기존에 발표된 임상 안전성 연구
- 공식 허가사항(제품 라벨) 및 임상 가이드라인
- 출판된 이상반응 및 **기존에 보고된** 약물 상호작용 근거
- 연구 데이터의 품질·독립성·재현성 평가
- 이상반응 예방에 관한 **후속 연구 질문 및 가설 수립**

---

## 3. 제외 범위 (Out of Scope) — 수행하지 않는다

- 통제물질의 구매, 합성, 제조, 취급, 투여
- 자가실험
- **새로운 독성 강화 조합의 탐색**
- 유해 조합의 생성 및 순위화
- 독성 증가를 목표로 한 농도·용량·투여 조건 분석
- 개인별 위해성 최적화
- 환자별 복용량 및 복약 변경 추천
- 검증되지 않은 치료 효과 주장
- 비공개 환자 정보 수집
- 접근 권한이 없는 데이터 이용

### 3.1. Knowledge Graph의 용도 제한

본 프로젝트의 Knowledge Graph는 **근거 출처를 추적하고 확인된 생물학적 관계를 기록**하기 위한 분석 도구다.
**새로운 유해 조합의 우선순위를 계산하는 도구로 사용하지 않는다.** 공통 노드 수를 조합 위험도 순위 산출에 사용하지 않는다.

### 3.2. 정식 공지의 "최종 조합" 요구사항 처리

정식 공지는 혼합 독성과 최종 조합의 상승작용 설명을 요구하고, INCB 수업 안내문은 독성 강화 조합의 탐색을 범위에서 배제한다. 본 프로젝트는 **기존에 이미 발표된 상호작용의 안전성 근거 평가**를 대안으로 수행하며, 이 대안이 요구사항을 충족하는지는 `REQUIRES_CLARIFICATION`으로 유지한다 (`docs/requirements_analysis.md` Issue 01, 추적표 `R04`). 임의로 충족 처리하거나 미확정 상태를 숨기지 않는다.

---

## 4. 공통 연구 해석 원칙 (Interpretation Principles)

모든 Phase의 분석과 보고서 서술에 적용한다.

1. **Statistical association is not causation.** 통계적 연관성은 인과관계가 아니다.
2. **Shared biological nodes do not establish synergy.** 공통 생물학적 노드는 상승작용을 입증하지 않는다.
3. **Database relationships do not prove a clinical mechanism.** DB에 기록된 관계가 임상 기전을 증명하지 않는다.
4. **FAERS reporting frequency is not incidence.** 이상사례 보고 빈도는 발생률이 아니다.
5. **Multiple database records do not necessarily represent independent evidence.** 복수 DB 레코드가 반드시 독립 근거는 아니다.
6. **Missing evidence is not evidence of absence.** 근거 부재는 부재의 근거가 아니다.
7. **Statistical significance does not guarantee clinical utility.** 통계적 유의성이 임상적 유용성을 보장하지 않는다.
8. **Population-level findings do not establish individual-level prediction.** 집단 수준 결과가 개인 수준 예측을 성립시키지 않는다.
9. **Computational reproducibility and independent scientific replication are different concepts.** 계산 재현성과 독립적 과학 재현은 다른 개념이다.
10. **Hypotheses must not be represented as clinically validated findings.** 가설을 임상 검증된 결과로 표현하지 않는다.

### 4.1. 파생 규칙

- 직접적인 혼합 관측 근거가 없으면 상가(additive)·상승(synergy)·길항(antagonism)을 확정하지 않는다.
- 통계적 비유의성을 반대 방향의 효과와 동일하게 취급하지 않는다.
- 비교할 수 없는 연구는 "평가 불가"로 표시한다.
- 데이터가 부족하면 무리한 메타분석이나 머신러닝을 수행하지 않는다.
- 가설 기각, 불일치, 데이터 부족, 검증 불가도 정당한 연구 결과로 기록한다.
- 연구 가설에 부합하는 결과만 선택하지 않는다. 부정적 결과도 보존한다.

---

## 5. 데이터 윤리 및 개인정보

- FAERS 이상사례 보고와 약물유전체학 유전자 변이 정보를 **환자 단위로 연결하지 않는다.** 두 자료 사이에 환자 단위 연결 식별자가 존재한다고 가정하지 않는다.
- 환자 단위 유전자 정보와 임상 결과가 함께 포함된 접근 가능한 원자료가 없으면, 실제 개인별 위험 예측을 수행했다고 주장하지 않는다.
- API Key, Token, 비밀번호, 개인 식별정보를 저장소에 저장하지 않는다.
- 재배포 권한이 확인되지 않은 자료를 공개하지 않는다. 교수님 제공 원본은 git 추적에서 제외하고, 파일명·체크섬·공식 출처로 재식별 가능성만 유지한다.

---

## 6. 법적 지위에 관한 고지

INCB 국제통제 목록은 **대한민국의 현행 법정 마약류 목록과 동일하지 않다.** 법적 분류는 국가법령정보센터 및 식품의약품안전처 최신 자료로 별도 확인해야 한다.

교수님 제공 Excel의 용도 기재: "교육용 코스 자료. **법적·임상적 목적 사용 불가**".

본 프로젝트의 산출물은 교육 및 연구 목적의 공개 데이터 분석이며, 실제 중독 대응, 처방, 복약 결정 또는 법적 판단에 사용해서는 안 된다.
