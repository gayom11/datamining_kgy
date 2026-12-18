# 최종 보고서 생성 기록 (Phase 14)

## 1. 생성 모델

| 항목 | 값 |
|---|---|
| 모델 | **Solar Pro4** (`upstage/solar-pro4`) |
| 실행 경로 | OpenCode CLI 1.18.21 (`<USER_HOME>\.opencode\bin\opencode.exe`) |
| 자격증명 | OpenCode `providers list`가 **Upstage(api)** 자격증명 등록을 확인 |
| 추가 결제·권한 요청 | **없음** (기존 인증 환경 사용) |
| 모델 식별 확인 | OpenCode 세션 헤더가 `build · solar-pro4` 출력, 응답 `Solar Pro4 OK.`, exit 0, 4초 |

`opencode models`가 `upstage/solar-pro4`, `upstage/solar-mini4`,
`upstage/solar-mini-4-5` 를 제공 모델로 나열했다.
본 보고서 **본문은 전량 Solar Pro4가 작성**했다. 실행 에이전트(Opus 5)는
프롬프트 구성, 근거 패키지 제공, 조립, 검증만 수행했고 본문 문장을 작성하거나
직접 수정하지 않았다.

## 2. 역할 분리

| 단계 | 수행 주체 | 산출물 |
|---|---|---|
| 근거 패키지 구축 | 분석 파이프라인 (Python) | `report/evidence/*` |
| 절별 프롬프트 구성 | `report/build_report.py` | `report/sections/NN_prompt.txt` |
| **본문 작성** | **Solar Pro4** | `report/sections/<NN>_section.md` |
| DOCX 조립 (그림·표 삽입) | `report/build_report.py` | `report/report.docx` |
| 검증 | `report/verify_report.py` | `experiment/validation/report_verification.csv` |

본문에 문제가 발견되면 **본문을 수정하지 않고** 프롬프트 또는 SKILL을 고친 뒤
해당 절을 재생성했다. 재생성 이력은 `docs/report_generation_runs.csv`에
절 번호, 모델, 종료 코드, 소요 시간, 단어 수, 파일 수정 시각, sha256(16자),
`file_written_this_run` 과 함께 기록된다.
`file_written_this_run` 은 **이번 실행이 실제로 파일을 썼는지**를 기록하며,
이전 실행의 산출물을 현재 결과로 오인하지 않기 위한 장치다.

## 3. 생성 중 발견·수정된 문제

| # | 문제 | 조치 | 기록 |
|---|---|---|---|
| 1 | 프롬프트 라벨 `MUST STATE THIS CAVEAT:` 가 본문에 인쇄됨 | 라벨 문구 교체, 검증 R11 추가 | A-029 |
| 2 | 인라인 `[[fig]]` 마커 미조립 → 그림 5개만 삽입, 괄호 잔존 | 조립기가 단독/인라인/문장끝 3형태 모두 처리 | A-030 |
| 3 | 검증기가 올바른 부정문을 위반으로 오탐 | `affirmative()` 부정 문맥 판별 추가 | A-031 |
| 4 | 참고문헌 절이 1,046행 CSV를 150행씩 순차 Read (13분+ 후 중단) | 후보 34건을 프롬프트에 직접 포함 → 29.6초 | A-033 |
| 5 | 판정 집계 오기 (SUPPORTED 2건으로 서술) | 프롬프트에 실제 집계 주입 | A-034 |
| 6 | 내부 식별자 `[C20]` 가 본문에 누출 | 금지 규칙 13 + 검증기 claim-ID 탐지 | A-035 |
| 7 | `28 logged attempts` 하드코딩이 노후화 | `_n_attempts()` 자동 집계로 교체 | A-035 |
| 8 | PMC/PMID 수정 설명이 미매칭 351건과 잘못 연결됨 | 정확한 설명을 프롬프트에 명시 | A-035 |
| 9 | 표 11개 추가로 22쪽 (상한 초과) | 레이아웃 압축 → 16쪽 | A-036 |
| 11 | 그 압축이 **본문 11pt 요구사항을 침해** (9pt로 낮춤) | 11pt 복원 후 표 8pt로 재조정 → 19쪽. 검증 R22·R23 추가 | A-040 |
| 10 | 동일 45쌍의 'conflicting'이 4와 5로 상충해 보임 | 두 축(replication_status / concordance) 구분을 C23으로 명시 | A-035 |

## 4. 페이지 수 실측

| 항목 | 값 |
|---|---|
| 측정 방법 | 로컬 설치된 **Microsoft Word**로 `Repaginate()` 후 `ComputeStatistics(2)` |
| 측정 페이지 수 | **19쪽** (상한 20쪽) |
| 교차확인 | pypdf로 `report/report.pdf` 19쪽 — Word 측정과 일치 |
| **본문 글자 크기** | **11 pt** (요구사항). 캡션 9pt, 표 셀 8pt |
| PDF 내보내기 | `report/report.pdf` (동일 변환 과정에서 생성) |
| 단어 수 | 약 6,750 |
| 삽입 그림 | 9개 (전부 `experiment/figures/` 의 Matplotlib 산출물) |
| 삽입 표 | 11개 (전부 `experiment/tables/` 의 실제 분석 결과) |

페이지 수는 추정이 아니라 Word가 재조판한 뒤 보고한 값이다.
초기 조립본은 22쪽이었다. 처음에는 본문을 9pt로 낮춰 16쪽을 만들었으나,
**이는 본문 11pt 요구사항 침해였다**(A-040). 본문을 11pt로 복원하고
여백 0.6~0.7in, 그림 폭 5.3in, 표 8pt로 조정해 **19쪽**으로 맞췄다.
본문이나 표를 삭제하지 않았다. 글자 크기는 검증 항목 R22·R23이 고정한다.
