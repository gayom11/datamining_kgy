# 시도·실수·개선 기록 (Attempt Log)

보고서의 "시도·실수·개선" 표(필수 5번)는 이 파일에서 가져온다.
**실제로 수행한 시도만 기록한다.** 오류가 없었으면 "오류 없음"으로 기록한다. 보고서에 넣을 오류 사례를 만들기 위해 가상의 실패나 수정 내용을 생성하지 않는다.

| ID | Phase | Attempt | Expected Result | Actual Result | Problem | Lesson Learned | Improvement | Verification | Status |
|---|---|---|---|---|---|---|---|---|---|
| A-001 | 0 | 작업 디렉터리에서 교수님 제공 자료 5종 탐색 | 5종 모두 존재 | 4종 존재. `final_project_example.zip`은 **없고** 이미 압축 해제된 폴더만 존재 | ZIP 부재로 "안전한 압축 해제" 검증 절차를 수행할 수 없음 | 입력 자료의 존재를 가정하지 말고 실제 형태를 확인해야 한다. 없는 파일을 처리했다고 기록하면 안 된다 | ZIP 해제 대신 기존 폴더를 `reference/professor_example/`로 **복사**(이동 아님)하여 원본 보존. 매니페스트에 `ARCHIVE_ABSENT_EXTRACTED_TREE_PRESENT`로 정직하게 기록 | 복사본 파일 16개 확인. 원본 폴더 무변경 확인 | 완료 |
| A-002 | 0 | Excel의 Schedule별 행 수를 안내문 기대값(Yellow 197/169/10/18, Green 176/33/65/9/69)과 대조 | 일치 | 9개 항목 **전부 일치** | 오류 없음 | 제공 자료의 내부 일관성이 확인되어 후속 식별정보를 신뢰할 근거가 됨 | 불필요 | `openpyxl`로 실측, `docs/incb_source_audit.md` §3.2에 기록 | 완료 |
| A-003 | 0 | Excel `출처및방법` 시트를 PowerShell 콘솔로 출력 | 한글 텍스트 정상 출력 | `UnicodeEncodeError: 'cp949' codec can't encode character '\u2014'` (em dash) — 종료 코드 1 | Windows 콘솔 기본 인코딩(cp949)이 유니코드 문자를 처리하지 못함. `$env:PYTHONIOENCODING="utf-8"` 설정도 자식 프로세스에 적용되지 않음 | Windows 환경에서 한글·유니코드를 다루는 스크립트는 콘솔 출력에 의존하면 안 된다 | 스크립트에서 `sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')`로 명시 재설정하고, 결과를 UTF-8 파일로 저장해 읽는 방식으로 전환. Phase 0 산출 스크립트 전부에 동일 패턴 적용 | 재실행 종료 코드 0, 한글·em dash 정상 출력 확인 | 완료 |
| A-004 | 0 | Green List PDF에서 Methylphenidate 행을 찾아 Excel과 대조 | PDF 7쪽에서 PM 007 행 확인 | PDF 7쪽에서 `PM 007 113-45-1 METHYLPHENIDATE  methyl α-phenyl-2-piperidine acetate` 확인. Drug name·IDS·CAS·화학명·Schedule·쪽번호 **7개 필드 일치** | 오류 없음 | 2차 자료(Excel)를 1차 원문(PDF)으로 검증하는 절차가 실제로 작동함 | 불필요 | `pypdf`로 26쪽 전수 검색. Schedule II 섹션이 6쪽에서 시작하고 Schedule III가 9쪽에서 시작함을 확인하여 7쪽이 Schedule II 구간임을 교차 검증 | 완료 |
| A-005 | 0 | Excel의 `SMILES (Isomeric)` 열이 입체화학을 담고 있는지 확인 | 입체기술자 포함 | `COC(=O)C(C1CCCCN1)C2=CC=CC=C2` — **입체기술자 전무**. InChIKey 2블록이 `UHFFFAOYSA`(입체층 공백) | 열 제목이 "Isomeric"이지만 실제로는 입체화학이 지정되지 않음. methylphenidate는 입체중심 2개를 가지며 활성체는 d-threo | **열 제목을 데이터의 성질로 믿으면 안 된다.** 안내문이 명시적으로 경고한 함정을 실제로 확인함. `검토 사항` 열이 공란이라는 사실도 검증 완료를 뜻하지 않음 | CID 4158을 `STRUCTURE_VERIFICATION_PENDING` / 입체화학 미지정 유리염기 parent로 분류. `docs/decision_log.md` D-005로 등록하고 Phase 2/3 해소 과제로 추적 | `selected_compound.csv`의 `verification_status` 및 `verification_note`에 기록 | 완료 |
| A-006 | 0 | Green List PDF에서 염 형태 정보 확인 | 미확인 | PDF 15쪽 무수 염기 환산표에서 `Methylphenidate Hydrochloride 298-59-9 86.5` 확인 | 오류 없음 (예상 밖 수확) | 안내문이 요구한 "염/유리염기 구분"의 1차 근거를 원문에서 직접 확보. INCB PM 007(CAS 113-45-1)은 유리염기이고 임상 유통 형태는 염산염 | `config/project_config.yaml`과 `selected_compound.csv`에 `cas_hydrochloride` 필드를 별도로 추가 | PDF 15쪽 원문 인용 보존 | 완료 |
| A-007 | 0 | 교수님 예제 README의 한계 주장(동점·단일 DB·미수행 항목)을 실제 산출물과 대조 | 주장과 산출물 일치 | 9개 주장 **전부 사실 확인**. 특히 `table_stressor_pairs.csv` 21행이 모두 `shared_nodes = 6`으로 동점 | 오류 없음 | 예제는 실패와 미수행을 숨기지 않고 정직하게 기록하는 모범을 보여줌. 특히 SKILL.md §5의 "같은 논문 = 독립 근거 아님" 규칙은 **선언만 되고 분석으로 수행되지 않았다** | 이 공백(중복 근거 감사)을 본 프로젝트 Phase 10의 실제 분석으로 구현하기로 결정 (`decision_log.md` D-003, D-006) | `docs/example_audit.md` §4에 주장별 검증 결과 기록 | 완료 |
| A-008 | 0 | 예제 `collect_aopwiki.py` 독스트링과 실제 산출 CSV 수 대조 | 일치 | 독스트링은 "CSV 5개", 실제 `data/`의 CSV는 **4개** | 경미한 문서-산출물 불일치 | 문서의 서술과 실제 산출물은 반드시 대조해야 한다. 교수님 예제조차 예외가 아니다 | 본 프로젝트의 Phase 13 검증 항목에 "문서 서술 ↔ 실제 산출물 개수 대조"를 포함 | `docs/example_audit.md` §1.1에 기록 | 완료 |
| A-009 | 0 | 향후 사용할 라이브러리 13종의 설치 상태 실측 | 전부 설치됨 | 11종 설치됨, **`statsmodels`와 `python-docx` 미설치** | 미설치 패키지를 설치된 것처럼 `requirements.txt`에 적으면 재현 시 실패 | 확인하지 않은 패키지 버전을 기록하면 안 된다 | `requirements.txt`를 "검증 설치됨"과 "미설치(주석)"으로 구분 기재. Phase 0에서 불필요한 선제 설치는 하지 않음 | `importlib.metadata.version()`으로 실측, `docs/environment_check.md` §2에 기록 | 완료 |
| A-011 | 0 | Phase 0 자동 검증 스크립트 첫 실행 | 8개 검사 통과 | 2건 FAIL: (1) `no_secrets`가 **자기 자신**을 자격증명 노출로 탐지, (2) `required_files_substantive`가 누락 파일 2개를 무시하고 "all 23 files" 보고 | 검증 코드 자체에 결함이 있었음. 특히 (2)는 **누락이 있는데도 PASS 메시지를 출력**해 허위 통과를 만들 수 있었음 | 검증 코드도 검증 대상이다. "PASS"라는 출력만 보고 통과로 판단하면 안 된다 | (1) 스캔 대상에서 자기 파일 제외 (2) 실제 존재 파일 수를 계산해 출력 | 수정 후 재실행하여 두 항목 정상 동작 확인 | 완료 |
| A-012 | 0 | 수정 후 재실행 | 전부 PASS | `no_secrets`가 이번엔 `docs/phase0_validation.md`를 탐지 — 문서가 탐지 패턴(`api_key=`)을 **설명을 위해 인용**했기 때문 | 단순 부분문자열 탐지는 문서의 패턴 언급과 실제 자격증명을 구분하지 못함 | 보안 검사는 오탐이 잦으면 무시되기 시작하므로, 탐지 정확도가 곧 유용성이다 | 정규식으로 교체: 키 이름 뒤에 **실제 자격증명처럼 생긴 값**(12자 이상 `[A-Za-z0-9_\-.]`)이 올 때만 탐지 | 재실행 결과 8/8 PASS, 종료 코드 0 | 완료 |
| A-013 | 0 | 검증이 **허위 통과(vacuous pass)**가 아닌지 음성 대조 실험 | 가짜 자격증명을 심으면 탐지되어야 함 | `tests/`에 자격증명 형태의 가짜 문자열(키 이름 + 20자 예시 값)을 담은 파일을 생성하자 `no_secrets`가 FAIL로 탐지. 동시에 `no_fabricated_results`도 해당 파일을 탐지 | 오류 없음 | **PASS가 나왔다는 사실만으로는 검사가 작동한다는 증거가 아니다.** 일부러 실패시켜 봐야 확인된다 | 음성 대조 절차를 Phase 13 검증 방법론에 포함하기로 결정 | 프로브 파일 제거 후 재실행 8/8 PASS 복귀 확인 | 완료 |
| A-010 | 0 | 프롬프트가 제시한 `datamining_mph_pgx/` 하위 폴더 생성 검토 | 생성 | **생성하지 않기로 결정** | 중첩 생성 시 교수님 제공 원본 5종을 하위로 이동해야 하는데, 이는 "원본 자료를 수정·삭제하지 않는다" 규칙과 충돌 | 지시의 문자적 이행이 상위 제약을 위반할 수 있다. 프롬프트도 "프로젝트 이름이 별도로 지정되지 않았다면"이라는 조건을 달았다 | 현재 디렉터리를 저장소 루트로 사용하고, `datamining_mph_pgx`는 `config/project_config.yaml`의 `project.name`으로만 기록. 근거를 `decision_log.md` D-012에 기록 | 원본 5종이 루트에 그대로 존재함을 확인 | 완료 |

---

## Phase 0 요약

- 수행한 시도: 13건
- 실제 발생한 오류: 4건 (A-003 cp949 인코딩, A-011 검증 스크립트 결함 2건, A-012 보안 검사 오탐) — 전부 해결 완료
- 예상과 달랐던 입력: 2건 (A-001 ZIP 부재, A-009 패키지 2종 미설치)
- 데이터 품질 함정 발견: 2건 (A-005 입체화학 미지정, A-008 문서-산출물 불일치)
- 예상 밖 수확: 1건 (A-006 염 형태 1차 근거)
- 검증 방법론 개선: 1건 (A-013 음성 대조로 허위 통과 여부 확인 — Phase 13에 반영 예정)

| A-014 | 2 | 19개 DB에 실제 HTTP 프로브 1회씩 전송 | 대부분 접근 가능 | 13/18 OK. ChEMBL 타임아웃, ClinPGx DNS 실패, CTD 302, Ensembl 500, IUPHAR 401 | 문서상 "공개 API"가 실제 접근 가능을 뜻하지 않음 | 수집 코드를 쓰기 전에 실제 호출로 접근성을 확인해야 한다. 가정으로 스키마를 설계하면 전부 다시 써야 한다 | 실패 5건을 엔드포인트·헤더·파라미터를 바꿔가며 재진단 | `data/pilot/feasibility_probe.csv` + 원시 응답 18개 저장 | 완료 |
| A-015 | 2 | ClinPGx `api.pharmgkb.org` 호출 | 200 | `getaddrinfo failed` — **DNS 해석 실패** | PharmGKB가 ClinPGx로 이관되며 API 도메인이 변경됨 | 레지스트리에 적어둔 URL도 시점에 따라 무효가 된다. DNS 실패와 HTTP 오류를 구분해 기록해야 원인이 보인다 | `https://api.clinpgx.org/v1/`로 교체 | 200, 임상주석 50건 + 변이주석 197건 확보 | 완료 |
| A-016 | 2 | ClinPGx에 `limit`/`offset` 페이지네이션 적용 | 분할 수신 | 전 요청 **404** | 해당 API가 이 파라미터를 지원하지 않음 | 404를 "데이터 없음"으로 오해하면 수집 전체를 포기하게 된다. 파라미터를 하나씩 제거해 원인을 분리해야 한다 | 파라미터 제거 후 전량 반환 방식 사용 | 200, 1.1 MB 수신 | 완료 |
| A-017 | 3 | Reactome `/pathways/low/entity/{UniProt}/allForms` 호출 | 경로 목록 | **404** (3개 변형 모두) | 이 엔드포인트는 Reactome 내부 dbId 전용이며 UniProt accession을 받지 않음 | 식별자 체계가 맞아야 엔드포인트가 동작한다. 404가 곧 "데이터 없음"은 아니다 | `/data/mapping/UniProt/{acc}/pathways`로 교체 | 21개 경로 확보. `Dopamine clearance from the synaptic cleft` 포함 | 완료 |
| A-018 | 3 | PubChem에 `CanonicalSMILES`,`IsomericSMILES` 요청 | 두 필드 수신 | 서버가 **조용히** `SMILES`,`ConnectivitySMILES`로 대체 응답 (2025년 폐기) | 요청한 필드명과 받은 필드명이 달랐는데 200이라 눈치채기 어려움. 내 매핑 코드는 둘 다 `SMILES_Canonical`로 접어버림 | **과학적 주장이 "어느 필드가 입체정보를 담는가"에 달려 있을 때 필드명을 접으면 주장이 무너진다** | 실제 반환 키 기준으로 재라벨: `SMILES`→`SMILES_Isomeric`(입체 보유 필드), `ConnectivitySMILES`→`SMILES_Connectivity` | 두 필드가 **완전히 동일**하고 입체기술자 전무임을 확인 → D-005를 전사 오류가 아닌 실제 사실로 확정 | 완료 |
| A-019 | 4 | Open Targets에 ADHD를 `EFO_0003888`로 조회 | 연관 유전자 | **0건** (depression, nervous system disease도 0건) | 가정한 EFO ID가 플랫폼에 존재하지 않음 | 식별자를 기억이나 관례로 가정하면 안 된다. 보너스 B01 전체가 이 ID에 걸려 있었다 | search API로 실제 조회 → ADHD = **`MONDO_0007743`** 확인 후 9개 앵커 전면 교체 | 1,460행 확보, 9개 앵커 전부 응답 | 완료 |
| A-020 | 4 | STRING에 3개 수송체를 `%0d`로 묶어 network 조회 | PPI 엣지 | `[]` (200) | 다중 식별자 `/network`는 **지정 노드 사이의 엣지만** 반환. 세 paralog 간 직접 엣지가 없어 정상적인 0건 | **0건 응답과 오류를 구분해야 한다.** 이를 실패로 처리했다면 STRING을 근거 없이 BLOCKED로 기록할 뻔했다 | 시드별 단일 조회 + `add_nodes=10`으로 이웃 확장 | 260 엣지 확보, 실험/예측 채널 분리 | 완료 |
| A-021 | 5 | ClinPGx `studyParameters`에서 `numCases`/`numSubjects` 추출 | 코호트 크기 | **110건 전부 결측**으로 기록됨 | 실제 키는 `studyCases`/`studyControls`이고 미보고는 `null`이 아니라 **`-1` 센티넬** | 키 이름을 가정하면 데이터가 조용히 사라진다. 결측률이 100%로 나오면 그 자체를 의심해야 한다 — H2·H5가 이 값에 의존하고 있었다 | 키 교체 + `-1`을 `NOT_REPORTED_IN_SOURCE`로 변환. `studyTypes`도 추가 | **110/111 확보** (1~879, 중앙값 165). 설계 분포도 확보 | 완료 |
| A-022 | 5 | 보정된 스크립트 재실행 | 정상 종료 | `AttributeError: 'str' object has no attribute 'get'` | `studyTypes`는 ontology 객체 리스트가 아니라 **평문 문자열 리스트** | 같은 API 안에서도 필드마다 자료형이 다르다. 한 필드의 구조를 다른 필드에 일반화하면 안 된다 | `isinstance(s, dict)` 분기 추가 | 종료 코드 0, 설계 분포 확보 | 완료 |
| A-023 | 6 | evidence_master에 통합 후 DB 커버리지 그림 생성 | 전체 DB 표시 | **8개 DB만** 표시됨 | PubMed·NCBI Gene·dbSNP·openFDA·INCB 레코드를 master에 넣지 않아 기여가 0으로 보임 | 통합 테이블의 누락은 "데이터 없음"이 아니라 "집계 누락"으로 나타난다. DB 다양성 평가(20점)가 실제보다 낮게 보였다 | 문헌·유전자·변이·FAERS·식별자 레코드를 master에 추가 | **13개 DB**, 3,886행으로 증가 | 완료 |
| A-024 | 7 | DB 커버리지 막대그래프 1차 생성 | 가독성 확보 | 제목과 주석 텍스트가 겹치고, Open Targets가 1,460으로 지배해 나머지가 0처럼 보임 | 선형 축에서 3자릿수 차이를 한 그림에 담을 수 없음 | 가독성은 분량보다 우선한다 (AGENTS.md) | 로그 축 전환 + 범례를 축 바깥으로 이동 + 제목 여백 확보 | 13개 DB 전부 수치 판독 가능 | 완료 |
| A-025 | 13 | 자격증명 노출 검사 실행 | 0건 | **1건 FAIL** — `pubmed_Q05_0.xml`에 `TOKEN=69c4...` | PubMed 초록 본문에 포함된 **제3자 논문 텍스트**이지 우리 비밀정보가 아님 | 해당 경로를 스캔에서 제외하는 "쉬운 수정"을 택하면, 실제 유출이 `data/raw/`에 생겨도 영원히 탐지되지 않는다 | 제외하지 않고 **출처를 구분**: 프로젝트 작성 파일 매치는 FAIL(D12), 외부 수신 payload 매치는 INFO(D13)로 분리 보고 | 18/18 PASS, 외부 매치 1건은 정보성으로 가시화 유지 | 완료 |
| A-026 | 13 | H6(근거 수준 차이) 지표 1차 구현 | 측정값 | 임상안전성 **100%** vs 기전 **0%** | 내가 "임상안전성=DIRECT, 기전=NOT_DIRECT"로 **정의**해버려 결과가 구조적으로 100:0으로 고정됨 — 측정이 아니라 동어반복 | **가설을 반증할 수 없는 지표는 지표가 아니다.** SUPPORTED가 나왔다고 넘어갔으면 거짓 결론이 보고서에 들어갔을 것 | "명시된 원저 논문으로 추적 가능한 비율"이라는 **반증 가능한 실측 지표**로 전면 교체 | 기전 28.5% vs 임상안전성 0.0%. **가설 예상과 반대 방향**이지만 실측값 그대로 보고 | 완료 |
| A-027 | 13 | H1 판정 | SUPPORTED 예상 | **PARTIALLY_SUPPORTED** | 수량 조건(0.147<0.5)은 크게 충족했으나 근거등급 조건(L_ae < L_eff) 미충족 — 양쪽 모두 Level 3 | 사전 선언한 연언 조건을 결과를 본 뒤 완화하면 안 된다 | 상향 반올림을 막는 테스트(`test_h1_conjunction_is_not_rounded_up`)를 추가해 코드로 고정 | pytest 16/16 통과 | 완료 |
| A-028 | 12 | H5 층화 분석 | 축별 불일치율 비교 | ancestry 축이 최대 감소(0.833→0.583)를 보임 | 그러나 ancestry **결측률이 86%** — 내가 Phase 1에 선언한 "결측>50%면 NOT_EVALUABLE" 게이트에 해당 | 가장 좋아 보이는 결과가 자기 기준에 걸릴 때 기준을 적용하는 것이 기준의 존재 이유다 | ancestry 축을 판정에서 제외. 남은 study_design 축(0.667)으로 SUPPORTED 판정하되 **판정 가능 그룹 6개뿐**임을 한계로 명시 | `table_h5_stratification.csv`에 게이트 적용 전후 모두 기록 | 완료 |

**다음 Phase로 이월되는 과제**
- R04 요구사항 해석 → **교수님 확인 필요** (Phase 9에서 대안 분석 수행, 충족 처리 안 함)
- Solar Pro4 접근성 → **Phase 14 전 사용자 확인 필요**
- GitHub 원격 저장소 → **사용자 승인 필요**
- ChEMBL API 장애 → 복구 시 Phase 3 재실행으로 활성값 보강 가능
- D-005 (CID 4158 구조 검증) → **Phase 3에서 해소 완료** (A-018)

---

## A-029 — 프롬프트 라벨이 보고서 본문에 누출

- **Phase**: 14
- **일시**: 2026-12-18
- **증상**: Solar Pro4가 생성한 10절 본문에 `MUST STATE THIS CAVEAT:` 라는
  프롬프트 지시 라벨이 그대로 인쇄되었다.
- **원인**: 주의사항을 전달하는 프롬프트 줄이 그 자체로 문장처럼 읽혀,
  모델이 라벨까지 본문에 복사했다.
- **조치**: `report/build_report.py`의 해당 라벨을
  `(qualify this in your own words, never copy this line's wording or any label: …)`
  로 교체했다. 본문을 직접 수정하지 않고 프롬프트를 고친 뒤 재생성했다.
  `report/verify_report.py` R11이 이 누출을 자동 탐지한다.
- **상태**: RESOLVED

## A-030 — 인라인 그림 마커가 조립되지 않아 그림 5개만 삽입

- **Phase**: 14
- **일시**: 2026-12-18
- **증상**: 검증 R03 실패(그림 5개, 기준 8개 이상). 동시에 R11에서 `[[`, `]]`가
  본문에 남아 있는 것이 탐지되었다.
- **원인**: 조립기가 `[[fig_x]]` 마커를 **한 줄 전체인 경우에만** 처리했다.
  모델은 "Figure [[fig_database_coverage]] summarises ..." 처럼 문장 안에도
  마커를 넣었고, 이 경우 그림이 삽입되지 않은 채 괄호가 본문에 남았다.
- **조치**: 조립기를 재작성해 두 형태를 모두 처리한다. 전체 절을 미리 훑어
  첫 등장 순서로 그림 번호를 부여하고, 인라인 마커는 `Figure N` 상호참조로
  치환하며, 각 그림은 첫 언급 위치에 **한 번만** 삽입한다
  (5절은 같은 그림을 3회 언급한다).
- **상태**: RESOLVED

## A-031 — 검증기가 올바른 문장을 위반으로 오탐

- **Phase**: 14
- **일시**: 2026-12-18
- **증상**: R07("duplication rate"), R08("incidence rate")이 FAIL로 보고되었다.
- **원인**: 단순 부분문자열 검색이었다. 실제 본문은 전부 **부정형**이었다
  ("it is **not** a verified cross-database duplication rate",
  "These counts are **not** incidence rates"). 이는 SKILL §7·§8이
  **요구하는** 표현이므로, 검증기가 정답을 오류로 판정한 것이다.
- **조치**: `affirmative()` 헬퍼를 추가해 선행 70자 안에 `not` / `never` /
  `rather than` 가 없는 **긍정 용법만** 위반으로 센다. 또한 R11의 대문자
  라벨(`SECTION `, `VALUE:` 등)은 대소문자를 구분해 검사하도록 바꿨다.
  산문의 "Section 7"은 누출이 아니기 때문이다.
- **교훈**: 금지어 검사는 부정문을 구분하지 못하면 올바른 면책 문장을
  억제하는 방향으로 작동한다. 검증기의 오탐을 본문 수정으로 "해결"했다면
  필요한 한정 표현을 지웠을 것이다.
- **상태**: RESOLVED

## A-032 — 문서에 로컬 절대경로와 계정·소속 정보 노출

- **Phase**: 15
- **일시**: 2026-12-18
- **증상**: 제출 점검 결과 `docs/environment_check.md`,
  `docs/phase0_validation.md`, `docs/report_generation_runs.csv`에
  Windows 사용자명과 대학명이 포함된 절대경로가 남아 있었다.
- **원인**: Phase 0 환경 점검이 `sys.executable`과 작업 디렉터리를
  그대로 기록했고, 생성 로그는 OpenCode stderr를 그대로 저장했다.
- **조치**: `scripts/sanitize_paths.py`를 작성해 문서·로그의 절대경로를
  `<PROJECT_ROOT>`, `<USER_HOME>`, `<PYTHON_HOME>`, `OneDrive - <ORGANISATION>`,
  `<DESKTOP>` 로 치환했다. 분석 산출물은 건드리지 않는다.
  잔존 노출 탐지도 같은 스크립트가 수행한다.
  `__pycache__`는 이미 `.gitignore` 대상이라 제출되지 않는다.
- **비고**: 치환 문자열 자체에 `OneDrive - `가 들어가 탐지기가 자기 출력을
  계속 위반으로 보고했다. 탐지 시 플레이스홀더를 먼저 제거하도록 고쳤다.
- **상태**: RESOLVED

## A-033 — 참고문헌 절 생성이 CSV 순차 읽기로 13분 이상 지연

- **Phase**: 14
- **일시**: 2026-12-18
- **증상**: 11절(References) 생성이 600초를 넘겨 백그라운드로 전환되었고,
  13분 경과 시점에도 완료되지 않았다.
- **진단** (지시된 멈춤 대응 절차대로 수행): `Get-Process opencode` 결과
  프로세스는 생존(PID 24612, CPU 누적 7.2초, WS 283 MB)이었고, stdout 로그는
  `Read report/evidence/references.csv [offset=155] … [offset=908]` 처럼
  150행 단위 순차 읽기를 반복하고 있었다. CPU가 낮으므로 연산 교착이 아니라
  **API 왕복 반복에 따른 지연**으로 판정했다.
- **원인**: 프롬프트가 1,046행짜리 `references.csv`를 모델에게 직접 읽게 했다.
- **조치**: 이 작업이 생성한 opencode 프로세스만 종료한 뒤,
  `build_report.py`가 `cite_priority == PRIMARY_ANALYSED` 행을 연도 역순으로
  34건까지 추려 **프롬프트에 직접 포함**하도록 변경했다. 모델에게는
  "이 절에서는 어떤 파일도 읽지 말 것"을 지시했다.
- **결과**: 29.6초 만에 완료, 인용 34건 전부 `references.csv`에 실재
  (검증 R12/R13/R14 통과).
- **상태**: RESOLVED

## A-034 — 가설 판정 집계 오기

- **Phase**: 14
- **일시**: 2026-12-18
- **증상**: 초기 10절 본문이 "two are SUPPORTED, three PARTIALLY_SUPPORTED,
  and one NOT_EVALUABLE" 로 서술했다. 실제는 SUPPORTED 3, PARTIALLY 2,
  NOT_EVALUABLE 1 이다. 개별 가설 판정은 모두 정확했으나 합계만 틀렸다.
- **원인**: 프롬프트가 가설별 판정은 제공했지만 **집계값은 주지 않아**
  모델이 직접 세다가 틀렸다.
- **조치**: 9·10절 프롬프트에 `THE TALLY IS: …` 로 실제 집계를 주입하고,
  검증기 R06이 "N are SUPPORTED" 형태의 서술을 실제 집계와 대조하도록 했다.
- **상태**: RESOLVED

## A-035 — 내부 식별자 누출, 노후 수치, 수정 내역 오설명

- **Phase**: 14
- **일시**: 2026-12-18
- **증상**: 8절 본문에서 세 가지가 동시에 확인되었다.
  1. 내부 주장 식별자 `[C20]` 이 본문에 인쇄되었다.
  2. "28 logged attempts" 로 서술되었으나 실제 기록은 32건이다.
  3. PMC/PMID 수정이 "미매칭 351건을 흡수하지 않고 보존했다"는 식으로
     서술되었다. 두 사안은 **무관**하다. 351건은 식별자 매핑 결과이고,
     PMC/PMID 수정은 ClinPGx `crossReferences` 파싱 오류였다.
- **원인**: (1) 금지 규칙 부재. (2) `phase14_build_evidence_package.py`가
  건수를 상수 `28`로 박아 두어 Phase 14·15 항목 추가 후 노후화되었다.
  (3) 프롬프트가 "PMC-versus-PMID identifier fix" 라는 **제목만** 주고
  내용을 주지 않아 모델이 인접한 수치로 빈칸을 메웠다.
- **조치**:
  1. 프롬프트 규칙 13(괄호 식별자 금지) 추가, 검증기가
     `\[(C\d{2}|C-H\d)\]` 패턴을 누출로 탐지.
  2. `_n_attempts()`가 attempt_log의 `A-0\d\d`를 집계하도록 교체.
  3. PMC/PMID 수정의 정확한 경위(크로스레퍼런스 접두 일치 오류, 60건 중
     18건이 PMC 접근번호, 정확한 PMID가 같은 배열에 이미 존재하여 추가
     네트워크 호출 없이 수정, H4 커버리지 33%→53%, DOI 197/197)를
     프롬프트에 명시하고 "351건과 연결하지 말 것"을 지시.
  4. 동일 45쌍의 'conflicting'이 4(replication_status)와 5(concordance)로
     달라 모순처럼 읽히는 문제는 주장 C23으로 두 축을 명시하고,
     검증기 R21이 두 축 이름의 본문 등장을 확인한다.
- **교훈**: 프롬프트에 **제목만 주고 내용을 주지 않으면** 모델이 주변 수치로
  빈칸을 메운다. 날조를 막으려면 요구 항목마다 검증된 서술을 함께 준다.
- **상태**: RESOLVED

## A-036 — 표 11개 삽입으로 페이지 상한 초과

- **Phase**: 14
- **일시**: 2026-12-18
- **증상**: 실제 표를 11개 삽입하자 Word 실측 페이지 수가 16쪽에서
  **22쪽**으로 늘어 20쪽 상한을 초과했다(검증 R01 FAIL).
- **원인**: 그림 9개(폭 6.2in)와 표 11개가 더해졌는데 본문 10pt·여백 0.8/0.9in
  설정이 그대로였다.
- **조치**: 검증된 본문이나 표를 **삭제하지 않고** 조립기의 조판만 압축했다.
  본문 9pt, 문단 간격 3pt, 여백 0.6/0.7in, 제목 단계별 축소,
  그림 폭 5.3in, 표 7pt. 결과 **16쪽**(내부 목표 14~16쪽 범위 내).
- **판단 근거**: 상한 초과의 해결책으로 가장 먼저 검토되는 것은 내용 삭제이나,
  20쪽은 조판으로 충족 가능했으므로 근거를 줄일 이유가 없었다.
- **상태**: RESOLVED

## A-037 — 5절 재생성이 20분 초과로 완료되지 않음

- **Phase**: 14
- **일시**: 2026-12-18
- **증상**: 소절 제목 지시를 추가한 뒤 5절 재생성이 20분 넘게 끝나지 않았다.
  같은 절의 직전 실행들은 각각 95.6초, 25.3초, 7.7초였다.
- **진단**: 프로세스 생존(CPU 누적 3.5초) — 연산 교착이 아니라 응답 대기.
  `05_section.md`의 수정 시각은 직전 실행 시점(16:32)에 머물러 있어
  **이번 실행은 파일을 쓰지 않았음**을 확인했다.
  (`file_written_this_run` 필드가 이 판정의 근거다.)
- **조치**: 이 작업이 생성한 opencode 프로세스만 종료하고 **직전 생성본을
  유지**했다. 직전 5절은 필요한 수치를 모두 담고 있고(두 분류축 구분 포함),
  문제였던 마커 배치는 모델 출력이 아니라 **조립기 수정으로 이미 해결**되어
  재생성이 필수가 아니었다.
- **남은 영향**: 5절에만 `### 5.1` 형태의 소절 제목이 없다. 내용 누락은 없다.
  재시도는 제한 횟수(2회) 내에서 중단했다.
- **상태**: ACCEPTED_LIMITATION

## A-038 — 보고서 본문 수치의 독립 대조에서 자체 기억 오류 확인

- **Phase**: 14
- **일시**: 2026-12-18
- **증상**: 생성된 7절의 "median 164"를 오류(165)로 의심했다.
- **확인**: `experiment/tables/table_cohort_sizes.csv`의 `median`은 **164**,
  `report/evidence/report_evidence.json`의 `phase12.cohort_size_median`도
  **164**였다. 보고서가 맞고 검토자의 기억이 틀렸다.
- **마찬가지로** 5절의 "4 conflicting"(5.2)과 "5 conflicting"(5.5)도 상충이
  아니라 서로 다른 분류축(`replication_status` / `concordance`)이었으며
  둘 다 45로 합산된다. 날조가 아니었다.
- **교훈**: 본문 검토 시 의심 수치는 반드시 저장된 산출물과 대조한다.
  기억에 근거해 "수정"했다면 올바른 값을 틀린 값으로 바꿨을 것이다.
  다만 독자에게 모순으로 읽히는 문제는 실재하므로 축 이름을 명시하도록
  주장 C23을 추가했다(A-035).
- **상태**: NO_CHANGE_NEEDED (서술 명확화만 수행)

## A-039 — INFO 상태 검사를 PASS로 집계

- **Phase**: 13 / 15
- **일시**: 2026-12-18
- **증상**: `phase13_validate.py`가 "checks: 22 PASS=22 FAIL=0" 을 출력했고,
  이 수치가 README, `final_scientific_audit.md`, 주장 C21, 보고서 9절,
  최종 완료 보고에 "22/22 PASS" 로 전파되었다.
  실제 CSV는 **21 PASS + 1 INFO(D13) + 0 FAIL** 이다.
- **원인**: 요약줄이 `passed = len(checks) - len(fails)` 로 계산했다.
  D13은 외부 다운로드 페이로드 안의 자격증명 형태 문자열을 보고하는
  **의도적 INFO 검사**(A-025/D-022)로, PASS도 FAIL도 아니다.
  뺄셈 방식은 PASS·FAIL 이외의 상태를 전부 PASS로 흡수한다.
- **발견 경위**: GitHub push 후 **원격 클론만으로 재현을 확인**하는 과정에서
  클론의 CSV가 21 PASS로 집계되어 로컬 출력과 어긋난 것을 발견했다.
  (클론은 `data/cache/`가 제외되어 D13의 적중 수가 2에서 1로 줄 뿐,
  상태 자체는 양쪽 모두 INFO다.)
- **조치**: 요약을 PASS / FAIL / INFO 세 상태로 분리 집계하고 INFO 항목을
  명시 출력하도록 수정했다. 전파된 표기를 README, 감사 문서, 주장 C21에서
  정정하고 9절을 재생성했다.
- **교훈**: AGENTS.md는 "NOT_TESTED나 BLOCKED를 PASS로 계산하지 않는다"고
  규정한다. INFO는 그 목록에 없었지만 같은 종류의 오류였다.
  집계는 뺄셈이 아니라 상태별로 센다.
- **상태**: RESOLVED
