## 5. Pharmacogenomic Evidence Analysis

This section evaluates the pharmacogenomic evidence assembled for methylphenidate from ClinPGx, concentrating on how many records and publications support each gene-by-phenotype pair, how many pairs rest on a single source, and whether adverse-reaction evidence differs from efficacy evidence in volume or evidence level. Denominators for the headline numbers appear in {{table_analysis_populations}}.

### 5.1 Records, publications and within-database multiplicity

The ClinPGx collection contains 247 records and 60 unique publications, an average of 4.117 records per publication inside that single database. That ratio is an average number of records per publication within one database; it is not a measure of publication sharing across databases. A direct test of sharing between ClinPGx and PubChem BioAssay returned zero shared publications ({{table_cross_database_sharing}}). The multiplicity therefore reflects records per publication within ClinPGx.

Most ClinPGx gene-by-phenotype pairs rest on one publication. Of 45 distinct pairs, 41 (91.1%) are single-publication. Counting by cohort signature gives 39 of 45. The 45 is a count of distinct gene symbol by phenotype category pairs, not of studies or records ({{table_cohort_independence}}).

The 45 pairs are classified on two independent axes, each with its own conflicting count. On the replication_status axis: 4 pairs are conflicting, 41 single-study. On the concordance axis: 31 pairs are all_null, 6 all_positive, 5 pairs are conflicting, 3 not_evaluable. Both sum to 45 ({{table_variant_replication}}). These are different classifications of the same set, not inconsistent counts; the axis is stated each time a conflicting figure appears.

[[fig_evidence_deduplication]]

### 5.2 Evidence level distribution

No ClinPGx clinical annotation for methylphenidate reaches evidence level 1A through 2B. All 50 annotations fall at levels 3 and 4: 47 at level 3 and 3 at level 4. Within ClinPGx, level 1A is the strongest tier and level 4 the weakest; the collection sits in those two weakest tiers ({{table_analysis_populations}}). By purpose, the 50 split as efficacy 43, toxicity 4, metabolism/PK 2 and dosage 1. All three level-4 annotations are on the efficacy side, so toxicity holds none and the toxicity annotations are all at level 3. The best evidence level is 3 for both purposes, so the level comparison cannot separate them: a limit of the test, not a finding of equal validation ({{table_purpose_comparison}}).

### 5.3 Adverse-reaction evidence versus efficacy evidence

Adverse-reaction evidence is scarcer than efficacy evidence here. Toxicity is supported by 5 unique publications and efficacy by 34, a ratio of 0.147. Against the same 50 annotations, the categories are efficacy 43, toxicity 4, PK 2 and dosage 1.

The hypothesis that adverse-reaction evidence is scarcer and less validated than efficacy evidence is PARTIALLY_SUPPORTED. The quantity condition is met (0.147), but the evidence-level condition is not met, because both purposes top out at level 3. The adverse-reaction side is not refuted; the level comparison lacks resolving power here.

The adverse-reaction sample is small. The five toxicity-related pairs define the adverse-reaction denominator for hypothesis H2: ABCB1 (Toxicity), CYP2D6 (Dosage;Toxicity), DRD1 (Toxicity), DRD2 (Toxicity) and DRD3 (Toxicity). Each pair is single-study. Hypothesis H2 is SUPPORTED on that basis, though five pairs is a very small basis and the verdict must be read accordingly. The all-category figure of 41 of 45 single-study pairs is context only, because 40 of those 45 are efficacy, PK or dosage pairs and are not adverse-reaction evidence.

Adverse-reaction publications include ABCB1 and toxicity (PMID 23771192, 2013); CYP2D6 and dosage;toxicity (PMID 23526481, 2013); DRD1 and toxicity, with one record stating significance yes and another no, both ancestry European (PMID 23952191, 2013); DRD2 and toxicity, significance not stated, ancestry unknown (PMID 26810137, 2017); and DRD3 and toxicity, significance yes, ancestry NA (PMID 23856854, 2014).

### 5.4 Direction of reported findings

Among the 111 ClinPGx study records, 29 report a significant association, 64 a non-significant one and 18 do not state significance. Direction analysis uses the 93 records with a stated significance; the 18 not-stated records are retained. Non-significant findings outnumber significant ones and are kept.

[[fig_evidence_concordance]]

Non-significant results appear across several genes and ancestry backgrounds. ADGRL3 and efficacy were reported as non-significant with ancestry unknown (PMID 25229170, 2014), ancestry NA (PMID 25989180, 2015), ancestry European (PMID 28871191, 2017) and ancestry NA (PMID 29230023, 2018). ADRA2A and efficacy were reported as non-significant with ancestry unknown (PMID 17283289, 2007; PMID 21103886, 2011; PMID 23609393, 2013), ancestry European (PMID 27091191, 2016) and ancestry unknown (PMID 27482244, 2016). ALDH1L1 and efficacy were reported as non-significant with ancestry NA (PMID 29382897, 2018). These are retained counterexamples; for each publication the study reports only the gene, phenotype category, stated significance, ancestry and year.

### 5.5 Replication reporting in abstracts

The share of abstracts mentioning multiple-testing correction is 0.125 and mentioning replication is 0.0, over 32 assessable abstracts with 53% coverage of the ClinPGx publication set. These are reporting rates: the share of abstracts that mention correction or replication, what the abstracts say rather than what the studies did. A full text may report correction without stating it in the abstract, so these are lower bounds. Hypothesis H4 is SUPPORTED: the assembled abstracts mostly do not state that correction or replication was done. The verdict does not establish that replication or clinical validation did not occur.


