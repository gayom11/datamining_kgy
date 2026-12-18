# 데이터베이스 활용 및 수집 전략 (Database Plan)

작성일: 2026-12-18
상세 레지스트리: `config/database_registry.csv` (19개 DB 등록)

> **Phase 0 현재 상태:** DB01(INCB, 로컬 파일)을 제외한 **18개 DB 전부 `access_status = NOT_TESTED`**이다. Phase 0에서는 외부 DB에 조회하지 않았다. 공개 DB가 존재한다는 사실만으로 해당 약물의 관련 데이터가 충분히 수록되어 있다고 주장하지 않는다. 실제 수집 가능성은 Phase 2 feasibility 검증에서 판정한다.

---

## 1. 세 가지 수집 트랙

본 프로젝트는 **물질 중심**과 **질환 중심** 수집을 분리하여 수행한 뒤 식별자로 연결한다. 이는 교수님 예제(단일 DB·단일 트랙)와의 핵심 차별점이며, "양쪽에서 독립적으로 모은 근거가 실제로 어디서 만나는가"를 분석 가능하게 한다.

### Track A — Chemical-Centered

Methylphenidate를 출발점으로 한다.

- 수집 데이터: 화학 식별정보, 구조, BioAssay 메타데이터, 약물-표적 관계, 유전자·단백질 식별자, 약리학적 근거, 경로 주석
- DB: INCB, PubChem, ChEMBL, NCBI Gene, UniProt, Reactome, KEGG, IUPHAR/BPS

### Track B — Disease-Centered

신경계 이상반응·신경 질환·정신질환을 출발점으로 한다. **Track A와 독립적으로 수집**한다.

- 수집 데이터: 신경계 이상반응 용어, 질환 식별자, 질환-유전자 연관 근거, 질환-단백질 연관 근거, 임상 안전성 근거, ADHD 관련 연구 근거, 경로 주석
- DB: Open Targets, CTD, NCBI Gene, UniProt, Reactome, KEGG, STRING, DailyMed, PubMed
- **제약:** 질환 및 이상반응 용어를 Phase 0에서 임의 확정하지 않는다. Phase 1에서 공식 허가사항과 사전 정의된 문헌 선정 기준을 근거로 확정한다.

### Track C — Pharmacogenomics and Clinical Safety

개인별 이상반응에 관한 출판된 근거와 공식 안전성 자료를 수집한다.

- DB: ClinPGx, PubMed, dbSNP, Ensembl, DailyMed, openFDA FAERS, 임상 약물유전체 가이드라인
- 선택적: gnomAD, NCBI BioProject, 출판된 체계적 문헌고찰
- **제약:** FAERS와 유전자 변이 자료 사이에 환자 단위 연결 식별자가 존재한다고 가정하지 않는다. 환자 단위 유전자 정보와 임상 결과가 함께 포함된 접근 가능한 원자료가 없으면 개인별 위험 예측을 수행했다고 주장하지 않는다.

---

## 2. DB별 역할 요약

중복 역할로 개수만 늘리지 않기 위해, 각 DB에 **"이 DB가 아니면 답하기 어려운 질문"**을 1개 이상 지정했다.

| DB | 트랙 | 고유 역할 | 필수/선택 |
|---|---|---|---|
| INCB Green List | A | 국제통제 지위와 원문 식별정보 (유일한 1차 원문) | REQUIRED |
| PubChem | A | 화학 식별정보 독립 검증, assay 메타데이터 | REQUIRED |
| ChEMBL | A | 큐레이션된 활성값과 표적 관계 | REQUIRED |
| UniProt | A,B | 단백질 식별자 표준화·기능 주석 | REQUIRED |
| NCBI Gene | A,B | 유전자 식별자 표준화 (양 트랙의 연결 축) | REQUIRED |
| Reactome | A,B | 경로 주석 (양 트랙 교차점) | REQUIRED |
| ClinPGx | C | 변이-표현형 약물유전체 근거와 근거 등급 | REQUIRED |
| PubMed | B,C | 원저 논문 메타데이터 — **중복 근거 감사의 기준축** | REQUIRED |
| DailyMed | B,C | 공식 허가사항 (근거의 규제적 지위) | REQUIRED |
| Open Targets | B | 질환-유전자 연관 근거의 유형별 집계 | REQUIRED |
| CTD | B | 화학물질-유전자-질환 큐레이션 삼중 관계 | OPTIONAL |
| dbSNP | C | 변이 식별자 표준화 | OPTIONAL |
| Ensembl | B,C | Ensembl ↔ NCBI Gene 교차 매핑 | OPTIONAL |
| KEGG | A,B | 대사 경로 보완 (재배포 제한 주의) | OPTIONAL |
| STRING | B | PPI 맥락 (예측/실험 채널 분리 필수) | OPTIONAL |
| openFDA FAERS | C | 이상사례 보고 기술통계 | OPTIONAL |
| IUPHAR/BPS | A | 전문가 큐레이션 표적-리간드 관계 | OPTIONAL |
| gnomAD | C | 변이의 집단별 빈도 맥락 | OPTIONAL |
| NCBI BioProject | C | 연구 집단 중복 확인 보조 | OPTIONAL |

---

## 3. 수집 원칙

1. **DB 전체를 다운로드하지 않는다.** 수집 범위를 코드 상수로 명시적으로 선언한다 (교수님 예제 `collect_aopwiki.py`의 `AOPS = [10, 57, 646]` 방식을 채택).
2. **수집과 분석을 분리한다.** 수집 스크립트가 `data/raw/`에 저장하고, 분석 스크립트는 저장된 파일만 읽는다 → 분석의 오프라인 재현 보장.
3. **행 단위 출처 기록.** 모든 추출 레코드에 `source_db`, `record_id`, `source_url`, `retrieved` 열을 둔다.
4. **검색 결과 0건과 API 오류를 구분한다.** 0건은 데이터, 오류는 실패다.
5. **정상 응답을 캐싱**하여 중복 다운로드를 방지한다. 캐시는 `data/cache/`(git 제외)에 두고, 추출 결과는 커밋한다.
6. **HTTP timeout 설정, 공식 rate limit 준수, 동일 요청 재시도 최대 3회, 지수 백오프.** 인증 실패·권한 부족·명확한 비지원 endpoint는 재시도하지 않고 보류한다.
7. **라이선스·재배포 조건을 수집 전에 확인한다.** 특히 KEGG(재배포 제한)와 ClinPGx(비상업 조건)는 raw 저장 범위를 제한할 수 있다.

---

## 4. 우선순위 (시간 부족 시 축소 규칙)

**Priority 1 — 반드시 확보**
화학 식별정보 / 약리학·표적 근거 / 신경계 이상반응·ADHD 근거 / 약물유전체학 연구 / 공식 임상 안전성 자료 / 다중 DB 연결 결과 / Matplotlib 시각화 / 근거 검증 및 재현성 분석
→ DB01~DB10 (REQUIRED 10종)

**Priority 2 — 가능하면 수행**
추가 질환 DB(CTD), 상세 pathway(KEGG), FAERS 기술통계, 연구 집단별 비교, 민감도 분석, 추가 외부 문헌 검증
→ DB11~DB14, DB16

**Priority 3 — 선택적 확장**
gnomAD 집단별 자료, BioProject, 대규모 PPI 네트워크(STRING), 추가 복잡 통계
→ DB15, DB18, DB19

Priority 1이 충분히 수행되지 않은 상태에서 Priority 3에 시간을 쓰지 않는다. 추가 DB 하나에서 접근 오류가 지속되면 `BLOCKED` 또는 `SKIPPED`로 기록하고 다른 핵심 작업을 진행한다.

---

## 5. Phase 2 feasibility 검증 항목

각 DB에 대해 다음을 **실제로** 확인하고 `config/database_registry.csv`의 `access_status`와 `actual_collection_status`를 갱신한다.

- [ ] 실제 HTTP 응답 수신 여부 및 상태 코드
- [ ] 응답 데이터 구조 (필드명, 중첩 구조)
- [ ] Methylphenidate 또는 대상 질환에 대해 **실제로 확보 가능한 레코드 수**
- [ ] 기대 식별자가 응답에 실제로 포함되는지
- [ ] rate limit 및 인증 요구사항
- [ ] 라이선스·재배포 조건
- [ ] 데이터 부족·접근 실패 시의 대안

`access_status` 범주: `NOT_TESTED` → `OK` / `PARTIAL` / `BLOCKED` / `SKIPPED`.
`NOT_TESTED`나 `BLOCKED`를 성공으로 계산하지 않는다.
