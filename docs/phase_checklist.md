# Phase 체크리스트

각 Phase 완료 시 갱신한다. 이전 기록을 삭제하거나 덮어쓰지 않는다.
상태 범주: `PASS` / `CONDITIONAL PASS` / `BLOCKED` / `FAIL` / `PLANNED` / `NOT_TESTED` / `NOT_APPLICABLE`

---

## Phase 0 — Project Initialization and Requirements Analysis

**상태: CONDITIONAL PASS** (2026-12-18)
상세 검증 결과: `docs/phase0_validation.md`

### A. 입력 자료 검증

- [x] 교수님 제공 파일 5개 탐색 — 4종 AVAILABLE, ZIP은 부재(폴더만 존재)
- [x] 각 파일의 경로 및 SHA-256 기록 — `reference/input_manifest.csv`
- [x] 원본 파일 변경 여부 확인 — 읽기 전용 접근, 무변경
- [x] ZIP 내부 파일 목록 확인 — **NOT_APPLICABLE** (ZIP 부재). 해제된 폴더의 파일 16개 확인으로 대체
- [x] 안전한 별도 경로에 예제 압축 해제 — **NOT_APPLICABLE**. 복사로 대체 (`reference/professor_example/`)
- [x] Excel 시트 및 행 수 확인 — 3시트, 197/176/39행
- [x] Methylphenidate 해당 행 확인 — Green List 시트 행 69, 단 1건
- [x] Green List 원본 PDF 대조 — 7개 필드 VERIFIED
- [x] 실제 원문 페이지 기록 — PDF 7쪽 (Schedule II 구간)
- [x] PubChem 구조 검증 미완료 상태의 명확한 기록 — `STRUCTURE_VERIFICATION_PENDING`

### B. 교수님 요구사항 분석

- [x] 정식 과제 공지 반영
- [x] 100점 배점 기준 확인
- [x] 5개 평가 항목 등록 — G01~G05
- [x] 배점 합계 100점 검증 — 20×5=100, YAML에서 자동 검증
- [x] data, experiment, skill, report 요구사항 반영
- [x] 예제 README 실제 확인
- [x] 예제 SKILL.md 실제 확인 — 규칙 19개를 Section별로 매핑
- [x] 예제 실험 기록 확인 — `attempt_log.md` 3건, CSV 실측값 대조
- [x] 보고서 필수 6개 항목 매핑
- [x] 정신질환 및 개인별 부작용 추가 분석 매핑 — B01, B02
- [x] 최종 조합 요구사항의 불확실성 기록 — R04 `REQUIRES_CLARIFICATION`
- [x] 공식 요구사항과 내부 목표 구분 — 20쪽(공식) vs 14~16쪽(내부)

### C. 연구 설계

- [x] Methylphenidate 연구 대상 확정
- [x] 국문 및 영문 연구 제목 작성
- [x] Main Research Question 작성
- [x] H1~H6 연구 가설 작성 — 판정 지표 및 판정 Phase 포함
- [x] 물질 중심 데이터 수집 계획 — Track A
- [x] 질환 중심 데이터 수집 계획 — Track B
- [x] 약물유전체학 및 임상 안전성 데이터 계획 — Track C
- [x] 기존 상호작용 안전성 근거 검토 계획 — Phase 9
- [x] 근거 독립성 및 재현성 분석 계획 — Phase 10
- [x] 교수님 예제와의 차별화 전략 — `docs/example_audit.md` §5.2
- [x] 연구 윤리 및 안전 범위 명시 — `docs/project_scope.md`, 해석 원칙 10개

### D. Git Repository 및 실행 환경

- [x] Git 상태 확인 — 점검 시 저장소 아님
- [x] 기존 작업 및 이력 보존 — 기존 이력 없음, 기존 파일 무변경
- [x] 프로젝트 구조 생성 — 디렉터리 20개
- [x] .gitignore 검증 — 제공 자료 제외 + `input_manifest.csv` 추적 확인
- [x] AGENTS.md 작성
- [x] PROJECT_PLAN.md 작성
- [x] Phase 0~15 포함 여부 확인 — 16개 Phase 전부 기재
- [x] README.md 작성
- [x] 개발 환경의 실제 명령 실행 및 기록 — `docs/environment_check.md`
- [x] 비밀정보 및 재배포 제한 자료 관리 — API Key 없음, 원본 git 제외

### E. Solar Pro4 및 보고서 재현성

- [x] Solar Pro4 사용 필수 명시 — MANDATORY로 기록
- [x] 최종 영문 보고서 요구사항 명시
- [x] 최대 20쪽 명시
- [x] 내부 목표 분량 14~16쪽 명시 — 교수님 지정 분량과 구분
- [x] Matplotlib 시각화 규칙 작성 — `AGENTS.md` Visualization Rules
- [x] SKILL 수정 및 보고서 재생성 규칙 작성
- [x] 핵심 결론 재현 기준 정의 — 11개 항목
- [x] 모델 실행 증빙 계획 정의 — `docs/report_generation_log.md` (Phase 14 생성 예정)
- [ ] Solar Pro4 실제 접근 가능 여부 — **NOT_TESTED**

### F. 실제 산출물 및 완료 상태

- [x] 필수 파일 23개 존재 여부 확인 — 23/23
- [x] 필수 문서의 실질적인 내용 확인 — 전 파일 최소 바이트 기준 통과
- [x] 요구사항 추적 매트릭스 검증 — 20행, 14열
- [x] 실제 시도·실수·개선 기록 — 10건 (실제 오류 1건 포함)
- [x] 미확정 사항 및 Blockers 기록
- [x] 원본 자료 보존 확인 — SHA-256 재검증
- [x] 후속 Phase의 결과를 조작하지 않았는지 확인 — data/raw, figures, tables, report 전부 비어 있음
- [x] Phase 0 범위 준수 확인 — 외부 DB 미조회

---

## Phase 1 — Research Protocol and Data Schema Design

**상태: PLANNED**

- [ ] 질환·이상반응 용어 목록 확정
- [ ] 문헌 검색식 사전 정의
- [ ] 근거 등급 기준 정의
- [ ] 데이터 사전 작성 (컬럼 정의, 허용값)
- [ ] 분석 단위 확정
- [ ] dexmethylphenidate 포함 여부 결정 및 근거 기록
- [ ] 가설 H1~H6별 판정 지표 수치화
- [ ] 모든 연구 질문에 데이터·분석 방법 연결 확인

---

## Phase 2 — Database Feasibility and Pilot Collection

**상태: PLANNED**

- [ ] DB 19종별 실제 API 호출 및 응답 상태 코드 기록
- [ ] 응답 데이터 구조 기록
- [ ] Methylphenidate 관련 실제 확보 가능 레코드 수 확인
- [ ] 기대 식별자의 실제 포함 여부 확인
- [ ] rate limit·인증·라이선스 확인
- [ ] **PubChem CID 4158 구조 독립 검증 (D-005 해소)**
- [ ] 파일럿 데이터를 `data/pilot/`에 저장
- [ ] `config/database_registry.csv`의 `access_status` 전면 갱신
- [ ] 접근 실패 DB를 BLOCKED/SKIPPED로 기록 및 대안 수립

---

## Phase 3~15

**상태: 전부 PLANNED.** 세부 Task·PASS 기준·Blocker·Fallback은 `PROJECT_PLAN.md` 참조.
Phase 0에서 후속 Phase의 작업은 수행하지 않았으며, 산출물도 생성하지 않았다.

| Phase | 상태 | 선행 조건 |
|---:|---|---|
| 3 | PLANNED | Phase 2에서 Track A DB가 OK/PARTIAL |
| 4 | PLANNED | Phase 1 용어 확정 + Phase 2 Track B 확인 |
| 5 | PLANNED | Phase 2에서 ClinPGx·PubMed·DailyMed 확인 |
| 6 | PLANNED | Phase 3·4·5 중 최소 Track A·B 완료 |
| 7 | PLANNED | Phase 6 PASS |
| 8 | PLANNED | Phase 6 PASS |
| 9 | PLANNED | Phase 5 PASS (R04 미확정 상태 유지) |
| 10 | PLANNED | Phase 5·6 PASS |
| 11 | PLANNED | Phase 4·6 PASS |
| 12 | PLANNED | Phase 5·10 PASS |
| 13 | PLANNED | Phase 7~12 중 수행된 것들 |
| 14 | PLANNED | Phase 13 PASS + **Solar Pro4 접근 확인** |
| 15 | PLANNED | Phase 14 PASS + **사용자 승인(원격 저장소)** |
