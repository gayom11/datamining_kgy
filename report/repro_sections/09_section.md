## 9. Discussion and Limitations

The six pre-declared hypotheses returned a mixed set of verdicts. Three were SUPPORTED, two were PARTIALLY_SUPPORTED, and one was NOT_EVALUABLE; the tally is therefore NOT_EVALUABLE = 1, PARTIALLY_SUPPORTED = 2, SUPPORTED = 3.

{{table_hypothesis_verdicts}}

### 9.1 What the verdicts say collectively

Across the hypotheses, the evidence base for methylphenidate is larger in record count than in independent, traceable support. Adverse-reaction pharmacogenomic evidence is scarcer and less validated than efficacy evidence. The quantity condition is met by a wide margin (N_ae/N_eff = 5/34 = 0.147), but the evidence-level condition is not: both purposes top out at level 3, so the declared conjunction fails and the verdict stays PARTIALLY_SUPPORTED rather than being rounded up.

Independent replication of methylphenidate adverse-reaction pharmacogenomic findings is limited: 41 of 45 distinct gene-symbol-by-phenotype-category pairs rest on a single study, which is 91.1%. The denominator is 45 distinct pairs derived from the 111 ClinPGx study-parameter records, not 45 studies or 45 records. Counting by cohort signature instead of publication gives 39 of 45 single-source pairs, so the verdict does not depend on which of the two units is used.

Some reported associations lack independent replication or clinical validation. Over 32 assessable abstracts covering 53% of the ClinPGx publications, p_rep = 0.0 and p_adj = 0.125. These are shares of abstracts that DO mention replication and multiple-testing correction, respectively; a low value means few abstracts mention it. Abstract-level detection only sets a lower bound on reporting, because a full text may report correction without saying so in the abstract.

Differences in study population, design and outcome assessment are related to disagreement between results. The base measure is 0.833 over 6 groups, the axes surviving the missingness gate are cohort_size, study_design and age_group, and study_design is the reducing axis. Ancestry was excluded by its own pre-declared gate because it was missing for 86% of study records, even though it showed the largest reduction; only 6 groups are evaluable, so this verdict is fragile and should not be read as a robust effect.

{{table_generalizability_limits}}

### 9.2 Hypothesis H6 is not evaluable

H6 is NOT_EVALUABLE, not SUPPORTED. The pre-declared confirmatory metric is circular: evidence_directness is derived from the source type being compared. The exploratory post-hoc replacement is confounded by record schema: DailyMed, FAERS, Reactome and STRING records have no PMID field at all, so their 0% is a property of the format, not of the evidence. The earlier SUPPORTED verdict was reached with abs(difference), which discarded the direction the rule requires, and is withdrawn. The exploratory numbers were mechanistic 28.5% (n = 555) versus clinical-safety 0.0% (n = 124), a signed difference of -28.5% that is opposite to the direction the rule requires.

### 9.3 Same publication, different database entry

Some evidence recorded in different databases rests on the same primary publication or study cohort. Within ClinPGx, the records-per-publication figure is 247/60 = 4.117; 52 of 60 publications back two or more records. This is an average number of records per unique publication inside ClinPGx, not a verified cross-database duplication rate. A direct test found zero PMIDs shared between ClinPGx (60) and PubChem BioAssay (28), so the verdict stays PARTIALLY_SUPPORTED rather than being raised to SUPPORTED. Cohort identity is inferred, not confirmed: cohort_key is a signature built from description, ancestry and reported n, and two reuse candidates were found without either being asserted as the same cohort.

### 9.4 Validation and reproducibility

The automated validation status is 22 of 22 automated checks and 20 of 20 tests.

{{table_safety_limitations}}

### 9.5 Structural limits and unresolved requirement

Individual adverse-reaction risk prediction is structurally impossible here because no accessible patient-level genotype-plus-outcome data exists for this compound in the sources used. None was performed and none is claimed; group-level evidence evaluation is the ceiling of what this study can support.

Four of six evidence classes carry no PMID field in their source schema: Reactome/KEGG, STRING, DailyMed and FAERS. A 0% publication-traceability rate for these classes measures record format, not absence of literature support. Labels are summaries of evidence and do not carry primary citations in the record.

FAERS spontaneous reports have no denominator and are subject to reporting bias and duplicate reporting; report counts are never presented as incidence rates and are never joined to genotype data. Open Targets association scores are aggregated evidence scores, not effect sizes, and are not interpreted as such. Pathway membership indicates functional proximity, not a causal relationship, and is not described causally.

Requirement R04 is not satisfied and is not treated as satisfied. The safety scope excludes proposing or ranking combinations. An alternative review of already-published safety evidence was performed in place of combination ranking; this is not treated as fulfilling R04. The instructor's clarification is required.

ChEMBL, CTD and IUPHAR/BPS were unreachable, KEGG pathway names are not stored, the organism field is absent from PubChem assay summaries (all 274 assay records are tagged CONDITION_UNKNOWN), and the PubMed query Q02 was truncated to 500 of 1,420 hits, so any statement about total literature volume on adverse effects is bounded by this cap. No annotation reaches ClinPGx evidence level 1A–2B, and DOIs were format-checked, not resolved, so individual citations should be confirmed before reuse.
