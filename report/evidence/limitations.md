# Limitations

이 문서는 보고서의 Limitations 절에 반영해야 할 항목을 모았다.
각 항목은 실제 분석 산출물에 근거하며, 축소하거나 생략하지 않는다.

---

## 1. Data collection limits

| Limitation | Evidence | Consequence for interpretation |
|---|---|---|
| **ChEMBL was unreachable** (HTTP 500/504 from the API while the website returned 200) | `config/database_registry.csv`, `docs/feasibility_report.md` §3 | Unit-normalised activity values (IC50/Ki) were not obtained. The curated-activity role was covered by PubChem BioAssay, which is not an equivalent substitute. |
| **CTD and IUPHAR/BPS were unreachable** (302 requiring a session; 401 requiring authentication) | same | Curated chemical–gene interactions and expert-curated ligand–target records are absent. Authentication was not attempted because it requires user approval. |
| **PubMed query Q02 was truncated**: 1,420 hits, 500 retrieved | `data/raw/clinical_safety/_pubmed_totals.json` | Any statement about total literature volume on adverse effects is bounded by this cap. |
| **Organism is absent from PubChem assaysummary** | `data/processed/assay_evidence.csv` (`condition_status`) | All 274 assay records are tagged `CONDITION_UNKNOWN` and excluded from any numeric activity comparison. |
| **KEGG pathway names are not stored** | `data/processed/pathway_annotations.csv` | Redistribution of KEGG content is restricted; only identifiers are retained. |
| **Scope was limited to 1-hop from declared anchors**, max 500 records per query | `docs/search_strategy.md` §1 | The study characterises the evidence reachable from those anchors, not the entire literature. |

## 2. Evidence-structure limits

| Limitation | Evidence | Consequence |
|---|---|---|
| **Four of six evidence classes carry no PMID field in their source schema** (Reactome/KEGG, STRING, DailyMed, FAERS) | `experiment/tables/table_pmid_schema_availability.csv` | A 0% publication-traceability rate for these classes measures record format, **not** absence of literature support. Labels are summaries of evidence and do not carry primary citations in the record. |
| **Cross-database publication sharing was not observed** (0 PMIDs shared between ClinPGx and PubChem BioAssay) | `experiment/tables/table_cross_database_sharing.csv` | The 4.117 figure is **records per unique publication within ClinPGx**, not a verified cross-database duplication rate. |
| **Cohort identity is inferred, not confirmed** | `experiment/tables/table_cohort_independence.csv` | `cohort_key` is a signature built from description + ancestry + reported n. Two reuse candidates were found; neither is asserted as the same cohort. |
| **Track A gene set is small (12) relative to Track B (345)** | `data/integrated/_phase6_counts.json` | The low Jaccard overlap (0.0085) is partly a consequence of this asymmetry, not purely a biological finding. |

## 3. Statistical and inferential limits

| Limitation | Evidence | Consequence |
|---|---|---|
| **Multiple-testing detection is abstract-level only** | `experiment/tables/table_multiple_testing_audit.csv` | `p_adj` is a **lower bound**. A full text may report correction without stating it in the abstract. Abstract coverage is 53% of ClinPGx publications. |
| **H5 rests on only 6 evaluable groups** | `experiment/tables/table_h5_stratification.csv` | The verdict is **fragile** and must not be described as a robust effect. |
| **Ancestry is unrecorded for 86% of study records** | `experiment/tables/table_study_heterogeneity.csv` | The ancestry stratification axis was excluded by the pre-declared >50% missingness gate, despite showing the largest reduction in disagreement. |
| **Reported cohorts are small** (n = 1–879, median 165) | `experiment/tables/table_cohort_sizes.csv` | Small-sample findings are vulnerable to winner's curse; no meta-analysis was attempted. |
| **No annotation reaches ClinPGx evidence level 1A–2B** | `data/processed/pgx_evidence.csv` | No finding in this corpus is at the tier used for clinical prescribing guidance. |
| **DOIs were format-checked, not resolved** | `experiment/validation/validation_checks.csv` (D10) | Individual citations should be confirmed before reuse. |

## 4. Structural limits that were not worked around

| Limitation | Consequence |
|---|---|
| **No accessible patient-level genotype-plus-outcome data exists for this compound in the sources used.** | Individual adverse-reaction risk prediction is **structurally impossible** here. None was performed and none is claimed. Group-level evidence evaluation is the ceiling of what this study can support. |
| **FAERS spontaneous reports have no denominator** and are subject to reporting bias and duplicate reporting. | Report counts are never presented as incidence rates and are never joined to genotype data. |
| **Open Targets association scores are aggregated evidence scores.** | They are not effect sizes and are not interpreted as such. |
| **Pathway membership indicates functional proximity.** | It is not causal and is not described causally. |

## 5. Requirement status

| Item | Status |
|---|---|
| **R04** — "final combination and why interaction was judged high" | **NOT SATISFIED.** The safety scope excludes proposing or ranking combinations. Phase 9 performed an alternative review of already-published safety evidence; this is **not** treated as fulfilling R04. The instructor's clarification is required. |
| **Report generation by Solar Pro4** | See `docs/report_generation_log.md` for the actual status. |

## 6. Hypothesis-level caveats to state explicitly

- **H1 is PARTIALLY_SUPPORTED, not SUPPORTED.** The quantity condition was met by a wide margin (ratio 0.147); the evidence-level condition was not (both purposes top out at level 3).
- **H3 is PARTIALLY_SUPPORTED.** The metric threshold was met but the cross-database element of the hypothesis statement was directly tested and not observed.
- **H6 is NOT_EVALUABLE.** The pre-declared metric is circular (directness is assigned from the source type being compared) and the post-hoc replacement is confounded by record schema. An earlier SUPPORTED verdict was reached using `abs(difference)`, which discarded the direction the pre-declared rule requires; it has been withdrawn.
