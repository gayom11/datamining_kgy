# 개발 환경 점검 (Environment Check)

점검일: 2026-12-18
점검 방법: 아래 명령을 **실제로 실행**하고 출력을 기록했다.

---

## 1. 실행 명령과 실제 결과

| 항목 | 명령 | 실제 결과 |
|---|---|---|
| Operating system | (세션 환경 정보) | Windows 11 Pro 10.0.26300 (win32) |
| Shell | — | PowerShell 5.1 (주), Bash 병행 가능 |
| Python version | `python --version` | **Python 3.14.5** |
| Python executable | `python -c "import sys; print(sys.executable)"` | `<PYTHON_HOME>\python.exe` |
| pip version | `python -m pip --version` | **pip 26.1.1** (Python 3.14) |
| Git version | `git --version` | **git version 2.54.0.windows.1** |
| Working directory | `Get-Location` | `<PROJECT_ROOT>` |
| Git repository status (점검 시점) | `git rev-parse --is-inside-work-tree` | `fatal: not a git repository` → Phase 0에서 `git init` 수행 |
| Virtual environment | `$env:VIRTUAL_ENV` | 비어 있음 → **venv 미사용, 시스템 Python 사용 중** |
| OpenCode availability | `Get-Command opencode` | **발견됨**: `<USER_HOME>\.opencode\bin\opencode.exe` |
| Current agent model | (세션 환경 정보) | Claude Opus 5 (claude-opus-5) |
| Solar Pro4 availability | — | **NOT_TESTED** (아래 §4 참조) |
| DOCX 처리 환경 | `python-docx` import | **NOT_INSTALLED** |
| PDF 처리 환경 | `pypdf` import | **설치됨 6.18.0** — Phase 0 PDF 검증에 실제 사용 |

### 1.1. 작업 디렉터리에 관한 주의

작업 디렉터리가 **OneDrive 동기화 폴더 내부**(`OneDrive - <ORGANISATION>\<DESKTOP>\`)에 있다. 동기화 중 파일 잠금이나 지연 쓰기가 발생할 수 있으므로, 산출물 검증 시 파일 수정 시각과 체크섬을 확인한다. 경로에 한글과 공백이 포함되어 있어 셸 명령에서 반드시 따옴표로 감싼다.

---

## 2. 설치된 패키지 (실제 확인)

`importlib.metadata.version()`으로 조회한 **실측 버전**이다. 확인하지 않은 버전을 기록하지 않았다.

| 패키지 | 상태 | 버전 | 용도 |
|---|---|---|---|
| pandas | 설치됨 | 3.1.2 | 데이터 처리 (Phase 6~) |
| numpy | 설치됨 | 2.4.6 | 수치 연산 |
| requests | 설치됨 | 2.34.2 | API 수집 (Phase 2~) |
| openpyxl | 설치됨 | 3.1.5 | **Phase 0에서 실제 사용** (Excel 검증) |
| pypdf | 설치됨 | 6.18.0 | **Phase 0에서 실제 사용** (Green List PDF 검증) |
| matplotlib | 설치됨 | 3.10.9 | 시각화 (Phase 7~) |
| networkx | 설치됨 | 3.6.1 | 근거 네트워크 (Phase 8) |
| scipy | 설치됨 | 1.17.1 | 통계 (Phase 10) |
| PyYAML | 설치됨 | 6.0.3 | **Phase 0에서 실제 사용** (config 검증) |
| pytest | 설치됨 | 9.2.0 | 자동 테스트 (Phase 13) |
| scikit-learn | 설치됨 | 1.8.0 | 프로젝트 의존성 아님 (아래 참조) |
| beautifulsoup4 | 설치됨 | 4.14.3 | 프로젝트 의존성 아님 |
| **statsmodels** | **NOT_INSTALLED** | — | Phase 10 다중검정 보정 시 필요 |
| **python-docx** | **NOT_INSTALLED** | — | Phase 14 DOCX 보고서 조립 시 필요 |

### 2.1. 설치하지 않은 이유

`statsmodels`와 `python-docx`는 해당 Phase에 도달할 때 설치한다. Phase 0에서 불필요한 패키지를 선제 설치하지 않는다. `requirements.txt`에는 주석으로 구분 기재했다.

`scikit-learn`과 `beautifulsoup4`는 환경에 존재하지만 **프로젝트 의존성으로 선언하지 않았다.** 현재 계획된 분석 중 ML이나 HTML 스크래핑을 요구하는 것이 없고, 데이터 규모가 뒷받침하지 않는 머신러닝·클러스터링을 강제로 수행하지 않는다는 규칙(`AGENTS.md` Analysis Rules)에 따른다.

---

## 3. Phase 0에서 실제로 실행한 검증 스크립트

| 스크립트 | 목적 | 종료 코드 | 산출물 |
|---|---|---:|---|
| `scripts/phase0_build_reference.py` | 제공 자료 SHA-256 인벤토리 + Methylphenidate 행 추출 | 0 | `reference/input_manifest.csv` (5행), `data/reference/selected_compound.csv` (1행) |
| `scripts/phase0_build_traceability.py` | 요구사항 추적 매트릭스 생성 | 0 | `docs/requirements_traceability.csv` (20행) |
| `scripts/phase0_build_database_registry.py` | DB 레지스트리 생성 | 0 | `config/database_registry.csv` (19행) |

모두 `python -I`(격리 모드) 또는 직접 실행으로 종료 코드 0을 확인했다.

---

## 4. Solar Pro4 접근성 — 미확인

| 확인 항목 | 상태 |
|---|---|
| OpenCode 실행 파일 존재 | **확인됨** (`<USER_HOME>\.opencode\bin\opencode.exe`) |
| OpenCode에서 Solar Pro4 모델 사용 가능 여부 | **NOT_TESTED** |
| Solar Pro4 API 인증 설정 여부 | **NOT_TESTED** |

Phase 0에서는 Solar Pro4로 보고서를 생성하지 않는다. 모델 접근성 확인에는 외부 계정 인증이 필요할 수 있고, 이는 사용자 승인 없이 수행하지 않는 항목이다 (`AGENTS.md` §승인 필요 사항). 따라서 **후속 필수 검증 항목**으로 `docs/blockers`에 해당하는 미확정 사항으로 등록한다 (추적표 `R10`, `G04`).

모델 이름을 확인할 수 없는 경우 Solar Pro4를 사용했다고 기록하지 않는다.

---

## 5. 재현을 위한 환경 요건 정리

```
Python >= 3.14 (검증 환경 3.14.5)
pip install -r requirements.txt
```

Phase 14 도달 시 추가 설치:
```
pip install python-docx statsmodels
```

분석 재현은 네트워크 없이 가능하도록 설계한다(수집과 분석 분리). 수집 스크립트 재실행에만 인터넷이 필요하다.
