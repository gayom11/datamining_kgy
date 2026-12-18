# Data Dictionary — Phase 1 (확정)

작성: Phase 1 / 2026-12-18
적용 범위: `data/processed/*.csv`, `data/integrated/*.csv`

이 문서는 Phase 3~5 수집 스크립트와 Phase 6 통합 스크립트가 생성하는 모든 컬럼을
사전에 정의한다. **스크립트가 이 정의와 다른 컬럼을 쓰면 Phase 13 검증에서 FAIL로 처리한다.**

---

## 1. 공통 출처 컬럼 (모든 데이터 행에 필수)

AGENTS.md Evidence Rules에 따라 **모든 행**이 아래 4개 컬럼을 가진다.

| 컬럼 | 자료형 | 정의 | 허용값 / 형식 |
|---|---|---|---|
| `db_name` | string | 데이터 출처 DB의 이름 | `config/database_registry.csv`의 `database_name`과 일치 |
| `record_id` | string | 해당 DB 내부의 레코드 식별자 | DB별 고유 형식. 없으면 `NO_RECORD_ID` |
| `source_url` | string | 그 행을 실제로 조회한 URL | `https://`로 시작 |
| `retrieved` | date | **실제 조회일** (로컬 추출일이 아님) | `YYYY-MM-DD` |

`retrieved`는 원자료 조회일이다. 교수님 제공 Excel에서 유래한 값은 별도로
`source_retrieval_date = 2026-10-31`을 쓰고 로컬 추출일과 혼동하지 않는다.

## 2. 공통 상태 어휘 (status vocabulary)

| 값 | 의미 |
|---|---|
| `OK` | 조회 성공, 레코드 존재 |
| `OK_ZERO_RECORDS` | 조회 성공, 레코드 0건 (**오류가 아님**) |
| `HTTP_ERROR` | HTTP 4xx/5xx 응답 |
| `TRANSPORT_ERROR` | DNS/연결/타임아웃 실패 |
| `BLOCKED` | 접근 차단 또는 서버 장애로 수집 불가 |
| `NOT_EVALUABLE` | 데이터 부족으로 해당 지표 산출 불가 |
| `CONDITION_UNKNOWN` | 종·조직·단위·실험조건 미상 (수치 분석에서 제외) |
| `UNVERIFIED` | 값은 확보했으나 독립 검증 전 |

**`OK_ZERO_RECORDS`를 `HTTP_ERROR`로 기록하지 않는다. 그 반대도 금지한다.**

## 3. 근거 성격 구분 컬럼

| 컬럼 | 허용값 | 정의 |
|---|---|---|
| `relation_class` | `OBSERVED` / `INFERRED` | `OBSERVED` = DB가 기록한 관계. `INFERRED` = 분석자가 제안한 연결 |
| `curation_status` | `CURATED` / `INFERRED` / `PREDICTED` / `UNKNOWN` | 원 DB의 큐레이션 구분 (CTD/STRING/Open Targets) |
| `publication_class` | `PRIMARY` / `REVIEW` / `GUIDELINE` / `LABEL` / `UNKNOWN` | 원저/리뷰/가이드라인/허가사항 구분 |
| `evidence_directness` | `DIRECT` / `MECHANISTIC` / `INDIRECT` | 관찰 결과인지 기전 설명인지 |

시각화에서 `relation_class=OBSERVED`는 **실선**, `INFERRED`는 **점선**으로 그린다.

---

## 4. `data/processed/compound_info.csv`

| 컬럼 | 자료형 | 정의 | 허용값 |
|---|---|---|---|
| `entity_id` | string | 내부 화합물 키 | `MPH` 고정 |
| `identifier_type` | string | 식별자 종류 | `CID`,`InChIKey`,`InChI`,`SMILES_Canonical`,`SMILES_Isomeric`,`MolecularFormula`,`MolecularWeight`,`CAS`,`IDS_Code`,`KEGG_DRUG` |
| `identifier_value` | string | 식별자 값 | 비어 있으면 안 됨 |
| `verification_status` | string | 검증 상태 | `SOURCE_ROW_VERIFIED`,`INDEPENDENTLY_VERIFIED`,`STRUCTURE_VERIFICATION_PENDING`,`UNRESOLVED` |
| `stereo_specified` | bool | 입체기술자 포함 여부 | `True`/`False`/`NA` |
| 공통 4컬럼 | | | |

## 5. `data/processed/pharmacology.csv`

| 컬럼 | 정의 | 허용값 |
|---|---|---|
| `target_uniprot` | 표적 UniProt accession | `[A-Z0-9]{6,10}` 또는 `NA` |
| `target_symbol` | 유전자 심볼 | HGNC 심볼 |
| `target_name` | 단백질 명칭 | |
| `organism` | 종 | `Homo sapiens`,`Rattus norvegicus`,… , `CONDITION_UNKNOWN` |
| `interaction_type` | 상호작용 유형 | `inhibitor`,`substrate`,`binder`,`UNKNOWN` |
| `evidence_class` | 근거 성격 | `OBSERVED`/`INFERRED` |
| 공통 4컬럼 | | |

## 6. `data/processed/assay_evidence.csv`

| 컬럼 | 정의 | 비고 |
|---|---|---|
| `assay_id` | DB별 Assay 식별자 | PubChem AID 등 |
| `assay_name` | Assay 명칭 | |
| `assay_type` | 유형 | `Confirmatory`,`Screening`,`Summary`,`UNKNOWN` |
| `target_symbol` / `target_uniprot` | 표적 | 없으면 `NA` |
| `organism` | 종 | 미상이면 `CONDITION_UNKNOWN` |
| `activity_outcome` | 활성 판정 | `Active`,`Inactive`,`Inconclusive`,`Unspecified` |
| `activity_type` | 수치 종류 | `IC50`,`Ki`,`EC50`,`NA` |
| `activity_value` / `activity_unit` | 수치와 단위 | **단위 없는 수치는 분석에서 제외** |
| `condition_status` | 조건 확인 여부 | `CONDITION_KNOWN`/`CONDITION_UNKNOWN` |
| 공통 4컬럼 | | |

**`activity_value`가 있어도 `organism` 또는 `activity_unit`이 없으면 수치 비교 분석에서 제외한다.**

## 7. `data/processed/gene_annotations.csv`

`gene_ncbi_id`(정수 문자열), `gene_symbol`, `gene_fullname`, `organism`, `ensembl_gene_id`, `chromosome`, `gene_type`, `alias_symbols`, 공통 4컬럼.

- `gene_ncbi_id`는 숫자만. `ensembl_gene_id`는 `ENSG\d{11}` 또는 `NA`.
- 동의어·구명칭은 `alias_symbols`에 `;`로 구분해 보존한다 (심볼 혼재 대응).

## 8. `data/processed/protein_annotations.csv`

`uniprot_acc`, `uniprot_id`, `protein_name`, `gene_symbol`, `organism`, `reviewed`(`Swiss-Prot`/`TrEMBL`), `sequence_length`, `function_summary`, 공통 4컬럼.

- `reviewed != Swiss-Prot`인 항목은 핵심 분석에서 제외하고 사유를 기록한다.

## 9. `data/processed/pathway_annotations.csv`

`pathway_id`, `pathway_name`, `pathway_db`(`Reactome`/`KEGG`), `species`, `gene_symbol`, `uniprot_acc`, `relation_class`, 공통 4컬럼.

- **경로 소속은 기능적 근접성이며 인과관계가 아니다.** 결론 문장에서 인과로 쓰지 않는다.

## 10. `data/processed/disease_evidence.csv`

| 컬럼 | 정의 | 비고 |
|---|---|---|
| `disease_id` | 질환 식별자 | `EFO_\d+`,`MONDO_\d+`,`MESH:D\d+`,`HP_\d+` |
| `disease_name` | 질환 명칭 | |
| `gene_symbol` / `ensembl_gene_id` | 연관 유전자 | |
| `evidence_type` | 근거 유형 | `genetic_association`,`literature`,`animal_model`,`known_drug`,`somatic_mutation`,`rna_expression`,`pathway`,`UNKNOWN` |
| `association_score` | 집계 점수 | **효과 크기가 아님**. 0~1 |
| `datasource` | 원 데이터소스 | Open Targets datasourceId 등 |
| `curation_status` | 큐레이션 구분 | `CURATED`/`INFERRED` |
| `track` | 수집 트랙 | `B` 고정 |
| 공통 4컬럼 | | |

## 11. `data/processed/pgx_evidence.csv`

| 컬럼 | 정의 | 비고 |
|---|---|---|
| `annotation_id` | ClinPGx accession | `PA\d+` |
| `annotation_type` | 주석 종류 | `clinical_annotation`,`variant_annotation`,`drug_label` |
| `variant_rsid` | 변이 | `rs\d+` 또는 `NA`(haplotype) |
| `variant_label` | 원 표기 | haplotype/서열 표기 보존 |
| `gene_symbol` | 유전자 | |
| `drug` | 약물 | |
| `phenotype_category` | 표현형 범주 | `Efficacy`,`Toxicity`,`Dosage`,`Metabolism/PK`,`Other` |
| `evidence_level` | 근거 등급 | `1A`,`1B`,`2A`,`2B`,`3`,`4`,`UNKNOWN` |
| `pmid_list` | 근거 PMID | `;` 구분. **중복 감사의 핵심 컬럼** |
| `pmid_count` | PMID 개수 | 정수 |
| 공통 4컬럼 | | |

## 12. `data/processed/study_metadata.csv`

`pmid`, `doi`, `title`, `journal`, `pub_year`, `publication_class`, `study_focus`(`efficacy`/`pk`/`adverse_event`/`mechanism`/`review`/`unclear`), `sample_size`(정수 또는 `NOT_REPORTED_IN_ABSTRACT`), `population_descriptor`, `cohort_key`, 공통 4컬럼.

- `sample_size`를 초록에서 확인할 수 없으면 **추정하지 않고** `NOT_REPORTED_IN_ABSTRACT`로 둔다.
- `cohort_key`는 동일 연구 집단 중복 탐지용 키(저자+국가+연도+표본수 조합). 추정이며 `INFERRED`로 취급한다.

## 13. `data/processed/clinical_safety_evidence.csv`

`setid`, `product_name`, `section_name`(`WARNINGS`,`ADVERSE REACTIONS`,`DRUG INTERACTIONS`,`CONTRAINDICATIONS`,`BOXED WARNING`), `topic`, `text_excerpt`, `evidence_directness`, `linked_pmid`, 공통 4컬럼.

- 라벨은 **근거의 요약이지 원저가 아니다**. `publication_class=LABEL`로 고정한다.

## 14. `data/processed/literature_screening.csv`

`query_id`, `pmid`, `screening_decision`(`INCLUDED`/`EXCLUDED`), `exclusion_reason`, 공통 4컬럼.

## 15. `data/integrated/entity_mapping.csv`

`internal_entity_id`, `entity_type`(`compound`/`gene`/`protein`/`pathway`/`disease`/`variant`/`literature`), `source_db`, `source_identifier`, `target_db`, `target_identifier`, `mapping_method`(`EXACT_ID`/`SYMBOL_LOOKUP`/`CROSSREF_FIELD`), `mapping_status`(`MATCHED`/`UNMATCHED`/`AMBIGUOUS`), `source_url`, `retrieved`.

- `mapping_status=AMBIGUOUS`는 **병합하지 않고** `unmatched_records.csv`에 함께 남긴다.

## 16. `data/integrated/evidence_master.csv`

`evidence_id`, `track`(`A`/`B`/`C`), `subject_type`, `subject_id`, `object_type`, `object_id`, `relation`, `relation_class`, `curation_status`, `publication_class`, `pmid`, `db_name`, `record_id`, `source_url`, `retrieved`.

## 17. `data/integrated/data_quality_audit.csv`

`check_id`, `scope`, `metric`, `value_before`, `value_after`, `status`, `note`.

- Phase 6은 **통합 전후 레코드 수를 모두** 이 파일에 기록한다.

---

## 18. 결측 표기 규약

| 상황 | 표기 | 금지 사항 |
|---|---|---|
| DB에 값이 없음 | `NA` | 0이나 평균으로 채우지 않음 |
| 조회했으나 0건 | `OK_ZERO_RECORDS` | `HTTP_ERROR`로 기록 금지 |
| 초록에서 확인 불가 | `NOT_REPORTED_IN_ABSTRACT` | 임의 추정 금지 |
| 조건 미상 | `CONDITION_UNKNOWN` | 조건 있는 데이터와 합산 금지 |
| 접근 차단 | `BLOCKED` | PASS로 계산 금지 |

**결측을 임의로 보완하지 않는다. 결측 자체를 Phase 7에서 결과로 보고한다.**
