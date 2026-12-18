## 9. Discussion and Limitations

### 9.1 Hypothesis verdicts

This section presents each pre-declared hypothesis with its rule, metric and caveats. The tally is NOT_EVALUABLE = 1, PARTIALLY_SUPPORTED = 2, SUPPORTED = 3. Section 1 records the tally; the discussion below elaborates each verdict.

### 9.2 Adverse-reaction evidence and efficacy evidence (H1)

Table 9.1 summarises the six hypothesis verdicts.

{{table_hypothesis_verdicts}}

The evidence table holds 4 toxicity annotations and 43 efficacy annotations, giving N_ae / N_eff = 5/34 = 0.147 once the union of annotations across both purposes is used as the denominator. The quantity condition is met. The evidence-level condition is not: the strongest tier present for adverse-reaction evidence and for efficacy evidence is level 3 in both cases, so the declared conjunction fails and the verdict is PARTIALLY_SUPPORTED rather than SUPPORTED.

This corpus holds only evidence levels 3 and 4, with 47 annotations at level 3 and 3 at level 4. ClinPGx levels rank 1A as the strongest tier and 4 as the weakest. The three level-4 annotations are on the efficacy side: toxicity = 4 annotations, all at level 3 and none at level 4; efficacy = 43 annotations, 40 at level 3 and 3 at level 4. Equal top levels in this corpus are a limit of the test and show that this collection cannot separate the two purposes by evidence level, not a finding that the two bodies of evidence are equally validated. The "less validated" half of H1 therefore remains unresolved rather than refuted.

### 9.3 Independent replication of adverse-reaction findings (H2)

H2 asked whether independent replication of methylphenidate adverse-reaction pharmacogenomic findings is limited. The pre-declared denominator is the 5 distinct gene-symbol by phenotype-category pairs whose category includes Toxicity, derived from the 111 ClinPGx study-parameter records. All 5 are single-study, so 5/5 = 100.0%. The declared gate of at least 3 pairs is met at 5. The verdict is SUPPORTED, read with the caveat that 5 pairs is a small basis.

The all-category figure of 41/45 single-study pairs (91.1%) is context only. Forty of those 45 pairs are Efficacy, Metabolism/PK or Dosage pairs and are not adverse-reaction evidence. H2 rests on five pairs. Counting by cohort signature across all categories gives 39/45 single-source pairs.

### 9.4 Same publication across database records (H3)

H3 asked whether some evidence recorded in different databases rests on the same primary publication or study cohort. Within ClinPGx, 247 records trace back to 60 unique publications, giving 4.117 records per unique publication within ClinPGx, and 52 of those 60 publications back two or more records. That ratio is a within-database figure, not a cross-database duplication rate. A direct test found 0 PMIDs shared between ClinPGx (60) and PubChem BioAssay (28), so the cross-database element was directly tested and not observed. The verdict is PARTIALLY_SUPPORTED: the within-database multiplicity is strong but the cross-database sharing was not verified.

Cohort identity is inferred from a signature built from study description, ancestry and reported n; two reuse candidates were found, and neither is asserted as the same cohort.

### 9.5 Replication and validation reported in abstracts (H4)

H4 asked whether some reported associations lack independent replication or clinical validation. The pre-declared metrics are reporting rates drawn from abstracts: p_rep is the share of abstracts that mention replication, and p_adj is the share that mention multiple-testing correction. Over 32 assessable abstracts, which is 53% coverage of the ClinPGx publications, p_rep = 0.0 and p_adj = 0.125. The verdict is SUPPORTED. p_rep and p_adj are reporting rates: the share of abstracts that mention replication or multiple-testing correction. A full text may report correction without stating it in the abstract, so these are lower bounds on reporting. They show that most abstracts do not state that correction or replication was done. Absence of a mention is not evidence that replication or clinical validation did not occur.

### 9.6 Disagreement and study heterogeneity (H5)

H5 asked whether differences in study population, design and outcome assessment are related to disagreement between results. The overall base conflict rate is 0.833 over 6 evaluable groups. After the pre-declared missingness gate removed ancestry, which was unrecorded for 86% of study records despite showing the largest reduction in disagreement, the axes that remained were cohort_size, study_design and age_group. Of those three, study_design alone reduced the conflict rate below the base. Age_group at 1.0 and cohort_size at 0.933 both raised disagreement above 0.833; age_group at 1.0 is the axis that increased disagreement most. The pre-declared rule for H5 points to study design.

The number of evaluable groups is 6. The H5 verdict is SUPPORTED, but it is fragile and is not presented as a robust effect. Reported cohorts are small and widely spread: n ranges from 1 to 879 with a median of 164.5, and no meta-analysis was attempted. No annotation in this corpus reaches ClinPGx evidence level 1A to 2B, the tier used for clinical prescribing guidance.

{{table_generalizability_limits}}

### 9.7 Pathway-level and clinical-safety evidence (H6)

H6 asked whether evidence level and interpretability differ between pathway-level biological evidence and existing clinical safety evidence. The verdict is NOT_EVALUABLE, on two independent grounds that are not the pre-declared gate. The declared gate was fewer than 5 records on either side; both sides exceed it, with mechanistic n = 555 and clinical-safety n = 124. A post-hoc replacement metric used directness derived from source type, which makes the comparison restate its own definition, and the exploratory figures show mechanistic 28.5% versus clinical-safety 0.0%, a signed difference of -28.5%, which runs opposite to the direction the pre-declared rule requires. The rule specifies signed difference, so the earlier SUPPORTED verdict computed with absolute difference is withdrawn and H6 is not counted as a passed hypothesis.

A record type with no PMID field is not the same as a field left empty. Reactome/KEGG pathway, STRING interaction and openFDA FAERS records have no PMID field at all; DailyMed label sections have linked_pmid but it is empty in all 66 rows. Only the first three make a 0% rate a property of the record format.

### 9.8 Phase 9 matching correction and collection gaps

Table 9.8 records the safety limitations and counterexamples discussed here.

{{table_safety_limitations}}

A post-hoc exploratory supplement traced where the interaction safety statements that official labels already make can be sourced. It did not propose a drug combination, rank combinations by hazard, explore dose or administration conditions, or link adverse-event reports to genotype at patient level. Phase 9 contained a topic-to-literature matching defect: substring matching counted 'pharmacogenetic' as a hit for 'tic'. Correcting it removed 283 false-positive matches and changed the publication counts substantially, dropping the tics topic from 324 to 47, but changed none of the 12 directness classifications. The Phase 9 output files were left in place, and the correction is recorded alongside them.

Two genes that the labels name as the metabolic route are absent from the integrated evidence table, which is a gap in this project's collection design. CES1 and CYP2D6 hold ClinPGx annotations but have 0 rows in evidence_master.csv because the collection anchors were compound and disease and neither gene fell within one hop of those anchors. Absence from the integrated table does not refute the published mechanism. Sharing a pathway or interaction database does not establish a clinical interaction.

### 9.9 Requirement R04 and scope limits

Requirement R04 is not satisfied. The safety scope excludes proposing or ranking combinations. A supplementary analysis reviewed already-published safety evidence, and its acceptance by the course instructor is pending. The status string is ALTERNATIVE_ANALYSIS_COMPLETED — INSTRUCTOR_APPROVAL_PENDING. New combinations proposed: 0; hazard rankings produced: 0; dose conditions explored: 0. R04 is recorded as an alternative analysis whose acceptance by the course instructor is pending, not as satisfied.

The alternative analysis and the structural absence of patient-level genotype-plus-outcome data are two separate issues. No accessible patient-level genotype-plus-outcome data exists for this compound in the sources used, so individual adverse-reaction risk prediction is structurally impossible here; none was performed and none is claimed. This is a structural limit for this compound in these sources. Group-level evidence evaluation is the ceiling. These two limitations are not the reason for each other.

FAERS spontaneous reports have no denominator and are subject to reporting bias and duplicate reporting. Their counts are never presented as incidence rates and are never joined to genotype data. Open Targets association scores are aggregated evidence scores, not effect sizes. Pathway membership indicates functional proximity, not causation.

{{r04_robustness_comparison}}

### 9.10 Data-collection and validation limits

ChEMBL was unreachable (HTTP 500/504 from the API while the website returned 200); CTD and IUPHAR/BPS were unreachable (302 requiring a session and 401 requiring authentication), three blocked databases of 19. gnomAD and NCBI BioProject were reachable but dropped by a scope decision, giving five of 19 not collected, of which three were blocked. The PubChem BioAssay curated-activity role is not an equivalent substitute for the unit-normalised activity values that ChEMBL would have supplied. The PubMed query Q02, a query about adverse effects, was truncated at 500 retrieved hits from 1,420. Organism is absent from the PubChem assaysummary, so all 274 assay records are tagged CONDITION_UNKNOWN; KEGG pathway names are not stored.

The automated validation ran 22 checks: 21 PASS, 0 FAIL, and 1 informational item on third-party payload text; 20 of 20 regression tests passed. DOIs were format-checked, not resolved, so individual citations should be confirmed before reuse.

The track A gene set used for Track A comparisons is 12 genes, small relative to the 345-gene track B set; the low Jaccard overlap of 0.0085 is partly a consequence of that asymmetry and not purely a biological finding. The scope was limited to one hop from the declared anchors, with a maximum of 500 records per query, so the study characterises the evidence reachable from those anchors rather than the entire literature.
