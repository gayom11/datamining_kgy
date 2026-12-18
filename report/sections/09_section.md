## 9. Discussion and Limitations

### 9.1 Pipeline validation

The automated validation suite ran 22 checks: 21 passed, 0 failed, and 1 informational item flagged third-party payload text (D13). All 20 regression tests passed. The full pipeline is therefore recorded as having met its pre-declared verification condition, with one non-blocking informational note.

### 9.2 Requirement R04

Requirement R04 is not satisfied and is not treated as satisfied. The safety scope of this study excludes proposing or ranking drug combinations; Phase 9 instead reviewed already-published safety evidence as an alternative, narrower activity. That alternative is not treated as fulfilling the original requirement, and the instructor's clarification is required to resolve the gap.

### 9.3 Hypothesis verdicts

Six pre-declared hypotheses were evaluated against pre-registered rules. The tally is: NOT_EVALUABLE = 1, PARTIALLY_SUPPORTED = 2, SUPPORTED = 3. The full set of verdicts and their pre-declared metrics appears below.

{{table_hypothesis_verdicts}}

The following paragraphs qualify each verdict in the study's own terms.

H1 (PARTIALLY_SUPPORTED): The quantity condition was met by a wide margin (5 adverse-reaction versus 34 efficacy annotations, ratio 0.147), but the evidence-level condition was not. Both purposes top out at level 3, so the declared conjunction fails and the verdict stays PARTIALLY_SUPPORTED rather than being rounded up. The level comparison carries almost no resolving power: the whole ClinPGx collection for this compound contains only levels 3 and 4 (47 and 3 annotations), and the adverse-reaction side rests on 4 Toxicity annotations. Equal top levels therefore show that this corpus cannot separate the two purposes by evidence level — not that the two bodies of evidence are equally validated. The "less validated" half of the hypothesis is UNRESOLVED, not refuted.

H2 (SUPPORTED): All five adverse-reaction pairs were single-study pairs, a rate of 100.0%. The denominator is the 5 distinct (gene symbol × phenotype category) pairs whose category includes Toxicity, derived from the 111 ClinPGx study-parameter records — not studies and not records. The all-category figure (41/45, 91.1%) covers 37 Efficacy pairs and is context only; it is not H2's metric. The declared gate (≥3 pairs) is met at 5, but 5 is a very small basis, and the verdict must be read accordingly. Counting by cohort signature across all categories gives 39/45 single-source pairs.

H3 (PARTIALLY_SUPPORTED): The metric threshold was met (247/60 = 4.117 records per unique publication within ClinPGx; 52 of 60 publications back at least 2 records), and within-database multiplicity is strong. A direct test, however, found no publication shared between ClinPGx and PubChem BioAssay (0 shared PMIDs across 60 versus 28). The ratio is therefore an average number of records per publication inside one database, not a verified cross-database duplication rate, so the verdict is not raised to SUPPORTED.

H4 (SUPPORTED): p_adj = 0.125 and p_rep = 0.0 over 32 assessable abstracts (53% coverage). These are reporting rates: the share of abstracts that mention multiple-testing correction or replication. A low value means few abstracts mention it. They measure what abstracts say, not what the studies did. A full text may report correction without stating it in the abstract, so these are lower bounds on reporting. Absence of a mention is not evidence that replication or clinical validation did not occur, and this verdict must never be written as "these associations were not replicated." What it supports is narrower: the assembled abstracts mostly do not state that correction or replication was done.

H5 (SUPPORTED): The base conflict rate was 0.833 over 6 evaluable groups; after the pre-declared missingness gate, the axes analysed were cohort_size, study_design, and age_group, and study_design alone reduced disagreement. Ancestry was excluded by its own gate (86% missing) even though it showed the largest reduction. Age_group (1.0) and cohort_size (0.933) both rose above the base and increased disagreement. Only 6 groups are evaluable, so this verdict is fragile and should not be read as a robust effect.

H6 (NOT_EVALUABLE): This verdict is a post-hoc withdrawal of a test, recorded as such, not a rule-satisfied outcome. The pre-declared metric is circular, because evidence_directness is derived from the source type being compared, so the comparison restates its own definition. The replacement metric is confounded by record schema: Reactome/KEGG pathway, STRING interaction, and openFDA FAERS records have no PMID field at all, while DailyMed label sections have linked_pmid but it is empty in all 66 rows. Only the first three make a 0% rate a property of the format. The exploratory post-hoc comparison (mechanistic 28.5%, n = 555; clinical-safety 0.0%, n = 124; signed difference −28.5%) is opposite to the direction the rule requires. The pre-declared NOT_EVALUABLE condition was "fewer than 5 records on either side"; both sides exceed it (mechanistic n = 555, clinical-safety n = 124), so that gate does not fire. H6 is not counted as a passed hypothesis.

### 9.4 Generalisability

Generalisability of the assembled pharmacogenomic evidence is bounded by the sources, scope, and structural limits of the study. The recorded limits and their consequences are summarised below.

{{table_generalizability_limits}}

The dataset is limited to evidence reachable from declared anchors at one hop, with a maximum of 500 records per query. PubMed query Q02 for adverse effects returned 1,420 hits; 500 were retrieved, so any statement about total literature volume on adverse effects is bounded by this cap. Four of six evidence classes carry no PMID field in their source schema (Reactome/KEGG, STRING, DailyMed, FAERS); a 0% publication-traceability rate for those classes measures record format, not absence of literature support. Cross-database publication sharing was not observed (0 shared PMIDs between ClinPGx and PubChem BioAssay), so the 4.117 figure is records per unique publication within ClinPGx, not a verified cross-database duplication rate. Cohort identity is inferred from a signature built from description, ancestry, and reported n; two reuse candidates were found, but neither is asserted as the same cohort. No annotation in this corpus reaches ClinPGx evidence level 1A–2B; no finding here is at the tier used for clinical prescribing guidance. Reported cohorts are small (n = 1–879, median 164.5); small-sample findings are vulnerable to winner's curse, and no meta-analysis was attempted.

### 9.5 Safety-related limitations

Several structural limits were not worked around. No accessible patient-level genotype-plus-outcome data exists for this compound in the sources used; individual adverse-reaction risk prediction is structurally impossible here, and none was performed or claimed. FAERS spontaneous reports have no denominator and are subject to reporting bias and duplicate reporting; report counts are never presented as incidence rates and are never joined to genotype data. Open Targets association scores are aggregated evidence scores and are not effect sizes. Pathway membership indicates functional proximity and is not described causally. Recorded limitations and counterexamples appear below.

{{table_safety_limitations}}

### 9.6 Distinctions that must not be collapsed

Several distinctions established in the pre-submission audit are kept separate here. Three databases (ChEMBL, CTD, IUPHAR/BPS) were BLOCKED as unreachable; two others (gnomAD, NCBI BioProject) were reachable but dropped by a scope decision; together that is 5 of 19 not collected. Blocking and non-collection are not the same. A record type with no PMID field is not the same as a field left empty: Reactome/KEGG, STRING, and openFDA FAERS have no PMID field, whereas DailyMed has linked_pmid that is empty in all 66 rows. An axis whose conflict rate rises above the base of 0.833 made disagreement worse; age_group (1.0) and cohort_size (0.933) increased it, and after the gate removed ancestry, study_design alone reduced it. Age_group must not be described as reducing disagreement. The cohort median is 164.5, the middle of the two central values 164 and 165 from 110 reported cohorts. H2 rests on five variant–adverse-reaction pairs (5/5 single-study, 100%); the all-category figure of 41/45 covers 37 Efficacy pairs and is context only. For H1, equal top levels mean the test cannot separate the purposes; the "less validated" half is unresolved, not refuted. For H4, p_adj and p_rep are reporting rates over abstracts; they do not establish that replication or clinical validation did not occur. For H6, the pre-declared gate (fewer than 5 records on either side) does not fire; the verdict is a post-hoc withdrawal of a circular test, not a gate being met.

### 9.7 Statistical and inferential limits

Multiple-testing detection is abstract-level only; p_adj is a lower bound because a full text may report correction without stating it in the abstract, and abstract coverage is 53% of ClinPGx publications. H5 rests on only 6 evaluable groups, so the verdict is fragile and must not be described as a robust effect. Ancestry is unrecorded for 86% of study records, so the ancestry stratification axis was excluded by the pre-declared missingness gate despite showing the largest reduction. DOIs were format-checked, not resolved; individual citations should be confirmed before reuse. No annotation reaches ClinPGx evidence level 1A–2B, so no finding in this corpus is at the tier used for clinical prescribing guidance.
