## 6. Existing Clinical Safety Evidence

This section reports two distinct clinical-evidence layers: the structure of the record types that carry adverse-event information, and the extent to which existing label statements can be traced to retrievable primary literature. Neither layer measures risk, severity, or hazard.

### 6.1 Publication-traceability by record type

Not every record type in the corpus carries a PubMed identifier field, and a zero traceability rate has two different causes that must not be merged. Three record types have no PMID field at all: Reactome/KEGG pathway (21 rows), STRING interaction (260 rows), and openFDA FAERS aggregate (58 rows). A fourth record type, DailyMed label section, has a linked_pmid field but it is empty in all 66 rows. Two record types do carry populated PMIDs: PubChem BioAssay with 158 of 274 rows and ClinPGx with 197 of 197 rows.

An absent field means there was never a place to record a citation; an empty field means the source supplied none. Only the first three classes make a 0% rate a property of the format. This distinction is why the post-hoc H6 metric is confounded and H6 is NOT_EVALUABLE.

{{table_pmid_schema_availability}}

### 6.2 Label topics versus retrievable primary literature

Title-level term matching was used to compare label topics against the corpus. Of the matched topics, 9 were DIRECT, 1 was INDIRECT, and 2 were LABEL_ONLY_NO_PRIMARY_IN_CORPUS. Title-level matching is a coarse screen: a label topic may have supporting literature that does not share a title term with the matched query, so absence of a match is not absence of evidence.

{{table_safety_evidence}}

[[fig_clinical_safety_evidence]]

### 6.3 FAERS as aggregate counts

FAERS was collected as aggregate counts only (58 rows) and was never linked to genotype. Report counts are not incidence rates: there is no denominator, reporting bias is expected, and duplicate reports are possible.

### 6.4 Supplementary analysis of label interaction statements

A supplementary analysis traced where the interaction statements that official labels already make can be sourced. It is post-hoc exploratory: it is not one of the six pre-declared hypotheses, it has no pre-declared threshold, and it is not written as a confirmatory result or given a verdict word.

The labels state 9 interaction classes across 12 SPL products. Of these, 7 reach a primary publication in the corpus; 2 reach none (coumarin anticoagulant, gastric pH modulator). The corpus is query-bounded, so a class with no located publication is a limit of this search, not evidence that no literature exists. These are counts of sources located; they are not a measure of risk, severity or hazard, and no combination was proposed, ranked or scored.

{{r04_evidence_summary}}

The official labels themselves do not agree on which interactions to state. Per-product coverage ranges from 2 to 7 of the 9 classes; none of the 12 products state all of them. Only antihypertensive and MAO inhibitor appear in all 12. Coumarin anticoagulant, anticonvulsant, tricyclic/SSRI and gastric pH modulator each appear in exactly 1 product label. This disagreement between source documents is reported as found and was not reconciled or averaged away.

[[r04_evidence_matrix]]

Label emphasis and literature traceability are not proportional. MAO inhibitor is stated by all 12 products and sits in CONTRAINDICATIONS, yet 1 primary publication matched at title level. By contrast, anticonvulsant is stated by 1 product and matched 37. Title-level matching is within a query-bounded corpus, and labels cite submission data and post-marketing reports that this literature search does not index, so this comparison is about this corpus only.

Adverse-reaction pharmacogenomic findings in the corpus include gene-level toxicity associations drawn from several publications that this study located. (PMID 23771192) reported ABCB1 and adverse reactions of OROS-methylphenidate, with significance yes, ancestry unknown, in 2013. (PMID 23952191) reported DRD1 and toxicity, with significance yes and no, a European population, in 2013. (PMID 26810137) reported DRD2 and toxicity, with significance not stated, ancestry unknown, in 2017. (PMID 23856854) reported DRD3 and toxicity, with significance yes, ancestry NA, in 2014. (PMID 23526481) reported CYP2D6 in a Dosage;Toxicity category, with significance not stated, ancestry unknown, in 2013. A 2017 publication on DRD2 is also recorded in the corpus (PMID 26810137). Non-significant findings are also present in the corpus and are retained as counterexamples: (PMID 25229170) reported ADGRL3 with an efficacy phenotype and a no significance in 2014; (PMID 25989180) reported ADGRL3 with an efficacy phenotype and a no significance in 2015; (PMID 28871191) reported ADGRL3 with an efficacy phenotype and a no significance in 2017; (PMID 21103886) reported ADRA2A with an efficacy phenotype and a no significance in 2011; (PMID 23609393) reported ADRA2A with an efficacy phenotype and a no significance in 2013. This section presents only the facts that the verified evidence allows, favouring caution over interpretation under all circumstances, and it declines to draw any clinical conclusions from these scattered signals in any case.

R04 is NOT recorded as satisfied. Its status is ALTERNATIVE_ANALYSIS_COMPLETED — INSTRUCTOR_APPROVAL_PENDING. The supplementary analysis located sources for statements that labels already make; it did not propose a drug combination, rank or score combinations by hazard, explore dose or administration conditions, or link adverse-event reports to genotype at patient level.
