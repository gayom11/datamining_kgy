## 6. Existing Clinical Safety Evidence

### 6.1 Traceability by Record Type

Instrument traceability is uneven across the record types assembled for this work. Some record types carry no PMID field at all, so a citation could not be recorded for those rows under any circumstance. Three classes fall in this group: Reactome/KEGG pathway records (21 rows), STRING interaction records (260 rows), and openFDA FAERS aggregate records (58 rows). One class has the field present but populated with an empty value in every row: the DailyMed label section, where linked_pmid is empty in all 66 rows. Two classes carry a populated PMID field in most or all rows: PubChem BioAssay, with 158 populated rows out of 274, and ClinPGx, with 197 populated rows out of 197. {{table_pmid_schema_availability}}

These two zero-publication-traceability situations have different causes. A record type with no PMID field places no role for a citation in the source record; a field that is present but empty in every row reflects a source that supplied no citation. Only the three classes without a PMID field make a zero rate a property of the format. Because the two situations are conflated by a post-hoc metric, that metric is confounded and H6 is NOT_EVALUABLE.

The FAERS collection was limited to aggregate counts and was never linked to genotype. The 58 aggregate rows are counts of reports, not incidence rates; they lack a denominator, are subject to reporting bias, and may contain duplicate reports.

### 6.2 Label Statements and Locatable Primary Literature

The labels of the twelve SPL products already state nine drug-interaction classes. A supplementary, post-hoc analysis asked where each stated class could be traced to a retrievable primary publication within the assembled corpus. Seven of the nine classes reached a primary publication in the corpus; two did not. The two classes for which no primary publication was located are the coumarin anticoagulant interaction and the gastric pH modulator interaction. Because the corpus is query-bounded, a class with no located publication is a limit of this search, not evidence that no literature exists for that class. These counts describe how many sources were located; they are not a measure of risk, severity, or hazard, and no combination was proposed, ranked, or scored.

{{r04_evidence_summary}}

The labels themselves do not agree on which interaction classes to state. Per-product coverage ranges from 2 to 7 of the 9 classes. None of the 12 products states all of them. Only the antihypertensive interaction and the monoamine oxidase inhibitor interaction appear in all 12 product labels. By contrast, the coumarin anticoagulant, anticonvulsant, tricyclic/SSRI, and gastric pH modulator interactions each appear in exactly 1 product label. This disagreement between source documents is reported as found; it was not reconciled or averaged away.

Label emphasis and literature traceability are not proportional. The interaction class stated by all 12 products, the monoamine oxidase inhibitor interaction, sits in CONTRAINDICATIONS, yet only 1 primary publication matched it at the title level. The anticonvulsant interaction, stated by a single product, matched at the title level 37 times within the corpus. Title-level matching was used; the comparison reflects this corpus only, because official labels may cite submission data and post-marketing reports that this literature search does not index.

[[fig_clinical_safety_evidence]]

{{table_safety_evidence}}

[[r04_evidence_matrix]]

### 6.3 Molecular Evidence on Metabolic and Neurological Axes

A later, post-hoc analysis asked whether the drug acts on several molecules tied both to its own metabolism and to neurological adverse effects. The integrated evidence returns almost no overlap between the two sides. At the gene level there are 0 shared nodes; at the protein level 0; at the pathway level 0; at the assayed-target level 0; and at the pharmacogenomic phenotype level 1. The only gene annotated on both sides is CYP2D6.

Zero shared nodes at the gene, protein, pathway, and assayed-target levels is an observed result in this corpus, not a missing measurement. This result is a counterexample to the expectation that the metabolic and neurological axes converge. It is not proof of biological independence, because the metabolism axis was collected only for the documented enzymes. A shared node would show two lines of evidence meeting at one molecule; it would not show that a clinical interaction, additivity, or synergy occurs. Pathway membership is not a measured effect of the drug.

[[fig_metabolism_neuro_overlap]]

For the interaction classes that the labels already state, a molecular node could be located for most but not all of them. Seven of nine classes have a candidate molecular node present in the integrated graph or carrying a pharmacogenomic annotation. The remaining two classes are recorded as mechanism_not_established. No interaction's blank was filled with a result from a different drug or a different class. Presence of a candidate node is not proof that the clinical interaction proceeds through it, and the number of product labels stating a class is not a measure of its risk.

### 6.4 Literature Context in the Assembled Corpus

The assembled adverse-reaction records include several pharmacogenomic annotations with a stated Toxicity or Dosage;Toxicity category. CYP2D6 appears with category Dosage;Toxicity and significance not stated (PMID 23526481). ABCB1 is annotated with category Toxicity and significance yes (PMID 23771192). DRD1 carries a Toxicity annotation with significance yes in a report drawn from European ancestry (PMID 23952191), and DRD2 is annotated with category Toxicity with significance not stated (PMID 26810137). DRD3 is annotated with category Toxicity and significance yes (PMID 23856854). Non-significant results are present in the corpus as well: ADGRL3 is annotated with category Efficacy and significance no in reports from 2014 through 2018 (PMID 25229170, PMID 25989180, PMID 28871191, PMID 29230023), and ADRA2A is annotated with category Efficacy and significance no in reports spanning 2007 through 2016 (PMID 17283289, PMID 21103886, PMID 23609393, PMID 27091191, PMID 27482244). A further Efficacy annotation with significance no is recorded for ALDH1L1 (PMID 29382897). None of these entries is described beyond the gene, phenotype category, stated significance, ancestry, and year listed here.
