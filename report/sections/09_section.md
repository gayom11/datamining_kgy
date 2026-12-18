## 9. Discussion and Limitations

### 9.1 Hypothesis verdicts

The six pre-declared hypotheses produced NOT_EVALUABLE = 1, PARTIALLY_SUPPORTED = 2, SUPPORTED = 3. This section gives the metric and caveat for each.

H1 is PARTIALLY_SUPPORTED. The quantity condition is met (N_ae/N_eff = 5/34 = 0.147), but the evidence-level condition is not (L_ae = 3, L_eff = 3). In ClinPGx, level 1A is the strongest tier and level 4 the weakest; this collection sits in the two weakest, with 47 annotations at level 3 and 3 at level 4. Toxicity holds 4 annotations, all at level 3 and none at level 4; Efficacy holds 43, 40 at level 3 and 3 at level 4. All level-4 annotations are on the Efficacy side. Equal top levels show this corpus cannot separate the two purposes by evidence level, not that the two bodies are equally validated; the less-validated half of H1 is UNRESOLVED, not refuted.

H2 is SUPPORTED. The denominator is the 5 distinct variant-toxicity pairs from the 111 ClinPGx records; all 5 are single-study (5/5 = 100.0%). The declared gate (≥3 pairs) is met at 5, but 5 is a very small basis. The all-category figure is not this metric; 40 of 45 pairs are Efficacy, Metabolism/PK or Dosage and are not adverse-reaction evidence.

H3 is PARTIALLY_SUPPORTED. Within ClinPGx, records per publication is 247/60 = 4.117, and 52 of 60 publications back ≥2 records. A direct test found no PMID shared between ClinPGx (60) and PubChem BioAssay (28). The ratio is an average number of records per unique publication inside one database, not a verified cross-database duplication rate, so the verdict is not raised to SUPPORTED.

[[r04_robustness_comparison]]

H4 is SUPPORTED (p_rep = 0.0, p_adj = 0.125 over 32 assessable abstracts; 53% coverage). Both metrics are reporting rates—the share of abstracts that mention multiple-testing correction or replication. A full text may report correction without saying so in the abstract, so these are lower bounds on reporting. Absence of a mention is not evidence that replication or clinical validation did not occur, and the verdict does not state the associations were unreplicated.

H5 is SUPPORTED. The base conflict rate is 0.833 over 6 groups; the conflict rate measures disagreement, not agreement. After the missingness gate removed ancestry (86% missing, which showed the largest reduction), the remaining evaluable axes were cohort_size, study_design and age_group. Study_design alone reduced disagreement below the base; age_group at 1.0 increased it most, cohort_size at 0.933 raised it above the base. Only 6 groups are evaluable, so this verdict is fragile. The cohort median is 164.5 (110 reported cohorts, even count; middle values 164 and 165).

H6 is NOT_EVALUABLE. The pre-declared gate was fewer than 5 records on either side; both sides exceed it (mechanistic n = 555, clinical-safety n = 124), so it does not fire. This verdict is a post-hoc withdrawal, recorded as such, not a rule-satisfied outcome. The pre-declared metric is circular: evidence_directness is assigned from the source type being compared, so the comparison restates its own definition. A post-hoc replacement gave mechanistic 28.5% (n = 555) versus clinical-safety 0.0% (n = 124), signed difference −28.5%, opposite to the rule's direction, and is confounded by record schema. Only Reactome/KEGG, STRING and openFDA FAERS have no PMID field; DailyMed has linked_pmid but it is empty in all 66 rows. An earlier SUPPORTED verdict reached with abs(difference) discarded the rule's direction and is withdrawn; H6 is not counted as passed.

{{table_hypothesis_verdicts}}

### 9.2 Phase 9 matching correction

During the Phase 9 safety review, a matching defect was corrected. Substring matching had counted pharmacogenetic as a hit for the topic tic. The correction removed 283 false-positive matches and the tics topic fell from 324 to 47; 0 of the 12 directness classifications changed. The Phase 9 output files were left in place; the correction is recorded alongside them.

### 9.3 Two mediating genes absent from the integrated table

Two genes the labels name as the metabolic route are absent from the integrated evidence table, a gap in the collection design. CES1 and CYP2D6 hold ClinPGx annotations but have 0 rows in evidence_master.csv; the collection anchors were compound and disease, and neither gene fell within one hop. Absence from the integrated table does not refute the published mechanism, and sharing a pathway or interaction database does not establish a clinical interaction or causality. The annotations exist in ClinPGx; their absence from the integrated table is a collection-design limit, not a finding about the mechanism.

### 9.4 R04 and the post-hoc supplements

Requirement R04 is not satisfied and is not treated as satisfied. The safety scope excludes proposing or ranking combinations, so an alternative analysis was completed (ALTERNATIVE_ANALYSIS_COMPLETED − INSTRUCTOR_APPROVAL_PENDING) with 0 new combinations proposed, 0 hazard rankings produced and 0 dose conditions explored. R04 is recorded as an alternative analysis whose acceptance by the course instructor has not been confirmed; it is not recorded as satisfied. R04 was not satisfied by a scope decision; patient-level risk prediction is impossible because no patient-level genotype-plus-outcome data exist. Neither is the reason for the other.

The course requirement and the project's extended goal were assessed separately and reached different verdicts. Course requirement 3 (mixture-toxicity molecular analysis) is fulfilled; the project extended goal R04 (individual-level risk prediction) is not fulfilled, with 0 new combinations proposed, 0 hazard rankings and 0 dose conditions explored. The two verdicts are independent. The extended goal is still not fulfilled, because no patient-level genotype-plus-outcome data exist in public sources, and it is not retroactively marked satisfied.

The supplementary analysis traced where the interaction safety statements that official labels already make can be sourced; it is post-hoc exploratory, has no pre-declared threshold, and takes no verdict word. It did not propose a combination, rank or score combinations by hazard, explore dose or administration conditions, or link adverse-event reports to genotype at patient level. A later analysis counted shared nodes between the metabolism axis and the neurological adverse-effect axis; a shared node shows two lines of evidence meeting at one molecule, not that a clinical interaction occurs, and pathway membership is not a measured effect of the drug.

{{table_safety_limitations}}

### 9.5 Structural and generalisability limits

Blocked databases (unreachable: ChEMBL, CTD, IUPHAR/BPS = 3) is not the same as not collected. Five of 19 databases yielded no records; three were blocked and two (gnomAD, NCBI BioProject) were reachable but dropped by a scope decision. A record type with no PMID field is not the same as a field left empty. Reactome/KEGG pathway, STRING interaction and openFDA FAERS records have no PMID field at all; DailyMed label sections do have linked_pmid, but it is empty in all 66 rows.

{{table_generalizability_limits}}
