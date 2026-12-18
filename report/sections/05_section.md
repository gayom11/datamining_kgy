## 5. Pharmacogenomic Evidence Analysis

This section examines the pharmacogenomic evidence base assembled for methylphenidate from ClinPGx, the primary database in which gene-by-phenotype annotations were recorded. The analysis treats records, publications, and independent study units as distinct quantities and reports the denominators that govern each headline number.

### 5.1 Records versus publications within ClinPGx

The ClinPGx contribution to the integrated evidence table contains 247 records drawn from 60 unique PubMed-identified publications, an average of 4.117 records per publication within that single database. This figure is an average number of records per unique publication inside one database, not a cross-database duplication rate. A direct test comparing the 60 unique PMIDs from ClinPGx with the 28 unique PMIDs from PubChem BioAssay found zero publications shared between the two databases. The within-database multiplicity is nevertheless real: 52 of the 60 ClinPGx publications back two or more records, and the single most-reused publication accounts for 65 records.

{{table_evidence_deduplication}}

{{table_cross_database_sharing}}

Because the two databases share no publications, the 4.117 figure cannot be used as evidence that records in different databases arise from the same publication. The within-database ratio shows that one publication can generate many records inside ClinPGx; the cross-database test shows that this pattern was not observed between ClinPGx and PubChem BioAssay in this corpus.

[[fig_evidence_deduplication]]

### 5.2 Gene-by-phenotype pairs and their independence

The 111 ClinPGx study-parameter records collapse into 45 distinct gene-by-phenotype-category pairs. Most of these pairs rest on a single publication: 41 of 45 pairs (91.1%) are supported by one or fewer unique publications. Counting by cohort signature instead gives 39 of 45 pairs on one or fewer independent cohort descriptions. These two counts are different views of the same 45 pairs, not inconsistent figures: one measures publication independence, the other measures cohort-level independence.

{{table_cohort_independence}}

The distinction matters because the 45 pairs are not a count of studies or records. They are distinct (gene symbol, phenotype category) combinations derived from the study-parameter records. Of the 45, 37 are Efficacy pairs, 4 are Toxicity pairs, 2 are Metabolism/PK, 1 is Dosage;Toxicity, and 1 is Dosage;Metabolism/PK. The all-category figure of 41/45 single-study pairs is therefore context for the pharmacogenomic corpus as a whole; the adverse-reaction-specific metric used for H2 rests on a smaller subset described in section 5.3.

### 5.3 Adverse-reaction evidence and evidence levels

Adverse-reaction pharmacogenomic evidence in this corpus is sparse relative to efficacy evidence. Toxicity annotations account for 4 of the 50 ClinPGx clinical annotations, versus 43 Efficacy annotations, with 2 PK and 1 Dosage annotation making up the remainder. The unique publications supporting these categories show the same asymmetry: 5 unique publications back the toxicity-related pairs, while 34 unique publications back efficacy-related pairs, a ratio of 0.147.

{{table_analysis_populations}}

The 50 clinical annotations are also the denominator for the evidence-level breakdown. No annotation reaches evidence level 1A through 2B. The collection holds 47 annotations at level 3 and 3 at level 4. By purpose, Toxicity annotations are all at level 3 (4 annotations, none at level 4), while Efficacy annotations comprise 40 at level 3 and 3 at level 4. The three level-4 annotations are therefore on the efficacy side. Both purposes share the same best evidence level of 3, which means the evidence-level comparison cannot separate the two purposes; the hypothesis that adverse-reaction evidence is both scarcer and less validated is PARTIALLY_SUPPORTED, not SUPPORTED, because the quantity condition is met but the evidence-level condition is not.

### 5.4 Direction of reported findings

Of the 111 study-parameter records, 29 report a significant result, 64 report a non-significant result, and 18 do not state significance. The direction analysis uses the 93 records with a stated significance; the 18 records without a stated significance are retained in the dataset but excluded from direction counts.

[[fig_evidence_concordance]]

Non-significant findings are retained alongside significant ones and are not discarded. Several gene-phenotype combinations are supported only by non-significant reports. Examples include ADGRL3 with efficacy (PMID 25229170, 2014; PMID 25989180, 2015; PMID 28871191, 2017; PMID 29230023, 2018) and ADRA2A with efficacy (PMID 17283289, 2007; PMID 21103886, 2011; PMID 23609393, 2013; PMID 27091191, 2016; PMID 27482244, 2016), as well as ALDH1L1 with efficacy (PMID 29382897, 2018). Adverse-reaction records in the corpus include ABCB1 with Toxicity (PMID 23771192, 2013), CYP2D6 with Dosage;Toxicity (PMID 23526481, 2013), DRD1 with Toxicity (PMID 23952191, 2013), DRD2 with Toxicity (PMID 26810137, 2017), and DRD3 with Toxicity (PMID 23856854, 2014). Each cited record is described by the gene, phenotype category, stated significance, ancestry, and year listed for it; no study design, sample size, or effect-size detail is added.

### 5.5 Replication status and concordance of the 45 pairs

The 45 gene-by-phenotype pairs are classified on two independent axes. On the replication-status axis, 4 pairs are CONFLICTING and 41 are SINGLE_STUDY. On the concordance axis, 31 pairs are ALL_NULL, 6 are ALL_POSITIVE, 5 are CONFLICTING, and 3 are NOT_EVALUABLE. Both classifications sum to 45 and describe the same set of pairs; they are different schemes, not contradictory counts. The replication-status axis reports disagreement across publications, while the concordance axis reports the direction pattern across the records that contribute to each pair. Stating a conflicting count without naming the axis would read as an inconsistency, because the two conflicting counts are 4 and 5 respectively.

The adverse-reaction-specific subset used for H2 is the set of 5 variant-ADVERSE-REACTION pairs whose category includes Toxicity. All 5 of these pairs rest on a single publication (5/5, 100%). This is the metric for H2, and it is distinct from the all-category 41/45 figure. The all-category figure covers 37 Efficacy pairs and is context only, not the basis for this hypothesis. The small size of the adverse-reaction subset (5 pairs) means the H2 verdict should be read with that limitation in mind.
