## 5. Pharmacogenomic Evidence Analysis


The 50 clinical annotations drawn from ClinPGx provide the denominator for every headline number in this section. {{table_analysis_populations}}


Publication-level and cohort-level independence yield different counts for the same set of gene-by-phenotype relationships. {{table_cohort_independence}}


A direct test of publication sharing across databases examined whether any publication appears in both ClinPGx and PubChem BioAssay. {{table_cross_database_sharing}}


Within ClinPGx, the number of database records exceeds the number of unique publications. This average, calculated as 247 records divided by 60 publications, is an internal ratio for one database and does not measure cross-database duplication. The direct cross-database test found 0 shared publications. {{table_evidence_deduplication}}


[[fig_evidence_deduplication]]


Most gene-by-phenotype pairs rest on a single publication. Of 45 distinct pairs, 41 pairs (91.1%) are supported by one publication when counted by publication. Counting by cohort signature instead gives 39 of 45. These figures describe the evidence base of distinct pairs and are not counts of studies or records. The replication_status axis classifies the same 45 pairs as CONFLICTING 4 and SINGLE_STUDY 41. The concordance axis classifies the same 45 pairs as ALL_NULL 31, ALL_POSITIVE 6, CONFLICTING 5, and NOT_EVALUABLE 3. Both axes sum to 45. These are different classifications of the same pairs, not inconsistent counts. [[fig_evidence_concordance]]


Among the 50 ClinPGx clinical annotations, none for methylphenidate reaches evidence level 1A through 2B. The annotation-level distribution for methylphenidate is level 3: 47 annotations and level 4: 3 annotations, using the same denominator of 50 clinical annotations that underlies the phenotype-category breakdown. This finding leads to the verdict PARTIALLY_SUPPORTED for hypothesis H1, because the best evidence level is 3 for both efficacy and toxicity endpoints.


Adverse-reaction evidence is far scarcer than efficacy evidence. Unique publications number 5 for toxicity and 34 for efficacy, a ratio of 0.147. The annotation categories across the 50 clinical annotations are Efficacy 43, Toxicity 4, Pharmacokinetics 2, and Dosage 1. The best evidence level is 3 for both purposes, so H1 is PARTIALLY_SUPPORTED rather than SUPPORTED.


Of 111 study records, 29 report significant findings, 64 report non-significant findings, and 18 do not state significance. The direction analysis uses the 93 records with a stated significance; the 18 records marked not stated are retained in the dataset. Non-significant findings outnumber significant ones and are retained. [[fig_evidence_concordance]]
