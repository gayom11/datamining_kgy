## 9. Discussion and Limitations

This section interprets the six hypothesis verdicts, places them in the context of the study's structural and evidentiary limits, and states the unresolved requirement status. It does not offer clinical recommendations; the safety scope of this study excludes proposing or ranking combinations, and the instructor's clarification is required for the corresponding requirement.

### 9.1 Hypothesis verdicts at a glance

The six pre-declared hypotheses produce a tally of NOT_EVALUABLE = 1, PARTIALLY_SUPPORTED = 2, SUPPORTED = 3. The supporting metrics and the reasons each verdict does not move further are summarised below, and the full set of rules and qualifiers is recorded in {{table_hypothesis_verdicts}}.

H1 found that adverse-reaction pharmacogenomic evidence is scarcer and less validated than efficacy evidence. The quantity condition was met: the ratio of adverse-reaction to efficacy records was 5/34 = 0.147. Both purposes, however, top out at evidence level 3, so the declared conjunction of quantity and level was not satisfied, and the verdict remains PARTIALLY_SUPPORTED rather than being rounded up.

H2 was SUPPORTED. Of 45 distinct (gene symbol x phenotype category) pairs derived from the 111 ClinPGx study-parameter records, 41 were single-study pairs, or 91.1%. This denominator is a count of distinct pairs, not of studies or records. Counting by cohort signature instead of publication gives 39/45 single-source pairs, so the verdict does not depend on which of the two units is used.

H3 was PARTIALLY_SUPPORTED. Within ClinPGx, the average was 247/60 = 4.117 records per unique publication, and 52/60 publications backed at least two records. These figures meet the metric threshold and show strong within-database multiplicity. A direct test, however, found no publication shared between ClinPGx and PubChem BioAssay (0 shared PMIDs between 60 and 28 records). The 4.117 value is therefore an average number of records per publication inside one database, not a verified cross-database duplication rate, so the verdict is not raised to SUPPORTED.

H4 was SUPPORTED. Over 32 assessable abstracts from ClinPGx, covering 53% of the publications, the share of abstracts that mention replication was p_rep = 0.0 and the share that mention multiple-testing correction was p_adj = 0.125. These are abstract-level measurements only; a full text may report correction without stating it in the abstract, so these values are a lower bound on reporting. A low value means few abstracts mention replication or correction, not that none exists.

H5 was SUPPORTED. The disagreement rate across six evaluable groups was 0.833. The axes retained after the missingness gate were cohort_size, study_design, and age_group, and study_design was the axis that reduced disagreement. Ancestry was excluded by its own pre-declared gate because 86% of study records lacked it, even though it showed the largest reduction. Only six groups are evaluable, so this verdict is fragile and should not be read as a robust effect.

H6 was NOT_EVALUABLE on two independent grounds. The pre-declared metric is circular: evidence directness is assigned from the source type being compared. The exploratory post-hoc replacement is confounded by record schema: DailyMed, FAERS, Reactome, and STRING records have no PMID field at all, so their 0% publication-traceability rate is a property of the format rather than of the evidence. The mechanistic class showed 28.5% (n=555) and the clinical-safety class showed 0.0% (n=124), a signed difference of -28.5%, which is opposite to the direction the rule requires. An earlier SUPPORTED verdict used the absolute difference, which discards the direction the rule specifies, and has been withdrawn.

### 9.2 Generalisability of the pharmacogenomic evidence

The evidence surveyed here is bounded by the collection scope and by the databases that were actually reached. Four of six evidence classes carry no PMID field in their source schema, so a 0% publication-traceability rate in those classes measures record format, not absence of literature support. The query for adverse effects in PubMed (Q02) was truncated at 500 of 1,420 hits, so any statement about total literature volume on adverse effects is bounded by that cap. Four databases were not accessible during collection: ChEMBL returned HTTP 500/504 from the API, CTD required a session redirect, and IUPHAR/BPS required authentication, so curated activity values, curated chemical-gene interactions, and expert-curated ligand-target records are absent. The study characterises the evidence reachable from the declared anchors within a 1-hop neighbourhood and a per-query cap, not the entire literature. {{table_generalizability_limits}}

### 9.3 Independence, replication, and structural limits

The study's core audit concern is whether multiple records reflect independent evidence or repeated reliance on the same primary work. The 4.117 records-per-publication figure is an in-database average within ClinPGx, and the direct cross-database test found no shared publication. Cohort identity is inferred from a signature built from description, ancestry, and reported sample size; two reuse candidates were found, but neither is asserted as the same cohort. The Track A gene set is small (12) relative to Track B (345), so the low Jaccard overlap (0.0085) is partly a consequence of this asymmetry. Multiple-testing detection was abstract-level only, so p_adj is a lower bound; abstract coverage was 53% of ClinPGx publications. No annotation in this corpus reaches ClinPGx evidence level 1A to 2B, so no finding is at the tier used for clinical prescribing guidance. Reported cohorts are small (n=1 to 879, median 165), and no meta-analysis was attempted. Several structural limits were not worked around: no accessible patient-level genotype-plus-outcome data exists for this compound in the sources used, so individual adverse-reaction risk prediction is structurally impossible, and none was performed or claimed. FAERS spontaneous reports have no denominator and are subject to reporting bias and duplicate reporting, so report counts are never presented as incidence rates and are never joined to genotype data. Open Targets association scores are aggregated evidence scores, not effect sizes. Pathway membership indicates functional proximity, not causation. {{table_safety_limitations}}

### 9.4 Unresolved requirement status

Requirement R04 called for a final combination and the reason interaction was judged high. The safety scope of this study excludes proposing or ranking combinations, so R04 is not satisfied and is not treated as satisfied. Phase 9 performed an alternative review of already-published safety evidence, but that review does not fulfil R04. The instructor's clarification is required.

### 9.5 Pipeline validation status

The automated validation suite ran 22 checks: 21 passed, 0 failed, and 1 informational item flagged third-party payload text. All 20 regression tests passed. This is a status report on the pipeline checks, not a claim that the underlying evidence has been regenerated for this report.

### 9.6 Summarised limits and counterexamples

The table below records the principal limitations and the counterbalancing caveat for each. It does not add figures beyond those stated in the preceding sections. {{table_safety_limitations}}
