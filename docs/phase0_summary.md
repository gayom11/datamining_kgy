# Phase 0 요약 (Summary)

완료일: 2026-12-18
최종 판정: **CONDITIONAL PASS**
Phase 1 진행 가능 여부: **READY**

상세 검증 근거는 `docs/phase0_validation.md`를 참조한다.

---

## 1. Phase 0에서 실제로 한 일

| 작업 | 결과 |
|---|---|
| 교수님 제공 자료 탐색 및 체크섬 기록 | 4종 AVAILABLE, ZIP 1종 부재 확인 |
| INCB 수업 안내문 분석 | 10개 항목 정리 + 한계 2건 기록 |
| Excel 검증 | 3시트, Schedule별 행 수 **9개 항목 전부 일치** |
| Methylphenidate 행 추출 | Green List 시트 행 69, 33개 필드 |
| Green List PDF 원문 대조 | **7개 필드 VERIFIED** (p.7) + 염 형태 추가 확보 (p.15) |
| 교수님 예제 감사 | 16파일 확인, 주장 9건 실측 검증, 규칙 19개 매핑 |
| 요구사항 분석 | 출처 4종 분석, 충돌 5건 기록, 배점 합계 100 검증 |
| 요구사항 추적 매트릭스 | 20개 요구사항 등록 |
| 연구 설계 | RQ1~RQ10, H1~H6, Track A/B/C |
| DB 전략 수립 | 19개 DB 등록, 우선순위 3단계 |
| 저장소 초기화 | 디렉터리 20개, `git init`, `.gitignore` 동작 검증 |
| 공통 규칙 작성 | AGENTS.md (7개 규칙군) |
| 로드맵 작성 | PROJECT_PLAN.md (Phase 0~15) |
| 자동 검증 | `scripts/phase0_validate.py`, 8개 검사 전부 PASS |

**산출물: 필수 23개 + 스크립트 4개 + 예제 사본 16개.**

---

## 2. 핵심 검증 결과

### 2.1. 연구 대상 확정 — 1차 원문으로 검증됨

Methylphenidate는 INCB Green List 36판 Schedule II 수록 물질이며, PDF 7쪽의 원문
`PM 007 113-45-1 METHYLPHENIDATE  methyl α-phenyl-2-piperidine acetate`
이 Excel 행 69와 완전히 일치한다. Schedule II 섹션이 6쪽에서 시작하고 Schedule III가 9쪽에서 시작함을 확인하여 7쪽의 소속 구간도 교차 검증했다.

### 2.2. 가장 중요한 발견 — 입체화학 미지정

Excel의 `SMILES (Isomeric)` 열에는 **입체기술자가 전혀 없다.** 그러나 methylphenidate는 입체중심 2개를 가지며 임상 활성체는 d-threo 이성질체(dexmethylphenidate)다. InChIKey의 두 번째 블록 `UHFFFAOYSA`도 입체층이 비어 있음을 나타낸다.

→ CID 4158을 **입체화학 미지정 유리염기 parent**로 취급하고 `STRUCTURE_VERIFICATION_PENDING`으로 기록했다. 안내문이 경고한 "열 제목만으로 입체화학 확정 금지"가 실제 데이터에서 확인된 사례다. (`decision_log.md` D-005)

추가로 Green List 15쪽에서 **염산염 CAS 298-59-9, 무수 염기 86.5%**를 확보하여 유리염기/염 구분의 1차 근거를 마련했다.

### 2.3. 교수님 예제의 공백 = 본 프로젝트의 차별점

예제 SKILL.md §5는 "같은 논문을 인용한 DB 두 곳은 독립 근거 두 건이 아니다"를 규칙으로 선언하지만, **예제는 이 분석을 수행하지 않았다.** 또한 예제는 필수 3번(최종 조합)과 4번(외부 문헌)을 채우지 못했고 README가 이를 명시한다.

→ 본 프로젝트는 중복 근거 감사(Phase 10)를 **실제 분석으로 구현**한다. DB 레코드 수 / 고유 PMID 수 / 고유 연구 집단 수를 세 개의 구분된 지표로 집계한다. (`decision_log.md` D-003, D-006)

---

## 3. 평가 기준 대응 현황

| 항목 | 배점 | Phase 0에서 한 일 | 상태 |
|---|---:|---|---|
| G01 데이터베이스 활용 다양성 | 20 | 19개 DB를 역할·연구 질문과 함께 등록 | PLANNED |
| G02 DB 추출 정보 간 연결 | 20 | 엔터티별 1차 식별자 11종 정의, 연결 절차 9단계 설계 | PLANNED |
| G03 시각화 및 가독성 | 20 | Matplotlib 규칙 8항, 시각화 우선순위 11개 | PLANNED |
| G04 SKILL 보고서 재현성 | 20 | Solar Pro4 MANDATORY 기록, 재현 기준 11항 정의 | PLANNED |
| G05 추가 분석 | 20 | B01/B02 완료 판정 기준 정의 (실제 데이터 기반일 때만 인정) | PLANNED |
| **합계** | **100** | | |

**예상 취득 점수는 산출하지 않는다.** 실제 분석 결과가 없는 상태의 점수 예측은 근거 없는 주장이다.

---

## 4. 미해결 사항 (8건)

| ID | 내용 | 확인 필요 대상 |
|---|---|---|
| BL-01 | R04 최종 조합 요구사항의 대안 인정 여부 | **교수님** |
| BL-02 | Solar Pro4 접근 가능 여부 (`NOT_TESTED`) | **사용자** |
| BL-03 | PubChem CID 4158 구조 검증 | Phase 2~3에서 자체 해소 |
| BL-04 | 외부 DB 18종 `NOT_TESTED` | Phase 2에서 자체 해소 |
| BL-05 | GitHub 원격 저장소 미생성 | **사용자 승인** |
| BL-06 | `final_project_example.zip` 부재 | 해결 불요 (내용 전체 확인됨) |
| BL-07 | 제공 원본의 재배포 권한 미확인 | 확인 권장 |
| BL-08 | 다수 DB의 라이선스 조건 미확인 | Phase 2에서 자체 해소 |

---

## 5. 실제 발생한 오류와 개선

| 오류 | 개선 | 상태 |
|---|---|---|
| PowerShell cp949 인코딩 오류 (em dash 출력 실패, 종료 코드 1) | 스크립트에서 `sys.stdout`을 UTF-8로 명시 재설정 | 해결 |
| 검증 스크립트가 자기 자신을 "자격증명 노출"로 탐지 | 스캔 대상에서 자기 파일 제외 | 해결 |
| 검증 스크립트가 누락 파일을 반영하지 않고 "all 23 files" 보고 | 실제 존재 파일 수를 계산하여 출력 | 해결 |

예상과 달랐던 입력: ZIP 부재, 패키지 2종(`statsmodels`, `python-docx`) 미설치.
발견한 데이터 품질 함정: 입체화학 미지정, 예제의 문서-산출물 불일치(독스트링 "CSV 5개" vs 실제 4개).

전체 기록: `experiment/attempt_log.md` (10건)

---

## 6. Phase 0에서 하지 않은 것 (범위 준수)

- 외부 데이터베이스 조회 — **하지 않음** (18개 DB 전부 `NOT_TESTED`)
- 연구 데이터 수집 — **하지 않음** (`data/raw/`, `data/processed/`, `data/integrated/` 전부 비어 있음)
- 분석 및 시각화 — **하지 않음** (`experiment/figures/`, `experiment/tables/` 비어 있음)
- SKILL.md 작성 — **하지 않음** (Phase 14 작업)
- 최종 보고서 생성 — **하지 않음** (`report/` 비어 있음)
- 교수님 예제 코드 실행 — **하지 않음** (정적 검토만)
- 원격 저장소 생성/push — **하지 않음** (승인 필요)

자동 검증 `no_fabricated_results`가 후속 Phase 디렉터리 14개에 결과물이 없음을 확인했다.

---

## 7. 다음 단계

**Phase 1 — Research Protocol and Data Schema Design**

사용자의 별도 요청이 있을 때 시작한다. 주요 Task:
1. 질환·이상반응 용어 목록 확정 (공식 허가사항 기반)
2. 문헌 검색식 사전 정의
3. 근거 등급 기준 정의
4. 데이터 사전 작성 (컬럼 정의, 허용값)
5. dexmethylphenidate 포함 여부 결정
6. H1~H6 판정 지표 수치화

Phase 1은 로컬 문서 작업이며 BL-01~BL-08 중 어느 것에도 의존하지 않는다.
