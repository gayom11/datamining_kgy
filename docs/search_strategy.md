# Search Strategy — Phase 1 (사전 정의, 확정)

작성: Phase 1 / 2026-12-18
**원칙: 검색식은 수집 실행 전에 확정한다. 결과를 본 뒤 가설에 맞게 수정하지 않는다.**
수정이 필요하면 `docs/decision_log.md`에 사유와 함께 기록하고 버전을 올린다.

---

## 1. 수집 범위 상수 (코드에 선언)

| 상수 | 값 | 목적 |
|---|---|---|
| `COMPOUND` | `methylphenidate` | 대상 물질명 |
| `CID` | `4158` | PubChem 화합물 |
| `MESH_ID` | `D008774` | MeSH Methylphenidate |
| `SEED_TARGETS` | `SLC6A3`, `SLC6A2`, `SLC6A4` | 문헌 확인된 표적 |
| `ADHD_EFO` | `EFO_0003888` | Open Targets 질환 앵커 |
| `MAX_RECORDS_PER_QUERY` | `500` | **DB 전체 다운로드 방지** |
| `HTTP_TIMEOUT` | `30` s | |
| `MAX_RETRIES` | `3` (지수 백오프) | |
| `NO_RETRY_STATUS` | `401, 403, 404` | |

**DB 전체를 내려받지 않는다.** 모든 쿼리는 위 앵커에서 1-hop 범위로 제한한다.

---

## 2. PubMed 검색식 (DB08)

| Query ID | 검색식 | 목적 |
|---|---|---|
| `Q01` | `methylphenidate[tiab] AND (pharmacogenomic*[tiab] OR pharmacogenetic*[tiab])` | PGx 근거 (RQ5) |
| `Q02` | `methylphenidate[tiab] AND (adverse effect*[tiab] OR adverse event*[tiab] OR side effect*[tiab])` | 이상반응 (RQ5) |
| `Q03` | `methylphenidate[tiab] AND (drug interaction*[tiab] OR coadministration[tiab])` | 상호작용 (RQ9) |
| `Q04` | `methylphenidate[tiab] AND (SLC6A3[tiab] OR DAT1[tiab] OR dopamine transporter[tiab])` | 표적 근거 (RQ2) |
| `Q05` | `methylphenidate[tiab] AND (seizure[tiab] OR tic[tiab] OR psychosis[tiab] OR insomnia[tiab])` | 신경·정신 이상반응 (RQ3) |
| `Q06` | `methylphenidate[tiab] AND pharmacokinetic*[tiab] AND (CES1[tiab] OR carboxylesterase[tiab])` | 대사 (RQ6) |

- 실행: E-utilities `esearch` → `esummary`/`efetch`(XML) → `study_metadata.csv`
- 각 쿼리 `retmax=500`. 초과 시 전체 건수(`count`)만 기록하고 상위 500건만 수집하며
  **이 절단 사실을 결과에 명시한다.**
- `publication_class`는 PubMed `PublicationType`에서 직접 파생한다(추정 금지).

## 3. ClinPGx 쿼리 (DB07)

**엔드포인트 정정 (Phase 2 실측): `api.pharmgkb.org`는 DNS 해석 실패 →
공식 후속 도메인 `https://api.clinpgx.org/v1/` 사용.**

| Query | 경로 |
|---|---|
| 약물 앵커 | `/v1/data/chemical?name=methylphenidate&view=base` |
| 임상 주석 | `/v1/data/clinicalAnnotation?relatedChemicals.accessionId=<PAxxxx>&view=max` |
| 변이 주석 | `/v1/data/variantAnnotation?relatedChemicals.accessionId=<PAxxxx>&view=max` |
| 라벨 주석 | `/v1/data/label?relatedChemicals.accessionId=<PAxxxx>&view=base` |

- **재배포 제한 가능** → raw는 `data/raw/pharmacogenomics/`에 두되 Git 추적 여부를
  Phase 13에서 라이선스 확인 후 결정한다.
- `pmid_list`를 반드시 추출한다. 중복 근거 감사의 입력이다.

## 4. Open Targets GraphQL (DB10)

- 엔드포인트: `https://api.platform.opentargets.org/api/v4/graphql`
- 타깃 앵커: `SLC6A3 = ENSG00000142319`, `SLC6A2 = ENSG00000103546`, `SLC6A4 = ENSG00000108576`
- 질환 앵커: ADHD `EFO_0003888`
- 수집: `associatedDiseases` (size ≤ 50) + `datatypeId`/`datasourceId`별 근거 유형
- **`score`는 근거 집계값이며 효과 크기가 아니다.** 컬럼 주석으로 명시한다.

## 5. 기타 DB 쿼리 범위

| DB | 쿼리 | 범위 제한 |
|---|---|---|
| PubChem (DB02) | `/compound/cid/4158/property/...`, `/compound/cid/4158/assaysummary/JSON`, PUG View | 단일 CID |
| UniProt (DB04) | `/uniprotkb/search?query=gene:<sym> AND organism_id:9606 AND reviewed:true` | 확보 표적만 |
| NCBI Gene (DB05) | `esearch db=gene` + `esummary` | 확보 심볼만 |
| Reactome (DB06) | `/ContentService/data/pathways/low/entity/<UniProt>/allForms` | 확보 단백질만 |
| DailyMed (DB09) | `/services/v2/spls.json?drug_name=methylphenidate` → SetID별 섹션 | MPH 제품만 |
| dbSNP (DB12) | `esummary db=snp` | 확보 rsID만 |
| Ensembl (DB13) | `/lookup/symbol/homo_sapiens/<sym>` | 매핑 목적만 |
| KEGG (DB14) | `/find/drug/methylphenidate`, `/get/<drug_id>` | **식별자·요약만 저장(재배포 제한)** |
| STRING (DB15) | `/api/json/network?identifiers=<syms>&species=9606` | 확보 표적만, 채널 분리 |
| openFDA (DB16) | `count=patient.reaction.reactionmeddrapt.exact` | **집계 쿼리만**, 개별 보고 미수집 |
| gnomAD (DB18) | GraphQL `variant(variantId:...)` | 확보 변이만 |
| BioProject (DB19) | `esearch db=bioproject` | 코호트 중복 확인용 |

## 6. 접근 불가 DB와 대체 (Phase 2 실측 결과)

| DB | 상태 | 원인 | 대체 |
|---|---|---|---|
| ChEMBL (DB03, REQUIRED) | `BLOCKED` | API 게이트웨이 **504/500** (웹사이트는 정상) | **PubChem BioAssay(DB02)로 큐레이션 활성 역할 대체** + 실행 중 재시도 |
| CTD (DB11, OPTIONAL) | `BLOCKED` | `302` 리다이렉트(Location 헤더 없음) — 배치 쿼리가 세션 요구 | Open Targets + Reactome으로 화학-유전자-질환 역할 부분 대체 |
| IUPHAR/BPS (DB17, OPTIONAL) | `BLOCKED` | `401` (서비스가 인증 요구) | PubChem + UniProt 기능 주석으로 대체. **인증 요청은 사용자 승인 필요 → 수행 안 함** |

**차단된 DB를 수집했다고 기록하지 않는다. `BLOCKED`는 PASS로 계산하지 않는다.**

## 7. 재시도 정책

- 재시도 대상: `429`, `500`, `502`, `503`, `504`, 타임아웃
- 재시도 금지: `401`, `403`, `404` → 즉시 `BLOCKED` 기록
- 최대 3회, 백오프 2s → 4s → 8s
- **재시도 소진 후에도 실패하면 빈 데이터셋을 "완성된 수집"으로 보고하지 않는다.**

## 8. 조회일 기록

모든 행에 `retrieved` = 실제 HTTP 요청 성공일을 기록한다.
교수님 Excel 유래 값은 `source_retrieval_date = 2026-10-31`을 별도 보존하며
로컬 추출일과 합치지 않는다.
