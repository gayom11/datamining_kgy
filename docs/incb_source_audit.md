# INCB 원자료 감사 (Phase 0)

검증 수행일: 2026-12-18
검증 도구: `openpyxl` 3.1.5, `pypdf` 6.18.0
원본 파일 수정 여부: **없음** (모두 읽기 전용으로 접근)

---

## 1. 제공 자료 인벤토리

전체 SHA-256 및 크기는 `reference/input_manifest.csv` 참조.

| ID | 파일 | 상태 | 비고 |
|---|---|---|---|
| IN01 | `INCB_수업안내.md` | AVAILABLE | 6,013 bytes |
| IN02 | `INCB_PubChem_대조표.xlsx` | AVAILABLE | 85,225 bytes, 3 시트 |
| IN03 | `INCB_Green_List_36th_EN.pdf` | AVAILABLE | 651,589 bytes, 26쪽 |
| IN04 | `INCB_Yellow_List_65th_EN.pdf` | AVAILABLE | 330,270 bytes |
| IN05 | `final_project_example.zip` | **ARCHIVE_ABSENT** | ZIP 파일 자체는 없음. 이미 압축 해제된 `final_project_example/final_project_example/` 폴더(파일 16개)만 존재 |

**IN05 처리:** ZIP이 없으므로 압축 해제 작업은 수행하지 않았다(수행했다고 기록하지 않는다). 기존 폴더를 `reference/professor_example/`로 **복사**(이동 아님)하여 원본을 보존했고, 복사본 16개 파일을 확인했다. 경로 순회·심볼릭 링크 위험은 ZIP 해제를 하지 않았으므로 해당 없음(NOT_APPLICABLE).

---

## 2. INCB 수업 안내문 분석 (IN01)

| 항목 | 안내문 내용 |
|---|---|
| 연구 대상 선정 조건 | 제공 Excel의 통제물질 목록에서 선정. IDS 코드·Schedule·원문 페이지·PubChem CID·조회일 기록 |
| 연구 목적 | 해독·독성 완화 또는 **약물 상호작용에 따른 이상반응 예방**에 관한 문헌·공개 데이터 기반 가설 수립 |
| 수록 범위 | Yellow 197행(S-I 169, II 10, IV 18), Green 176행(S-I 33, II 65, III 9, IV 69), `출처및방법` 시트 |
| PubChem 연결 방식 | PDF 표 좌표로 IDS/Schedule/물질명/CAS/화학명 추출 후 **PUG REST**로 CID·SMILES·InChI·InChIKey·분자식·분자량 연결. PUG View 전체 주석은 수집하지 않음 |
| CAS 기반 매칭 한계 | CAS 우선 사용하나 **"CAS 기반 연결도 화학적 동일성을 보증하지 않는다"**. 조회 등급(High/Medium/Low)은 조회 경로 표지일 뿐 |
| 염/입체이성질체 구분 | 염·유리염기, 입체이성질체, 동위원소, 혼합물 여부를 학생이 구분해야 함 |
| SMILES 주의 | 입체정보 있는 표현을 우선하나 보장하지 않음. **열 제목만으로 입체화학 확정 금지** |
| `No match`·빈칸 의미 | 이 조회 과정에서 연결 실패했다는 뜻이며 **PubChem 미등록의 증거가 아님** |
| 미확정 구조 연결 | Green PM 017 (4-methylaminorex, CID 92196, cis 미확정), Green PT 002 (THC, CID 16078, 복수 이성질체) — 검증된 1:1 매핑으로 사용 금지 |
| 원문 검증 요구 | clonazolam CAS 오기 등 PDF 원문과 대조 필요. 각주·줄바꿈·오기 잔존 가능 |
| 안전 범위 | 공개 데이터·문헌 분석. 통제물질 구매·합성·취급·투여, 자가실험, **독성을 강화할 조합이나 용량의 탐색·실행을 요구하지 않음**. 계산 후보는 치료제·검증된 해독제가 아님 |

### 반드시 기록할 두 가지 한계

1. **행 수 ≠ 고유 화합물 수.** Yellow List에는 Schedule 간 중복, 식물·혼합물, CPS 통계 보고용 코드(NC 020~NC 065)와 계산 조합(NX 010~NX 040)이 포함된다. NC 020은 농축물 항목과 CPS 보고 행에 함께 나타난다. Schedule III 제제 규정 등 협약 전체를 구조화한 자료가 아니다.
2. **INCB 국제통제 목록 ≠ 대한민국 현행 법정 마약류 목록.** 법적 분류는 국가법령정보센터·식품의약품안전처 최신 자료로 별도 확인해야 한다.

---

## 3. Excel 파일 검증 (IN02)

원본 수정 없음 (`read_only=True`).

### 3.1. 시트 구조

| 시트명 | 데이터 행 | 열 수 |
|---|---:|---:|
| `Yellow List (마약)` | 197 | 18 |
| `Green List (향정신)` | 176 | 18 |
| `출처및방법` | 39 | 2 |

열 이름 (양 목록 공통 18개): `IDS 코드`, `스케줄`, `약물명(일반명/INN)`, `기타명(다른 일반명)`, `CAS Number (INCB 기재)`, `화학명 (INCB 원문)`, `원본 PDF 페이지`, `IUPAC명 (PubChem)`, `분자식`, `분자량`, `SMILES (Isomeric)`, `InChIKey`, `InChI`, `CID`, `PubChem 링크`, `조회 방법 (참고 등급)`, `조회 키`, `검토 사항`

### 3.2. Schedule별 행 수 대조 — **전 항목 일치**

| 목록 | Schedule | 안내문 기대값 | 실측값 | 판정 |
|---|---|---:|---:|---|
| Yellow | I | 169 | 169 | PASS |
| Yellow | II | 10 | 10 | PASS |
| Yellow | IV | 18 | 18 | PASS |
| Yellow | 합계 | 197 | 197 | PASS |
| Green | I | 33 | 33 | PASS |
| Green | II | 65 | 65 | PASS |
| Green | III | 9 | 9 | PASS |
| Green | IV | 69 | 69 | PASS |
| Green | 합계 | 176 | 176 | PASS |

차이 없음. 원인 기록 불필요.

### 3.3. `출처및방법` 시트에서 확인한 추가 메타데이터

- **작성일: 2026-10-31** → 이 날짜를 PubChem 매핑 열의 **원자료 조회일**(`source_retrieval_date`)로 사용한다. 로컬 추출일(2026-12-18)과 별도 필드로 관리하며, 조회일을 현재 날짜로 조작하지 않는다.
- PubChem 매핑률: Yellow 164/197, Green **176/176**
- 조회 키 분포: High(CAS) Yellow 162 / Green 142, Medium(이름) 1/23, Medium(동의어) 1/11, Low 0/0, No match Yellow 33 / **Green 0**
- PubChem API: PUG REST `/compound/name`, `/compound/cid/property`
- `원본 PDF 페이지` 열 주의: "파싱된 INCB 원문 행의 page 값을 그대로 표시. **PDF에 인쇄된 쪽번호와 다를 수 있음**"
- `검토 사항` 열 주의: "공란도 화학적 동일성 검증 완료를 뜻하지 않음"
- 용도 명시: "교육용 코스 자료. 법적·임상적 목적 사용 불가"

### 3.4. Methylphenidate 포함 여부

`Green List (향정신)` 시트에서 `methylphenidate`를 포함하는 행은 **정확히 1건**이며, **Excel 행 번호 69**(헤더 포함 1-based)이다. Yellow List 시트에는 해당 문자열이 없다 → Methylphenidate는 Green List 수록 물질이다.

---

## 4. Green List 원본 PDF 대조 (IN03)

PDF 총 26쪽. `pypdf`로 텍스트 추출 후 대조.

### 4.1. PM 007 행 원문 (PDF 7쪽, 1-based 페이지 인덱스)

```
PM 007 113-45-1 METHYLPHENIDATE  methyl α-phenyl-2-piperidine acetate
```

### 4.2. Excel ↔ PDF 원문 필드 대조

| 필드 | Excel 값 | PDF 원문 값 | 판정 |
|---|---|---|---|
| Drug name | `METHYLPHENIDATE` | `METHYLPHENIDATE` | **VERIFIED** |
| IDS code | `PM 007` | `PM 007` | **VERIFIED** |
| CAS number | `113-45-1` | `113-45-1` | **VERIFIED** |
| Chemical name | `methyl α-phenyl-2-piperidine acetate` | `methyl α-phenyl-2-piperidine acetate` | **VERIFIED** |
| Schedule | `Schedule II` | 7쪽은 "Substances in Schedule II" 구간(6쪽 시작, Schedule III는 9쪽 시작) 내부 | **VERIFIED** |
| Original page | `7` | 추출 페이지 인덱스 7 | **VERIFIED** |
| 기타명 | 공란 | 원문 "Other non-proprietary or trivial names" 칸 공란 | **VERIFIED** |

**Excel에만 존재하고 PDF 원문에 없는 정보(구분 기록):** `CID 4158`, `SMILES`, `InChI`, `InChIKey`, `분자식 C14H19NO2`, `분자량 233.31`, `IUPAC명`, `PubChem 링크`, `조회 방법 High (CAS)`, `조회 키 113-45-1`. 이들은 INCB 원문이 아니라 교수님의 PUG REST 조회 결과이며, Phase 2/3에서 PubChem에 직접 조회하여 독립 검증해야 한다.

### 4.3. Green List 원문에서 추가로 확인한 사항

- **염 형태 (PDF 15쪽, 무수 염기 환산표):** `Methylphenidate Hydrochloride 298-59-9 86.5` → 염산염 CAS는 **298-59-9**, 이론적 무수 염기 함량 86.5%. 즉 INCB PM 007 / Excel CID 4158(CAS 113-45-1)은 **유리염기**이고, 임상에서 유통되는 제형은 대개 염산염이다. 안내문이 요구한 "염/유리염기 구분"의 1차 근거로 확보했다.
- **수입 금지 통보 (PDF 21쪽, 1971 협약 제13조):** Türkiye가 Methylphenidate를 1981-06-30에 통보, Yemen도 통보 목록에 포함. 식별정보 검증과는 무관한 규제 맥락 정보로만 기록한다.
- Green List 36판 변경 사항(1쪽): HHC가 Schedule II에, carisoprodol이 Schedule IV에 신규 편입. Methylphenidate와 무관.

### 4.4. Yellow List (IN04) 확인

판본·구조만 확인했고 Methylphenidate 검색은 수행하지 않았다(Green List 수록 물질이므로 혼동 방지). 안내문의 Yellow List 행 수·Schedule 분포는 Excel에서 전부 일치 검증했다(3.2절). **Methylphenidate는 Yellow List에 포함되지 않는다.**

---

## 5. PubChem 구조 검증 상태 — 미완료

Phase 0에서는 외부 데이터베이스에 **조회하지 않았다**. 따라서:

- `verification_status` = `SOURCE_ROW_VERIFIED;STRUCTURE_VERIFICATION_PENDING`
- PubChem CID 4158의 실제 구조·입체화학·염 형태 일치 여부는 **확인되지 않았다**.

### 5.1. Phase 2/3에서 반드시 해소할 구조 쟁점

Excel의 `SMILES (Isomeric)` 값은 `COC(=O)C(C1CCCCN1)C2=CC=CC=C2`로, **입체기술자(`@`, `/`, `\`)가 하나도 없다**. 그러나 methylphenidate는 아세테이트 α-탄소와 피페리딘 C2에 **입체중심 2개**를 가지며 threo(d/l)·erythro 부분입체이성질체가 존재하고, 임상적으로 유의미한 활성체는 d-threo 이성질체(dexmethylphenidate)이다. InChIKey `DUGOZIWVEXMGBE-UHFFFAOYSA-N`의 두 번째 블록 `UHFFFAOYSA`는 입체층이 비어 있는 표준 InChI의 특징적 값이다.

→ CID 4158은 **입체화학이 지정되지 않은 유리염기 parent**로 취급한다. `검토 사항` 열이 공란이라는 사실은 검증 완료를 의미하지 않는다(3.3절 주의사항). 이 쟁점은 `docs/decision_log.md` D-005 및 요구사항 추적표에 등록했다.

---

## 6. 감사 결론

| 검증 항목 | 상태 |
|---|---|
| 제공 자료 5종 탐색 및 체크섬 기록 | PASS (IN05는 ZIP 부재를 사실대로 기록) |
| 원본 파일 무수정 | PASS |
| Excel 시트·행 수·열 이름 확인 | PASS |
| Schedule별 행 수 안내문 대조 | PASS (9개 항목 전부 일치) |
| Methylphenidate 목록 포함 확인 | PASS (Green List, Excel 행 69) |
| Green List 원본 PDF 대조 | PASS (7개 필드 VERIFIED) |
| PubChem 구조 검증 | **NOT_TESTED** (Phase 2/3 예정) |
