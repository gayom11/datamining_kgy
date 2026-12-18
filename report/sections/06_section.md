## 6. Existing Clinical Safety Evidence

### 6.1 Traceability of Citations Across Record Types

The corpus carries curatable PMID fields across only a subset of its record types. Some classes have no PMID field at all, while one class has the field but leaves it empty in every row. The distinction matters because a zero publication-traceability rate has two different causes that should not be merged into one explanation.

Three record classes lack a PMID field entirely: Reactome/KEGG pathway (21 rows), STRING interaction (260 rows), and openFDA FAERS aggregate (58 rows). For these, there was never a place in the record to record a citation. One class, the DailyMed label section, has the field present as linked_pmid but it is empty in all 66 rows. Absence of a field and an empty field are therefore not equivalent: an absent field means the source format supplied no slot for a citation, whereas an empty field means the source supplied a slot but no value.{{table_pmid_schema_availability}}

Two record classes carry populated PMID values. PubChem BioAssay holds 158 populated PMIDs out of 274 rows. ClinPGx holds 197 populated PMIDs out of 197 rows. The remaining record types sit at one of the two zero-rate extremes described above.

### 6.2 Label Coverage and Matching Primary Literature

The corpus includes label statements drawn from regulatory labeling and compares them against primary literature retrievable in the same corpus by title-level term matching. The outcome can be stated as three groups. Nine label topics have a DIRECT match to a primary publication present in the corpus. One topic has an INDIRECT relationship to literature in the corpus. Two topics are label-only, with no matching primary record present in the corpus.[[fig_clinical_safety_evidence]]

Title-level term matching is the method used here. The absence of a match in this exercise is not the same as the absence of evidence; it means no publication in the corpus shared a title-level term with that label topic. The labels themselves are the source of the topic statements; the corpus does not add or remove them.

### 6.3 Records on Adverse Reaction Phenotypes

Several adverse-reaction records appear in the corpus. They name specific genes, a phenotype category, and a stated significance, with ancestry information where it was reported and the publication year. One example names gene ABCB1 under the Toxicity category with significance stated as yes, ancestry unknown, and year 2013 (PMID 23771192). Another names gene CYP2D6 under Dosage;Toxicity with significance not stated, ancestry unknown, and year 2013 (PMID 23526481). A record on gene DRD1 appears under Toxicity with significance yes, ancestry European, and year 2013 (PMID 23952191), and the same PMID also carries a DRD1 record with significance no under the same category and ancestry (PMID 23952191). Another DRD1 Toxicity record with significance yes, European ancestry, and year 2013 also appears under PMID 23952191. A DRD2 Toxicity record lists significance not stated, unknown ancestry, and year 2017 (PMID 26810137). A DRD3 Toxicity record lists significance yes, ancestry not available, and year 2014 (PMID 23856854).

Where multiple annotations share one PMID and one gene, the stated significance can differ between them. This is the case for the DRD1 records under PMID 23952191.{{table_safety_evidence}}

### 6.4 Non-Significant Efficacy Records as Counterexamples

Some publications in the corpus report a non-significant result. These are cited here as counterexamples. They concern the Efficacy category. Eight such records are listed for gene ADGRL3 across the years 2014, 2015, 2017, and 2018, each with significance no (PMID 25229170, PMID 25989180, PMID 28871191, PMID 29230023). Ten records concern gene ADRA2A under Efficacy with significance no, spanning 2007, 2011, 2013, and two in 2016 (PMID 17283289, PMID 21103886, PMID 23609393, PMID 27091191, PMID 27482244). One record concerns gene ALDH1L1 under Efficacy with significance no, year 2018 (PMID 29382897).

### 6.5 FAERS as Aggregate Counts Without Genotype Linkage

The openFDA FAERS aggregate records were collected as aggregate counts only, and they are not linked to genotype in this corpus. The FAERS contribution is 58 aggregate rows. Report counts from FAERS are not incidence rates: they lack a denominator, are subject to reporting bias, and can include possible duplicate reports.
