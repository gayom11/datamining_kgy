# Database Feasibility Report — Phase 2

실행일: 2026-12-18 · 실행 스크립트: `scripts/phase2_feasibility_probe.py`
원시 응답: `data/pilot/probe_DB*.txt` · 결과표: `data/pilot/feasibility_probe.csv`

**이 보고서의 모든 상태값은 실제 HTTP 요청 결과다. 추정값이나 문서상 기대값이 아니다.**

---

## 1. 요약

| 구분 | 수 |
|---|---:|
| 등록 DB | 19 |
| 접근 성공 (`OK` / `VERIFIED_LOCAL`) | **16** |
| 접근 차단 (`BLOCKED`) | **3** |
| 실제 수집까지 완료 (`COLLECTED`) | **14** |

차단 3건 중 REQUIRED는 1건(ChEMBL)이며, 역할을 대체 DB로 이관했다.
`BLOCKED`를 PASS로 계산하지 않았다.

## 2. 접근 성공 DB (16)

| DB | 상태 | 실측 근거 |
|---|---|---|
| DB01 INCB Green List | `VERIFIED_LOCAL` | 로컬 PDF p.7 / Excel 행 69 대조 완료 |
| DB02 PubChem | `OK` 200 | CID 4158 속성 + assaysummary 274행 |
| DB04 UniProt | `OK` 200 | Swiss-Prot 3건 (SLC6A2/3/4) |
| DB05 NCBI Gene | `OK` 200 | esearch/esummary 정상 |
| DB06 Reactome | `OK` 200 | UniProt 매핑 엔드포인트로 21 경로 |
| DB07 ClinPGx | `OK` 200 | **도메인 교체 후** 임상주석 50 + 변이주석 197 |
| DB08 PubMed | `OK` 200 | 6개 검색식, 고유 PMID 1,361 |
| DB09 DailyMed | `OK` 200 | SPL 목록 + 안전성 섹션 66건 |
| DB10 Open Targets | `OK` 200 | GraphQL, 질환 앵커 9개 |
| DB12 dbSNP | `OK` 200 | 변이 40건 |
| DB13 Ensembl | `OK` 200 | **초회 500 → 재시도 성공** |
| DB14 KEGG | `OK` 200 | 식별자만 저장 (재배포 제한 준수) |
| DB15 STRING | `OK` 200 | 260 엣지, 채널 분리 |
| DB16 openFDA FAERS | `OK` 200 | 집계 쿼리만, 58행 |
| DB18 gnomAD | `OK` 200 | 접근 확인. 분석 범위 축소로 미수집 |
| DB19 NCBI BioProject | `OK` 200 | 접근 확인. 대체 방법 사용으로 미수집 |

## 3. 접근 차단 DB (3) — 원인과 대응

### DB03 ChEMBL (REQUIRED) — `BLOCKED`
- **실측**: `/chembl/api/data/*` 전 경로가 **500 / 504**. `www.ebi.ac.uk/chembl/`
  웹페이지는 **200 (607 KB)** 로 정상 → 사이트 장애가 아니라 **API 게이트웨이 장애**.
- 요청 형식(JSON/XML), User-Agent, 엔드포인트(search/exact/root/status)를
  바꿔가며 7회 시도했으나 모두 동일. 재시도 정책(3회, 지수 백오프)도 소진.
- **대응**: 역할(큐레이션된 약리 활성·표적 관계)을 **PubChem BioAssay(DB02)**가 대체.
  274건의 Assay 레코드를 확보해 공백을 메웠다.
- **한계 기록**: ChEMBL의 표준화된 활성값(IC50/Ki 단위 정규화)은 확보하지 못했다.
  PubChem assaysummary는 종(organism)을 제공하지 않아 전 레코드를
  `CONDITION_UNKNOWN`으로 태깅했고, 수치 비교 분석에서 제외했다.

### DB11 CTD (OPTIONAL) — `BLOCKED`
- **실측**: `batchQuery.go`가 **302**를 반환하며 `Location` 헤더가 없음 →
  배치 쿼리가 세션/폼 제출을 요구하는 것으로 판단. format=json/tsv 모두 동일.
- **대응**: 화학–유전자–질환 큐레이션 관계 역할을 Open Targets(DB10)와
  Reactome(DB06)이 부분 대체. **완전 대체는 아니며** CTD 고유의
  curated chemical-gene interaction은 확보하지 못했다.

### DB17 IUPHAR/BPS (OPTIONAL) — `BLOCKED`
- **실측**: `/services/ligands*` 전 경로 **401**. User-Agent 변경 무효.
- **대응**: 인증 요청은 **사용자 승인이 필요한 작업**이므로 수행하지 않았다.
  전문가 큐레이션 표적 관계는 UniProt 기능 주석(DB04)으로 부분 대체.

## 4. 프로브 과정에서 수정한 실제 오류

| ID | 문제 | 원인 | 수정 |
|---|---|---|---|
| F-01 | ClinPGx DNS 실패 | `api.pharmgkb.org`가 더 이상 해석되지 않음 (ClinPGx로 이관) | `api.clinpgx.org/v1/`로 교체 → 200 |
| F-02 | ClinPGx 404 | `limit`/`offset` 파라미터를 API가 거부 | 파라미터 제거, 전량 반환 사용 |
| F-03 | Reactome 404 | `/pathways/low/entity/`는 **내부 dbId 전용**이며 UniProt accession을 받지 않음 | `/data/mapping/UniProt/{acc}/pathways`로 교체 → 21 경로 |
| F-04 | Open Targets 0건 | ADHD를 `EFO_0003888`로 가정했으나 해당 ID 없음 | search API로 조회 → **`MONDO_0007743`** 확인 후 교체 |
| F-05 | STRING 0건 | 다중 식별자 `/network`는 **지정 노드 간 엣지만** 반환 (3개 수송체는 직접 엣지 없음 → 정상적인 0건) | 시드별 단일 조회 + `add_nodes=10` → 260 엣지 |
| F-06 | PubChem SMILES 라벨 오류 | `CanonicalSMILES`/`IsomericSMILES`가 2025년 폐기되어 서버가 `SMILES`/`ConnectivitySMILES`로 **조용히 대체 응답** | 실제 반환 키 기준으로 재라벨 (과학적 주장이 어느 필드인지에 달려 있음) |
| F-07 | ClinPGx 코호트 수 전량 결측 | 키 이름을 `numCases`로 가정했으나 실제는 `studyCases`/`studyControls`, 미보고는 `-1` 센티넬 | 키 교체 + `-1`을 `NOT_REPORTED_IN_SOURCE`로 처리 → 110/111 확보 |

**F-05는 오류가 아니라 정상적인 0건 응답이었다.** 이를 `HTTP_ERROR`로 기록하지 않고
`OK_ZERO_RECORDS`로 구분했다 (`docs/data_dictionary.md` §2).

## 5. 수집 범위 제한 준수

- 모든 쿼리는 사전 선언한 앵커(CID 4158, 3개 수송체, 9개 질환 ID)에서 1-hop으로 제한.
- `MAX_RECORDS_PER_QUERY = 500`. **어떤 DB도 전체 다운로드하지 않았다.**
- KEGG는 재배포 제한을 고려해 **식별자와 경로 ID만** 저장하고 명칭 본문은
  `NAME_NOT_STORED_REDISTRIBUTION_LIMIT`로 표시했다.
- openFDA는 **집계 쿼리만** 사용했고 개별 보고서를 수집하지 않았다.

## 6. 절단(truncation) 고지

PubMed Q02(`methylphenidate AND adverse effect*`)는 전체 **1,420건** 중
상위 **500건**만 수집했다. 이 절단은 `data/raw/clinical_safety/_pubmed_totals.json`과
`table_publication_trend.csv`의 기반 데이터에 반영되어 있으며,
**문헌 총량을 논할 때 이 절단을 고려해야 한다.** 나머지 5개 검색식은 절단되지 않았다.

## 7. Phase 2 판정: **CONDITIONAL PASS**

REQUIRED DB 9개 중 8개 접근 성공, 1개(ChEMBL)는 서버 장애로 차단되었으나
동일 역할의 대체 DB를 확보했다. 미확보 데이터를 확보한 것처럼 기록하지 않았다.
