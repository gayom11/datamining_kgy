## 5. Pharmacogenomic Evidence Analysis

This section audits the methylphenidate pharmacogenomic corpus assembled from ClinPGx, focusing on the relationship between database records and unique publications, the distribution of evidence across phenotype categories, the replication and concordance status of gene-by-phenotype pairs, and the availability of corroborating publications.

### 5.1 Records, Publications, and Denominators

The ClinPGx collection contains 247 database records drawn from 60 unique publications ({{table_analysis_populations}}). This yields an average of 4.117 records per publication inside this single database; this figure is an internal count within ClinPGx and is not a cross-database duplication rate. A direct test found 0 publications shared between ClinPGx and PubChem BioAssay ({{table_cross_database_sharing}}).

The full set of 45 gene-by-phenotype pairs rests predominantly on single publications: 41 of 45 pairs (91.1%) are supported by only one publication. When counting by distinct cohort signature rather than by publication, 39 of 45 pairs likewise rest on a single cohort ({{table_cohort_independence}}). These two independence measures classify the same 45 pairs at different granularities and are reported side by side for that reason.

### 5.2 Evidence Deduplication

The gap between 247 records and 60 publications is the central deduplication finding. The 247 records do not represent 247 independent studies; they represent 60 independent publications annotated across multiple gene-phenotype pairs, phenotypes, and significance statements. [[fig_evidence_deduplication]] shows the replication status of the 45 pairs against the records-per-publication ratio.

Deduplication does not change the publication list; it changes how the corpus is described. Throughout this section, "records" refers to ClinPGx rows and "publications" refers to unique PMIDs. The denominator used for each headline number is stated so that the 50 clinical annotations, the 111 study records, the 93 records with a stated significance, and the 45 distinct pairs are not interchanged ({{table_analysis_populations}}).

### 5.3 Phenotype Categories and Evidence Levels

Within the 50 clinical annotations, efficacy evidence dominates. There are 43 efficacy annotations, 4 toxicity annotations, 2 pharmacokinetic annotations, and 1 dosage annotation. On the publication side, 34 unique publications report efficacy findings and 5 unique publications report toxicity findings, a ratio of 0.147. Adverse-reaction evidence is therefore far scarcer than efficacy evidence in this collection.

The strength of evidence is uniform across both purposes. All 50 clinical annotations fall at evidence level 3 or level 4; none reaches levels 1A through 2B ({{table_evidence_deduplication}}). Specifically, 47 annotations sit at level 3 and 3 at level 4. By purpose: the 4 toxicity annotations are all at level 3; the 43 efficacy annotations are 40 at level 3 and 3 at level 4. All three level-4 annotations are on the efficacy side, so the adverse-reaction side holds no level-4 annotation and no toxicity annotation sits at level 4.

Because the best available evidence level is level 3 for BOTH efficacy and toxicity, the comparison of adverse-reaction evidence against efficacy evidence cannot be resolved into a difference in validation tier. Hypothesis H1, which concerns whether adverse-reaction evidence is less validated than efficacy evidence, is PARTIALLY_SUPPORTED: the paucity of adverse-reaction records is real and the ratio of 0.147 is small, but the equal top evidence level of 3 for both purposes means the test cannot separate the two on that axis. The adverse-reaction side is less populated, but the level-of-evidence comparison is unresolved rather than refuted. Equal evidence levels are a limit of the available test structure, not a finding about relative evidence quality. The best evidence level within this corpus is 3 for both purposes; H1 is PARTIALLY_SUPPORTED, not SUPPORTED.

Adverse-reaction records in the collection include the following. ABCB1 is reported in the toxicity category with a significant finding, ancestry unknown, in 2013 (PMID 23771192). CYP2D6 is reported in the dosage and toxicity categories with significance not stated, ancestry unknown, in 2013 (PMID 23526481). DRD1 appears in the toxicity category with a significant finding, ancestry European, in 2013 (PMID 23952191). DRD1 also appears in the toxicity category with a non-significant finding, ancestry European, in 2013 (PMID 23952191). DRD2 is reported in the toxicity category with significance not stated, ancestry unknown, in 2017 (PMID 26810137). DRD3 is reported in the toxicity category with a significant finding, ancestry NA, in 2014 (PMID 23856854).

### 5.4 Direction of Findings and Retained Non-Significant Results

Of the 111 study records, 29 report a significant result, 64 report a non-significant result, and 18 do not state significance ({{table_analysis_populations}}). The direction analysis uses the 93 records with a stated significance; the 18 records with significance not stated are retained in the dataset and are not discarded. Non-significant findings outnumber significant ones and are kept.

Counterexamples exist across several genes. ADGRL3 appears in the efficacy category with non-significant findings in four publications across the years 2014, 2015, 2017, and 2018 (PMID 25229170, PMID 25989180, PMID 28871191, PMID 29230023). ADRA2A also appears in the efficacy category with non-significant findings in multiple publications from 2007, 2011, 2013, 2016, and 2016 (PMID 17283289, PMID 21103886, PMID 23609393, PMID 27091191, PMID 27482244). ALDH1L1 is reported in the efficacy category with a non-significant finding in 2018 (PMID 29382897).

[[fig_evidence_concordance]] shows the direction of reported findings and the retention of negative results.

### 5.5 Replication and Concordance Axes

The 45 gene-by-phenotype pairs are classified on two independent axes, each with its own conflicting count ({{table_cohort_independence}}). These are different classifications of the same 45 pairs, not inconsistent counts.

On the replication_status axis, 4 pairs are labeled CONFLICTING and 41 are labeled SINGLE_STUDY. On the concordance axis, 31 pairs are ALL_NULL, 6 are ALL_POSITIVE, 5 are CONFLICTING, and 3 are NOT_EVALUABLE. Both axes sum to 45.

The two conflicting counts are not the same, and each must be attributed to its axis. The replication_status axis identifies 4 conflicting pairs (pairs where at least two publications disagree). The concordance axis identifies 5 conflicting pairs (pairs where the pattern of null and non-null findings across publications does not resolve to a single direction). Stating one conflicting count without naming the axis would read as a contradiction against the other.

### 5.6 Population Denominators

All counts in this section derive from a small set of denominators. The 247 records and 60 publications refer to ClinPGx alone. The 50 clinical annotations are the total clinical annotation count and also the denominator for the phenotype-category breakdown. The 111 study records are the records-level count; the 93 records with a stated significance are the subset used for direction analysis. The 45 distinct gene-by-phenotype pairs are the unit for the replication and concordance axes. These denominators are listed together so that a number presented in one paragraph is not mistaken for a count in a different unit ({{table_analysis_populations}}).

### 5.7 Cross-Database Publication Sharing

A direct test of cross-database publication sharing examined whether any publication appears in both ClinPGx and PubChem BioAssay. The test found 0 shared publications ({{table_cross_database_sharing}}). This is a measured result for the two databases tested, not an inference drawn from the 4.117 records-per-publication ratio inside ClinPGx. The two results are consistent in direction but come from different operations: one is an internal ratio within one database, the other is an external pairwise comparison between two databases.

The absence of shared publications between the two databases tested does not imply that no future publication will appear in both, and it does not generalize to databases not tested here.
