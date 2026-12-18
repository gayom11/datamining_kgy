# Phase 0 검증 결과 (Validation Report)

검증일: 2026-12-18
자동 검증 스크립트: `scripts/phase0_validate.py`
판정 범주: `PASS` / `FAIL` / `BLOCKED` / `NOT_APPLICABLE` / `NOT_TESTED`

> `NOT_TESTED`와 `BLOCKED`를 PASS로 계산하지 않는다.

---

## 1. 필수 산출물 23개 — 존재 및 실질 내용 확인

| # | 파일 | 존재 | 실질 내용 |
|---:|---|---|---|
| 1 | `README.md` | O | O |
| 2 | `AGENTS.md` | O | O |
| 3 | `PROJECT_PLAN.md` | O | O |
| 4 | `requirements.txt` | O | O |
| 5 | `.gitignore` | O | O |
| 6 | `config/project_config.yaml` | O | O (YAML 파싱 검증) |
| 7 | `config/database_registry.csv` | O | O (19행 × 14열) |
| 8 | `reference/input_manifest.csv` | O | O (5행 × 11열) |
| 9 | `data/reference/selected_compound.csv` | O | O (1행 × 33열) |
| 10 | `docs/requirements_analysis.md` | O | O |
| 11 | `docs/requirements_traceability.csv` | O | O (20행 × 14열) |
| 12 | `docs/grading_rubric.md` | O | O |
| 13 | `docs/example_audit.md` | O | O |
| 14 | `docs/incb_source_audit.md` | O | O |
| 15 | `docs/project_scope.md` | O | O |
| 16 | `docs/research_questions.md` | O | O |
| 17 | `docs/database_plan.md` | O | O |
| 18 | `docs/environment_check.md` | O | O |
| 19 | `docs/decision_log.md` | O | O |
| 20 | `docs/phase_checklist.md` | O | O |
| 21 | `docs/phase0_validation.md` | O | O (이 파일) |
| 22 | `docs/phase0_summary.md` | O | O |
| 23 | `experiment/attempt_log.md` | O | O |

**판정: PASS (23/23).** 제목만 존재하는 빈 문서는 없다. 자동 검증은 각 파일이 400바이트(`.gitignore` 200B, `requirements.txt` 300B) 이상인지 확인하여 stub 문서를 걸러낸다.

추가 산출물 (필수 목록 외): `scripts/phase0_build_reference.py`, `scripts/phase0_build_traceability.py`, `scripts/phase0_build_database_registry.py`, `scripts/phase0_validate.py`, `reference/professor_example/` (16파일), `.gitkeep` 14개.

---

## 2. 자동 검증 스크립트 결과

실행: `python scripts/phase0_validate.py` → **종료 코드 0**

| 검사 | 결과 | 내용 |
|---|---|---|
| `required_files_exist` | **PASS** | 23/23 존재 |
| `required_files_substantive` | **PASS** | 전 파일이 stub 임계값 초과 |
| `source_integrity` | **PASS** | 교수님 제공 원본 4종의 SHA-256 재검증, 전부 무변경 |
| `selected_compound` | **PASS** | 7개 필드 일치 + Excel 행 69 재조회 결과 일치 |
| `grading_sum` | **PASS** | 20 × 5 = 100 |
| `traceability` | **PASS** | 요구사항 20개 등록, 배점은 G01~G05에만 부여 |
| `no_fabricated_results` | **PASS** | 후속 Phase 산출 디렉터리 14개에 결과물 없음 |
| `no_secrets` | **PASS** | API Key·자격증명 미발견 |

### 2.1. 검증 스크립트 자체에서 발견한 오류 2건 (수정 완료)

| 오류 | 원인 | 수정 |
|---|---|---|
| `no_secrets`가 자기 자신을 탐지 | 검사 스크립트가 탐지 패턴 문자열(`api_key=` 등)을 보유하므로 자기 파일에서 매칭됨 | 스캔 대상에서 자기 파일을 제외 |
| `required_files_substantive`가 "all 23 files" 보고 (실제 21개만 존재) | 누락 파일을 제외하지 않고 전체 개수를 출력 | 실제 존재 파일 수를 계산하여 출력 |

첫 실행에서 두 오류가 실제로 드러났다. 이는 검증 코드도 검증 대상이어야 함을 보여준다 (`experiment/attempt_log.md` 참조 대상으로 기록).

---

## 3. 입력 자료 검증 (체크리스트 A)

| 항목 | 상태 | 근거 |
|---|---|---|
| 교수님 제공 파일 5개 탐색 | **PASS (조건부)** | 4종 AVAILABLE. `final_project_example.zip`은 **부재**, 해제된 폴더만 존재 |
| 각 파일의 경로 및 SHA-256 기록 | PASS | `reference/input_manifest.csv` |
| 원본 파일 변경 여부 확인 | PASS | 자동 재검증에서 4종 전부 해시 일치 |
| ZIP 내부 파일 목록 확인 | **NOT_APPLICABLE** | ZIP 부재. 해제 폴더의 16파일 목록 확인으로 대체 |
| 안전한 별도 경로에 예제 압축 해제 | **NOT_APPLICABLE** | 해제 대신 `reference/professor_example/`로 복사 (원본 보존) |
| Excel 시트 및 행 수 확인 | PASS | 3시트 / 197·176·39행 |
| Methylphenidate 해당 행 확인 | PASS | `Green List (향정신)` 행 69, 정확히 1건 |
| Green List 원본 PDF 대조 | PASS | 7개 필드 VERIFIED |
| 실제 원문 페이지 기록 | PASS | PDF 7쪽, Schedule II 구간(6~8쪽) 내부 |
| PubChem 구조 검증 미완료 기록 | PASS | `STRUCTURE_VERIFICATION_PENDING` |

**경로 순회·심볼릭 링크 위험 검증:** ZIP 해제를 수행하지 않았으므로 **NOT_APPLICABLE**. 수행했다고 기록하지 않는다.

---

## 4. Methylphenidate 식별정보 대조 (체크리스트 A 상세)

| 필드 | Excel 값 | INCB 원문 (PDF) | 판정 |
|---|---|---|---|
| Drug name | METHYLPHENIDATE | METHYLPHENIDATE (p.7) | **VERIFIED** |
| IDS code | PM 007 | PM 007 (p.7) | **VERIFIED** |
| Schedule | Schedule II | p.7 ∈ Schedule II 섹션 (p.6 시작, p.9부터 III) | **VERIFIED** |
| CAS number | 113-45-1 | 113-45-1 (p.7) | **VERIFIED** |
| Chemical name | methyl α-phenyl-2-piperidine acetate | 동일 (p.7) | **VERIFIED** |
| Original page | 7 | 추출 페이지 7 | **VERIFIED** |
| 기타명 | (공란) | 원문 칸 공란 | **VERIFIED** |
| CAS (염산염) | — | 298-59-9, 86.5% (p.15) | **VERIFIED (PDF 단독)** |
| PubChem CID | 4158 | PDF에 없음 (Excel 전용) | **NOT_TESTED** |
| SMILES / InChI / InChIKey | 기재됨 | PDF에 없음 (Excel 전용) | **NOT_TESTED** |
| 분자식 / 분자량 | C14H19NO2 / 233.31 | PDF에 없음 (Excel 전용) | **NOT_TESTED** |

PubChem 유래 식별자는 **원문 대조 대상이 아니며 아직 독립 검증되지 않았다.** Phase 2/3에서 PubChem 직접 조회로 해소한다 (`docs/decision_log.md` D-005).

---

## 5. 요구사항 분석 검증 (체크리스트 B)

| 항목 | 상태 |
|---|---|
| 정식 과제 공지 반영 | PASS |
| 100점 배점 기준 확인 | PASS |
| 5개 평가 항목 등록 (G01~G05) | PASS |
| 배점 합계 100점 검증 | PASS (자동 검증) |
| data/experiment/skill/report 요구사항 반영 | PASS |
| 예제 README 실제 확인 | PASS |
| 예제 SKILL.md 실제 확인 | PASS (규칙 19개를 Section별 매핑) |
| 예제 실험 기록 확인 | PASS (CSV 실측값 대조로 주장 9건 검증) |
| 보고서 필수 6개 항목 매핑 | PASS |
| 추가 분석 매핑 (B01, B02) | PASS |
| 최종 조합 요구사항의 불확실성 기록 | PASS (R04 = `REQUIRES_CLARIFICATION`) |
| 공식 요구사항과 내부 목표 구분 | PASS (20쪽 공식 / 14~16쪽 내부) |

---

## 6. 연구 설계 검증 (체크리스트 C)

| 항목 | 상태 |
|---|---|
| Methylphenidate 연구 대상 확정 | PASS |
| 국문·영문 연구 제목 | PASS |
| Main Research Question | PASS |
| H1~H6 가설 + 판정 지표 + 판정 Phase | PASS |
| 물질 중심 수집 계획 (Track A) | PASS |
| 질환 중심 수집 계획 (Track B) | PASS |
| 약물유전체학·임상 안전성 계획 (Track C) | PASS |
| 기존 상호작용 안전성 근거 검토 계획 | PASS (Phase 9) |
| 근거 독립성·재현성 분석 계획 | PASS (Phase 10) |
| 예제와의 차별화 전략 | PASS (`example_audit.md` §5.2, 12개 항목) |
| 연구 윤리 및 안전 범위 명시 | PASS (`project_scope.md`, 해석 원칙 10개) |

포함·제외 기준은 **방향만** 정의하고 조작적 정의는 Phase 1로 이월했다. Phase 0에서 질환 용어를 임의 확정하지 않는다는 제약에 따른 의도적 보류다.

---

## 7. Git 및 실행 환경 검증 (체크리스트 D)

| 항목 | 상태 | 내용 |
|---|---|---|
| Git 상태 확인 | PASS | 점검 시 저장소 아님 → `git init` 수행 |
| 기존 작업 및 이력 보존 | PASS | 기존 Git 이력 없음, 기존 파일 무변경 |
| 프로젝트 구조 생성 | PASS | 디렉터리 20개 |
| `.gitignore` 검증 | **PASS** | 아래 §7.1 |
| AGENTS.md 작성 | PASS | |
| PROJECT_PLAN.md 작성 | PASS | |
| Phase 0~15 포함 여부 | PASS | 16개 Phase 전부, 항목 11종 기재 |
| README.md 작성 | PASS | |
| 개발 환경 실제 명령 실행 및 기록 | PASS | `environment_check.md` |
| 비밀정보 및 재배포 제한 자료 관리 | PASS | 자동 검증 `no_secrets` PASS |

### 7.1. `.gitignore` 동작 검증 (`git check-ignore` 실측)

**제외되어야 하는 것 — 전부 IGNORED 확인:**
`INCB_PubChem_대조표.xlsx`, `INCB_Green_List_36th_EN.pdf`, `INCB_Yellow_List_65th_EN.pdf`, `INCB_수업안내.md`, `final_project_example/...`, `reference/professor_example/...`

**추적되어야 하는 것 — 전부 TRACKABLE 확인:**
`reference/input_manifest.csv` ← **핵심 검증 항목** (제외 규칙에 휩쓸리지 않음), `data/reference/selected_compound.csv`, `README.md`, `config/database_registry.csv`

**판정: PASS.** 원본은 제외하되 재식별 매니페스트는 추적된다.

### 7.2. Git 상태

- Repository path: `<PROJECT_ROOT>`
- Current branch: `main` (unborn — **커밋 없음**)
- Remote: **없음** (생성하지 않음 — 사용자 승인 필요 사항)
- 커밋 미수행 사유: `user.name`/`user.email`이 설정되어 있지 않고, Git 전역 설정 변경은 사용자 환경을 바꾸는 작업이므로 승인 없이 수행하지 않았다. `git init`은 요구사항이었으나 초기 커밋은 요구사항에 포함되지 않았다.

---

## 8. Solar Pro4 및 보고서 재현성 검증 (체크리스트 E)

| 항목 | 상태 |
|---|---|
| Solar Pro4 사용 필수 명시 | PASS (MANDATORY로 기록, 권장/선택 아님) |
| 최종 영문 보고서 요구사항 명시 | PASS |
| 최대 20쪽 명시 | PASS |
| 내부 목표 14~16쪽 명시 | PASS (교수님 지정 분량과 구분 표기) |
| Matplotlib 시각화 규칙 작성 | PASS (`AGENTS.md` Visualization Rules 8항) |
| SKILL 수정 및 보고서 재생성 규칙 | PASS |
| 핵심 결론 재현 기준 정의 | PASS (11개 항목, `PROJECT_PLAN.md`) |
| 모델 실행 증빙 계획 정의 | PASS (9개 기록 항목) |
| **Solar Pro4 실제 접근 가능 여부** | **NOT_TESTED** |

OpenCode 실행 파일 존재는 확인했다(`<USER_HOME>\.opencode\bin\opencode.exe`). 모델 접근성 확인은 외부 계정 인증이 필요할 수 있어 승인 없이 수행하지 않았다.

---

## 9. 산출물 및 범위 준수 검증 (체크리스트 F)

| 항목 | 상태 |
|---|---|
| 필수 파일 23개 존재 | PASS |
| 필수 문서의 실질적 내용 | PASS |
| 요구사항 추적 매트릭스 검증 | PASS (20행, ID 누락·중복 없음, 배점 중복 배정 없음) |
| 실제 시도·실수·개선 기록 | PASS (10건, 실제 오류 1건 포함) |
| 미확정 사항 및 Blockers 기록 | PASS (§10) |
| 원본 자료 보존 확인 | PASS (SHA-256 재검증) |
| 후속 Phase 결과 조작 여부 | **PASS** — 14개 디렉터리에 결과물 없음 (자동 검증) |
| Phase 0 범위 준수 | PASS — 외부 DB 미조회, 분석·보고서 미생성 |

---

## 10. 미해결 사항 및 Blockers

| ID | Blocker | Impact | Resolution plan | Phase | 사용자/교수님 확인 필요 |
|---|---|---|---|---|---|
| BL-01 | **R04 최종 조합 요구사항의 대안 인정 여부 미확정** | 필수 요구사항 1개의 충족 여부 불명. 보고서 필수 3번 항목에 영향 | 안전한 대체 분석(기존 상호작용 안전성 근거 평가)을 수행하되 충족 처리하지 않음 | 9 | **교수님 확인 필요** |
| BL-02 | **Solar Pro4 접근 가능 여부 미확인** | Phase 14 진행 불가 시 G04(20점) 전체에 영향 | OpenCode에서 모델 설정 및 인증 확인 | 14 이전 | **사용자 확인 필요** (외부 계정 인증) |
| BL-03 | PubChem CID 4158 구조·입체화학·염 형태 미검증 | 식별자 연결(G02)의 기초. 미해소 시 모든 화학 중심 분석의 전제가 불확실 | PubChem PUG REST 직접 조회 | 2~3 | 불필요 |
| BL-04 | 외부 DB 18종 `NOT_TESTED` | 실제 확보 가능 데이터량 불명 → 전체 분석 범위 미확정 | Phase 2 feasibility 검증 | 2 | 불필요 |
| BL-05 | GitHub 원격 저장소 미생성 | R12(재현성 제출) 미완 | 사용자 승인 후 생성 및 push | 15 | **사용자 승인 필요** |
| BL-06 | `final_project_example.zip` 부재 | 영향 경미 — 해제된 폴더로 내용 전체 확인 완료 | 해결 불요. 사실대로 기록 | — | 불필요 |
| BL-07 | 교수님 제공 원본의 재배포 권한 미확인 | Phase 15에서 로컬 자료에 의존하지 않는 재현 경로 필요 | 매니페스트 기반 재식별 + 공식 URL 안내. 재현 전략 수립 | 15 | 확인 권장 |
| BL-08 | 여러 DB의 라이선스 조건 "확인 필요" 상태 | 수집 데이터의 저장·공개 범위 제한 가능 (특히 KEGG 재배포 제한, ClinPGx 비상업 조건) | Phase 2에서 DB별 이용 조건 확인 후 저장 범위 결정 | 2 | 불필요 |

---

## 11. 연구 범위 및 안전성 준수 검증

Phase 0에서 실제 수행한 작업은 다음으로 한정된다.

- 로컬 제공 파일(Excel, PDF)의 **읽기 전용** 파싱
- 문서 및 설정 파일 작성
- 디렉터리 생성 및 `git init`

수행하지 **않은** 것: 외부 DB 조회, 통제물질 관련 물리적 작업, 조합 탐색, 용량·농도 분석, 환자 단위 데이터 연결, 유해 조합 순위화.

**판정: PASS.** `docs/project_scope.md`의 제외 범위를 위반한 작업이 없다.

---

## 12. Phase 0 최종 판정

### **CONDITIONAL PASS**

**PASS 조건 충족 사항**
- 제공 자료의 실제 확인 및 체크섬 기록 (4종 + ZIP 부재 사실 기록)
- Methylphenidate의 INCB 목록 포함 확인 (Excel 행 69 + PDF 7쪽, 7개 필드 VERIFIED)
- 교수님 예제와 정식 요구사항의 분석 완료 (주장 9건 실측 검증)
- 100점 배점 매핑 완료 (합계 자동 검증)
- 연구 범위 및 안전 기준 확립
- 저장소 초기화 및 `.gitignore` 동작 검증
- AGENTS.md 및 PROJECT_PLAN.md 작성 (Phase 0~15)
- 필수 산출물 23개 검증 완료 (자동 검증 종료 코드 0)
- Solar Pro4 필수 요구사항 반영
- 해결되지 않은 중대한 Phase 0 **실행 오류 없음**

**CONDITIONAL인 이유 (PASS가 아닌 이유)**
1. **BL-01** R04 요구사항의 대안 인정 여부가 미확정이다. 이는 필수 요구사항에 관한 사항이므로 완전 통과로 처리할 수 없다.
2. **BL-02** Solar Pro4 접근 가능 여부가 `NOT_TESTED`다. G04(20점)의 전제 조건이 확인되지 않았다.
3. **BL-06** 제공 자료 5종 중 ZIP 1종이 부재하여 "5개 파일 확인" 항목을 완전 충족으로 볼 수 없다(내용은 전부 확인).
4. **BL-03** 연구 대상의 PubChem 구조 검증이 미완료 상태다.

위 제한 사항은 Phase 1 진행을 불가능하게 하지 않는다. Phase 1(연구 프로토콜·스키마 설계)은 외부 DB나 Solar Pro4에 의존하지 않으므로 독립적으로 수행 가능하다.

> **Phase 0 통과와 전체 기말 프로젝트의 요구사항 충족은 서로 다른 개념이다.** 이 판정은 초기화 작업의 완료를 의미할 뿐, 평가 기준의 충족을 의미하지 않는다.

### Phase 1 진행 가능 여부: **READY**

근거: Phase 1의 모든 Task(용어 확정, 검색식 정의, 데이터 사전 작성, 가설 판정 지표 수치화)는 로컬 문서 작업이며 미해결 Blocker에 의존하지 않는다. BL-03과 BL-04는 Phase 2에서, BL-01과 BL-02는 확인을 받은 뒤 해소한다.
